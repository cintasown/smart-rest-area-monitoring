from .base_detector import BaseDetector, Detection

# Nama kelas COCO standar untuk classes yang umum dipakai (person + kendaraan)
COCO_NAMES = {
    0: "person",
    1: "bicycle",
    2: "car",
    3: "motorcycle",
    5: "bus",
    7: "truck",
}


class YoloDetector(BaseDetector):
    """
    Wrapper YOLO (ultralytics) yang mengimplementasikan BaseDetector.
    Import ultralytics dilakukan lazy di __init__ (bukan di top-level file)
    supaya modul lain di project tetap bisa di-import/diuji tanpa harus
    menginstall ultralytics dulu.
    """

    def __init__(self, model_path: str, classes: list[int], conf_threshold: float = 0.5, device: str = "cpu"):
        try:
            from ultralytics import YOLO
        except ImportError as e:
            raise ImportError(
                "Package 'ultralytics' belum terinstall. Jalankan: "
                "pip install ultralytics"
            ) from e

        self.model = YOLO(model_path)
        self.classes = classes
        self.conf_threshold = conf_threshold
        self.device = device

    def detect(self, frame) -> list[Detection]:
        results = self.model.predict(
            frame,
            classes=self.classes,
            conf=self.conf_threshold,
            device=self.device,
            verbose=False,
        )

        detections: list[Detection] = []
        if not results:
            return detections

        result = results[0]
        boxes = result.boxes
        if boxes is None:
            return detections

        for box in boxes:
            x1, y1, x2, y2 = [int(v) for v in box.xyxy[0].tolist()]
            cls_id = int(box.cls[0].item())
            conf = float(box.conf[0].item())
            cls_name = COCO_NAMES.get(cls_id, str(cls_id))
            detections.append(
                Detection(bbox=(x1, y1, x2, y2), cls_id=cls_id, cls_name=cls_name, conf=conf)
            )
        return detections
