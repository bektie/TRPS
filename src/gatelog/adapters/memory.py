import asyncio
from dataclasses import replace
from gatelog.domain.models import AccessEvent, decide
from gatelog.domain.errors import Conflict, NotFound, InvalidReplay
class MemoryRepository:
    def __init__(self):
        self.credentials, self.presence, self.events, self.keys = {}, {}, [], {}
        self.lock = asyncio.Lock()
    async def issue(self, credential):
        async with self.lock:
            if credential.code in self.credentials: raise Conflict('duplicate_code')
            self.credentials[credential.code] = credential
    async def block(self, code):
        async with self.lock:
            if code not in self.credentials: raise NotFound('unknown_credential')
            self.credentials[code] = replace(self.credentials[code],blocked=True)
    async def record(self, code, direction, key, now, event_id):
        async with self.lock:
            if key in self.keys:
                old = self.keys[key]
                if (old.code,old.direction) != (code,direction): raise InvalidReplay('key_payload_mismatch')
                return old,False
            allowed, reason = decide(self.credentials.get(code),self.presence.get(code,False),direction,now)
            event = AccessEvent(event_id,code,direction,allowed,reason,now)
            if allowed: self.presence[code] = direction == 'in'
            self.events.append(event); self.keys[key] = event
            return event,True
    async def list_events(self, day=None, limit=100, offset=0):
        rows = [e for e in reversed(self.events) if day is None or e.occurred_at.date()==day]
        return rows[offset:offset+limit]
    async def report(self, day):
        rows = [e for e in self.events if e.occurred_at.date()==day]
        return {'date': day.isoformat(), 'entries':sum(e.allowed and e.direction=='in' for e in rows),'exits':sum(e.allowed and e.direction=='out' for e in rows),'denied':sum(not e.allowed for e in rows)}
