from uuid import UUID
from gatelog.domain.models import Credential, ValidityPeriod, AccessEvent, decide
from gatelog.domain.errors import Conflict, NotFound, InvalidReplay
class PostgresRepository:
    def __init__(self,pool): self.pool=pool
    async def issue(self,c):
        import asyncpg
        try:
            await self.pool.execute('INSERT INTO credentials(code,name,valid_from,valid_until,blocked) VALUES($1,$2,$3,$4,$5)',c.code,c.name,c.period.start,c.period.end,c.blocked)
        except asyncpg.UniqueViolationError as e: raise Conflict('duplicate_code') from e
    async def block(self,code):
        async with self.pool.acquire() as c, c.transaction():
            await c.execute('SELECT pg_advisory_xact_lock(hashtextextended($1,1))',code)
            if await c.execute('UPDATE credentials SET blocked=true WHERE code=$1',code)=='UPDATE 0': raise NotFound('unknown_credential')
    @staticmethod
    def event(r):
        return AccessEvent(str(r['id']),r['code'],r['direction'],r['allowed'],r['reason'],r['created_at'])
    async def record(self,code,direction,key,now,event_id):
        async with self.pool.acquire() as c, c.transaction():
            await c.execute('SELECT pg_advisory_xact_lock(hashtextextended($1,0))',key)
            old=await c.fetchrow('SELECT e.* FROM access_events e JOIN idempotency i ON i.event_id=e.id WHERE i.key=$1',key)
            if old:
                if (old['code'],old['direction'])!=(code,direction): raise InvalidReplay('key_payload_mismatch')
                return self.event(old),False
            await c.execute('SELECT pg_advisory_xact_lock(hashtextextended($1,1))',code)
            r=await c.fetchrow('SELECT * FROM credentials WHERE code=$1',code)
            cred=Credential(code,r['name'],ValidityPeriod(r['valid_from'],r['valid_until']),r['blocked']) if r else None
            inside=await c.fetchval('SELECT inside FROM presence WHERE code=$1',code) or False
            allowed,reason=decide(cred,inside,direction,now)
            row=await c.fetchrow('INSERT INTO access_events(id,code,credential_code,direction,allowed,reason,created_at) VALUES($1,$2,$3,$4,$5,$6,$7) RETURNING *',UUID(event_id),code,code if r else None,direction,allowed,reason,now)
            if allowed: await c.execute('INSERT INTO presence(code,inside) VALUES($1,$2) ON CONFLICT(code) DO UPDATE SET inside=excluded.inside',code,direction=='in')
            await c.execute('INSERT INTO idempotency(key,event_id,payload) VALUES($1,$2,$3)',key,UUID(event_id),code+':'+direction)
            return self.event(row),True
    async def list_events(self,day=None,limit=100,offset=0):
        rows=await self.pool.fetch("SELECT * FROM access_events WHERE ($1::date IS NULL OR (created_at AT TIME ZONE 'UTC')::date=$1) ORDER BY created_at DESC,id DESC LIMIT $2 OFFSET $3",day,limit,offset)
        return [self.event(r) for r in rows]
    async def report(self,day):
        r=await self.pool.fetchrow("SELECT count(*) FILTER (WHERE allowed AND direction='in') AS entries,count(*) FILTER (WHERE allowed AND direction='out') AS exits,count(*) FILTER (WHERE NOT allowed) AS denied FROM access_events WHERE (created_at AT TIME ZONE 'UTC')::date=$1",day)
        return {'date':day.isoformat(),**dict(r)}
