from datetime import datetime, timezone
from typing import Protocol, Callable
from uuid import uuid4
from gatelog.domain.models import Direction, AccessEvent
class Repository(Protocol):
    async def record(self, code: str, direction: Direction, key: str, now: datetime, event_id: str) -> tuple[AccessEvent,bool]: ...
class Publisher(Protocol):
    async def publish(self, event: AccessEvent) -> None: ...
class AccessService:
    def __init__(self, repo: Repository, publisher: Publisher, clock: Callable[[],datetime] = lambda: datetime.now(timezone.utc)):
        self.repo, self.publisher, self.clock = repo, publisher, clock
    async def register(self, code: str, direction: Direction, key: str) -> AccessEvent:
        event, created = await self.repo.record(code,direction,key,self.clock(),str(uuid4()))
        if created:
            await self.publisher.publish(event)
        return event
