from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class Track:
    track_id: int
    bbox: tuple[int, int, int, int]
    cls_id: int
    cls_name: str


class BaseTracker(ABC):
    @abstractmethod
    def update(self, detections, frame) -> list[Track]:
        raise NotImplementedError
