from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class Detection:
    bbox: tuple[int, int, int, int]  # (x1, y1, x2, y2)
    cls_id: int
    cls_name: str
    conf: float


class BaseDetector(ABC):
    @abstractmethod
    def detect(self, frame) -> list[Detection]:
        """Menjalankan deteksi pada satu frame, return list Detection."""
        raise NotImplementedError
