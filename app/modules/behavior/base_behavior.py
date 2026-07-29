from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class BehaviorEvent:
    rule_name: str
    track_id: int | None
    severity: float
    detail: dict


class BaseBehaviorEngine(ABC):
    @abstractmethod
    def analyze(self, tracks, frame, timestamp) -> list[BehaviorEvent]:
        raise NotImplementedError
