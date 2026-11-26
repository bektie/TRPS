import asyncio
import os
from datetime import datetime, timedelta, timezone
from uuid import uuid4
import pytest
from gatelog.domain.models import Credential, ValidityPeriod
from gatelog.adapters.postgres import PostgresRepository

@pytest.mark.integration
@pytest.mark.skipif(not os.getenv('TEST_DATABASE_URL'), reason='Requires a migrated PostgreSQL database')
def test_concurrent_entry_and_idempotency():
    import asyncpg
    async def scenario():
        pool=await asyncpg.create_pool(os.environ['TEST_DATABASE_URL'],min_size=1,max_size=3)
        code=str(uuid4()); now=datetime.now(timezone.utc)
        try:
            repo=PostgresRepository(pool)
            await repo.issue(Credential(code,'Integration demo',ValidityPeriod(now-timedelta(days=1),now+timedelta(days=1))))
            first,second=await asyncio.gather(repo.record(code,'in',str(uuid4()),now,str(uuid4())),repo.record(code,'in',str(uuid4()),now,str(uuid4())))
            assert sum(e.allowed for e,_ in (first,second))==1
            key=str(uuid4()); a,_=await repo.record(code,'out',key,now,str(uuid4())); b,created=await repo.record(code,'out',key,now,str(uuid4()))
            assert a.id==b.id and not created
        finally:
            async with pool.acquire() as c, c.transaction():
                await c.execute('DELETE FROM idempotency WHERE event_id IN (SELECT id FROM access_events WHERE code=$1)',code)
                await c.execute('DELETE FROM access_events WHERE code=$1',code)
                await c.execute('DELETE FROM presence WHERE code=$1',code)
                await c.execute('DELETE FROM credentials WHERE code=$1',code)
            await pool.close()
    asyncio.run(scenario())
