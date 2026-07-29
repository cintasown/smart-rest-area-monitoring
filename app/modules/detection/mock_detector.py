import random
from .base_detector import BaseDetector, Detection


class MockDetector(BaseDetector):
    """
    Detector palsu untuk keperluan testing tanpa YOLO/ultralytics.
    Menghasilkan 0-2 deteksi 'person' pada posisi acak setiap frame.
    JANGAN dipakai di produksi — hanya untuk memverifikasi pipeline,
    config, event bus, dan dashboard berjalan sebelum model asli dipasang.
    """

    def __init__(self, spawn_probability: float = 0.5, frame_size=(640, 480)):
        self.spawn_probability = spawn_probability
        self.w, self.h = frame_size

    def detect(self, frame) -> list[Detection]:
        detections = []
        if random.random() < self.spawn_probability:
            x1 = random.randint(0, self.w - 100)
            y1 = random.randint(0, self.h - 150)
            x2 = x1 + random.randint(40, 100)
            y2 = y1 + random.randint(80, 150)
            detections.append(
                Detection(bbox=(x1, y1, x2, y2), cls_id=0, cls_name="person", conf=round(random.uniform(0.5, 0.95), 2))
            )
        return detections
