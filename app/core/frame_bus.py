import threading
import time


class FrameBus:
    """
    Menyimpan frame + hasil pipeline TERBARU per kamera, thread-safe.
    Dashboard Streamlit membaca dari sini (polling), tidak pernah
    langsung bicara ke RTSP/CameraWorker.
    """

    def __init__(self):
        self._lock = threading.Lock()
        self._store: dict[str, dict] = {}

    def update(self, camera_id: str, frame, result):
        with self._lock:
            self._store[camera_id] = {
                "frame": frame,
                "result": result,
                "updated_at": time.time(),
            }

    def get(self, camera_id: str):
        with self._lock:
            entry = self._store.get(camera_id)
            return dict(entry) if entry else None

    def all_camera_ids(self):
        with self._lock:
            return list(self._store.keys())
