import json,logging,time
from contextlib import asynccontextmanager
from datetime import date,datetime,timezone
from dataclasses import asdict
from uuid import uuid4
from typing import Literal
from fastapi import FastAPI, Depends, Header, HTTPException, Query, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, model_validator
from gatelog.config import Settings
from gatelog.auth import Auth
from gatelog.domain.models import Credential,ValidityPeriod
from gatelog.domain.errors import Conflict,NotFound,InvalidReplay
from gatelog.adapters.memory import MemoryRepository
from gatelog.adapters.async_support import NullPublisher,RabbitPublisher,CachedReport
from gatelog.services.access import AccessService
class CredentialInput(BaseModel):
    code:str=Field(min_length=1,max_length=64,pattern=r'^\S+$')
    name:str=Field(min_length=1,max_length=120)
    valid_from:datetime
    valid_until:datetime
    @model_validator(mode='after')
    def period(self):
        ValidityPeriod(self.valid_from,self.valid_until); return self
class EventInput(BaseModel):
    code:str=Field(min_length=1,max_length=64,pattern=r'^\S+$')
    direction:Literal['in','out']
class EventOutput(BaseModel):
    id:str; code:str; direction:Literal['in','out']; allowed:bool; reason:str; occurred_at:datetime
class ReportOutput(BaseModel):
    date:str; entries:int; exits:int; denied:int
class Login(BaseModel):
    username:str; password:str
class Refresh(BaseModel):
    refresh_token:str
class Tokens(BaseModel):
    access_token:str; refresh_token:str; token_type:str
class Status(BaseModel):
    status:str
class Version(BaseModel):
    version:str
class EventList(BaseModel):
    items:list[EventOutput]
    limit:int; offset:int

def create_app(settings:Settings|None=None,repository=None,publisher=None):
    settings=settings or Settings(); auth=Auth(settings)
    @asynccontextmanager
    async def lifespan(app):
        pool=None
        if repository is not None: repo=repository
        elif settings.storage=='postgres':
            import asyncpg
            from gatelog.adapters.postgres import PostgresRepository
            pool=await asyncpg.create_pool(settings.database_url,min_size=1,max_size=10,command_timeout=5); repo=PostgresRepository(pool)
        else: repo=MemoryRepository()
        app.state.repo=repo; app.state.service=AccessService(repo,publisher or (RabbitPublisher(settings.broker_url) if settings.storage=='postgres' else NullPublisher()))
        app.state.report_cache=CachedReport(repo,settings.cache_url,settings.cache_ttl) if settings.storage=='postgres' else None
        try: yield
        finally:
            if pool: await pool.close()
    app=FastAPI(title='GateLog',version='0.1.0',lifespan=lifespan)
    @app.middleware('http')
    async def request_id(request,call_next):
        request.state.request_id=str(uuid4()); start=time.monotonic()
        response=await call_next(request); response.headers['X-Request-Id']=request.state.request_id
        print(json.dumps({'event':'http_request','request_id':request.state.request_id,'method':request.method,'status':response.status_code,'duration_ms':round((time.monotonic()-start)*1000,2)}),flush=True)
        return response
    def problem(request,status,detail,errors=None):
        body={'type':'urn:gatelog:'+str(detail),'title':str(detail),'status':status,'request_id':getattr(request.state,'request_id','unknown')}
        if errors: body['errors']=errors
        return JSONResponse(body,status_code=status,media_type='application/problem+json')
    @app.exception_handler(HTTPException)
    async def http_error(request,exc): return problem(request,exc.status_code,exc.detail)
    @app.exception_handler(RequestValidationError)
    async def validation_error(request,exc): return problem(request,422,'validation_error',[{'field':'.'.join(map(str,e['loc'])),'message':e['msg']} for e in exc.errors()])
    for cls,status in [(Conflict,409),(NotFound,404),(InvalidReplay,422)]:
        async def handler(request,exc,status=status): return problem(request,status,str(exc))
        app.add_exception_handler(cls,handler)
    @app.exception_handler(Exception)
    async def generic_error(request,exc):
        logging.getLogger(__name__).error('request_failed request_id=%s',getattr(request.state,'request_id','unknown'))
        return problem(request,503 if type(exc).__module__.startswith('asyncpg') or isinstance(exc,(OSError,TimeoutError)) else 500,'service_unavailable' if type(exc).__module__.startswith('asyncpg') or isinstance(exc,(OSError,TimeoutError)) else 'internal_error')
    def roles(*allowed):
        def check(authorization:str|None=Header(None)):
            claims=auth.decode(authorization[7:],'access') if authorization and authorization.startswith('Bearer ') else None
            if not claims: raise HTTPException(401,'unauthorized')
            if claims['role'] not in allowed: raise HTTPException(403,'forbidden')
            return claims
        return check
    @app.get('/health',response_model=Status,include_in_schema=False)
    async def health(): return {'status':'ok'}
    @app.get('/version',response_model=Version,include_in_schema=False)
    async def version(): return {'version':settings.app_version}
    @app.post('/v1/auth/login',response_model=Tokens)
    async def login(data:Login):
        result=auth.login(data.username,data.password)
        if not result: raise HTTPException(401,'invalid_credentials')
        return result
    @app.post('/v1/auth/refresh',response_model=Tokens)
    async def refresh(data:Refresh):
        claims=auth.decode(data.refresh_token,'refresh')
        if not claims: raise HTTPException(401,'unauthorized')
        return auth.tokens(claims['sub'],claims['role'])
    @app.post('/v1/credentials',status_code=201,dependencies=[Depends(roles('admin'))])
    async def issue(data:CredentialInput,response:Response):
        await app.state.repo.issue(Credential(data.code,data.name,ValidityPeriod(data.valid_from,data.valid_until)))
        response.headers['Location']='/v1/credentials/'+data.code
        return {'code':data.code,'blocked':False}
    @app.post('/v1/credentials/{code}/blocks',dependencies=[Depends(roles('admin'))])
    async def block(code:str):
        await app.state.repo.block(code); return {'code':code,'blocked':True}
    @app.post('/v1/events',status_code=201,response_model=EventOutput,dependencies=[Depends(roles('admin','operator'))])
    async def event(data:EventInput,response:Response,idempotency_key:str=Header(min_length=1,max_length=100)):
        result=await app.state.service.register(data.code,data.direction,idempotency_key)
        response.headers['Location']='/v1/events/'+result.id
        return asdict(result)
    @app.get('/v1/events',response_model=EventList,dependencies=[Depends(roles('admin','operator','reporter'))])
    async def events(day:date|None=None,limit:int=Query(50,ge=1,le=100),offset:int=Query(0,ge=0)):
        return {'items':[asdict(e) for e in await app.state.repo.list_events(day,limit,offset)],'limit':limit,'offset':offset}
    @app.get('/v1/reports/{day}',response_model=ReportOutput,dependencies=[Depends(roles('admin','reporter'))])
    async def report(day:date):
        return await app.state.report_cache.get(day) if app.state.report_cache else await app.state.repo.report(day)
    return app
