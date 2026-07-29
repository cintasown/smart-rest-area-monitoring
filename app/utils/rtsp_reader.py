import time
import cv2

from app.utils.logger import get_logger

logger = get_logger(__name__)


class RtspReader:
    """
    Wrapper cv2.VideoCapture yang mendukung:
    - RTSP url ("rtsp://...")
    - path file video (".mp4", ".avi", untuk testing tanpa CCTV asli)
    - index webcam ("0", "1", ...)

    Auto-reconnect jika koneksi RTSP putus. Jika source adalah file video
    dan videonya habis, otomatis di-loop dari awal (berguna untuk demo).
    """

    def __init__(self, source: str, reconnect_delay: float = 2.0):
        self.source = source
        self.reconnect_delay = reconnect_delay
        self.cap = None
        self._is_file = self._looks_like_local_file(source)

    @staticmethod
    def _looks_like_local_file(source: str) -> bool:
        return not source.startswith("rtsp://") and not source.startswith("http")

    def connect(self):
        cap_source = int(self.source) if self.source.isdigit() else self.source
        self.cap = cv2.VideoCapture(cap_source)
        if not self.cap.isOpened():
            logger.warning(f"Gagal membuka source '{self.source}', akan dicoba lagi.")
            self.cap = None

    def read(self):
        if self.cap is None or not self.cap.isOpened():
            self.connect()
            if self.cap is None:
                time.sleep(self.reconnect_delay)
                return None

        ok, frame = self.cap.read()
        if not ok or frame is None:
            if self._is_file:
                # Loop video file dari awal - berguna untuk simulasi/demo
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                ok, frame = self.cap.read()
                if ok:
                    return frame
            logger.warning(f"Gagal membaca frame dari '{self.source}', reconnect...")
            self.cap.release()
            self.cap = None
            time.sleep(self.reconnect_delay)
            return None

        return frame

    def release(self):
        if self.cap is not None:
            self.cap.release()
            self.cap = None
