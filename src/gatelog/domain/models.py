from dataclasses import dataclass
from datetime import datetime
from typing import Literal
Direction = Literal['in','out']
@dataclass(frozen=True)
class ValidityPeriod:
    start: datetime
    end: datetime
    def __post_init__(self):
        if self.start.tzinfo is None or self.end.tzinfo is None or self.start >= self.end:
            raise ValueError('Invalid validity period')
    def contains(self, now: datetime) -> bool:
        return self.start <= now < self.end
@dataclass(frozen=True)
class Credential:
    code: str
    name: str
    period: ValidityPeriod
    blocked: bool = False
@dataclass(frozen=True)
class Presence:
    code: str
    inside: bool = False
@dataclass(frozen=True)
class AccessEvent:
    id: str
    code: str
    direction: Direction
    allowed: bool
    reason: str
    occurred_at: datetime

def decide(credential: Credential | None, inside: bool, direction: Direction, now: datetime) -> tuple[bool,str]:
    if credential is None:
        return False, 'unknown_credential'
    if direction == 'out':
        return (True,'exit_allowed') if inside else (False,'already_outside')
    if credential.blocked:
        return False,'blocked'
    if not credential.period.contains(now):
        return False,'outside_validity'
    if inside:
        return False,'already_inside'
    return True,'entry_allowed'
