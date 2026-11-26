from datetime import datetime,timedelta,timezone
from uuid import uuid4
import pytest

def issue(c,h,code='A'):
    now=datetime.now(timezone.utc); return c.post('/v1/credentials',headers=h,json={'code':code,'name':'Demo','valid_from':(now-timedelta(days=1)).isoformat(),'valid_until':(now+timedelta(days=1)).isoformat()})
def event(c,h,direction='in',code='A',key=None):
    return c.post('/v1/events',headers={**h,'Idempotency-Key':key or str(uuid4())},json={'code':code,'direction':direction})
def test_health(client): assert client.get('/health').json()=={'status':'ok'}
def test_version(client): assert client.get('/version').status_code==200
def test_auth(client): assert client.get('/v1/events').status_code==401
def test_wrong_password(client): assert client.post('/v1/auth/login',json={'username':'admin','password':'wrong'}).status_code==401
def test_role(client):
    t=client.post('/v1/auth/login',json={'username':'operator','password':'operator-test-pass'}).json()['access_token']
    assert issue(client,{'Authorization':'Bearer '+t}).status_code==403
def test_issue_duplicate(client,headers):
    assert issue(client,headers).status_code==201
    assert issue(client,headers).status_code==409
def test_entry(client,headers):
    issue(client,headers); assert event(client,headers).json()['allowed'] is True
    assert event(client,headers).json()['reason']=='already_inside'
def test_exit(client,headers):
    issue(client,headers); event(client,headers); assert event(client,headers,'out').json()['allowed'] is True
    assert event(client,headers,'out').json()['allowed'] is False
def test_blocked_exit(client,headers):
    issue(client,headers); event(client,headers); assert client.post('/v1/credentials/A/blocks',headers=headers).status_code==200
    assert event(client,headers,'out').json()['allowed'] is True
    assert event(client,headers).json()['reason']=='blocked'
def test_repeat(client,headers):
    issue(client,headers); a=event(client,headers,key='repeat'); b=event(client,headers,key='repeat')
    assert a.json()==b.json(); assert event(client,headers,'out',key='repeat').status_code==422
    assert len(client.get('/v1/events',headers=headers).json()['items'])==1
def test_journal(client,headers):
    assert client.get('/v1/events',headers=headers).json()['items']==[]
    event(client,headers,code='UNKNOWN'); rows=client.get('/v1/events',headers=headers).json()['items']; assert rows[0]['reason']=='unknown_credential'
    assert client.get('/v1/events?limit=0',headers=headers).status_code==422
def test_report(client,headers):
    issue(client,headers); event(client,headers); event(client,headers,'out'); event(client,headers,code='UNKNOWN')
    day=datetime.now(timezone.utc).date().isoformat(); r=client.get('/v1/reports/'+day,headers=headers).json()
    assert (r['entries'],r['exits'],r['denied'])==(1,1,1)
def test_validation(client,headers):
    r=event(client,headers,'wrong'); assert r.status_code==422; assert r.json()['request_id']==r.headers['X-Request-Id']
def test_refresh(client):
    tokens=client.post('/v1/auth/login',json={'username':'admin','password':'admin-test-pass'}).json()
    assert client.post('/v1/auth/refresh',json={'refresh_token':tokens['refresh_token']}).status_code==200
    assert client.post('/v1/auth/refresh',json={'refresh_token':tokens['access_token']}).status_code==401
