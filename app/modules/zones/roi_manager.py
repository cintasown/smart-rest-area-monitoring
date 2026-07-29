import cv2
import numpy as np


class RoiManager:
    """
    Mengelola satu polygon ROI (area terlarang / area parkir) per kamera,
    dan memfilter deteksi supaya hanya yang titik acuannya (bottom-center
    bbox) berada di dalam ROI yang dianggap relevan.

    Jika polygon kosong ([]), berarti "seluruh frame" dianggap ROI
    (tidak ada filtering) - berguna untuk kamera yang belum di-setting ROI-nya.
    """

    def __init__(self, polygon: list[list[int]]):
        self.polygon = np.array(polygon, dtype=np.int32) if polygon else None

    def is_active(self) -> bool:
        return self.polygon is not None and len(self.polygon) >= 3

    def contains_point(self, point) -> bool:
        if not self.is_active():
            return True  # tidak ada ROI = seluruh frame dianggap valid
        result = cv2.pointPolygonTest(self.polygon, point, False)
        return result >= 0

    def filter_in_roi(self, detections):
        if not self.is_active():
            return detections
        filtered = []
        for det in detections:
            x1, y1, x2, y2 = det.bbox
            ref_point = (int((x1 + x2) / 2), int(y2))  # bottom-center bbox
            if self.contains_point(ref_point):
                filtered.append(det)
        return filtered

    def draw(self, frame):
        if self.is_active():
            cv2.polylines(frame, [self.polygon], isClosed=True, color=(0, 0, 255), thickness=2)
        return frame
