import threading
import time

from app.utils.rtsp_reader import RtspReader
from app.utils.logger import get_logger

logger = get_logger(__name__)


class CameraWorker(threading.Thread):
    """
    Satu thread per kamera: baca frame -> jalankan CameraPipeline -> simpan
    hasil ke FrameBus. Independen sepenuhnya dari kamera lain - kalau satu
    RTSP putus/lag, kamera lain tidak terganggu.
    """

    def __init__(self, camera_id, cfg, pipeline, frame_bus, target_fps: float = 10.0):
        super().__init__(daemon=True, name=f"CameraWorker-{camera_id}")
        self.camera_id = camera_id
        self.cfg = cfg
        self.reader = RtspReader(cfg.source)
        self.pipeline = pipeline
        self.frame_bus = frame_bus
        self._stop_event = threading.Event()
        self._min_interval = 1.0 / target_fps if target_fps > 0 else 0

    def run(self):
        logger.info(f"[{self.camera_id}] worker dimulai, source={self.cfg.source}")
        self.reader.connect()
        while not self._stop_event.is_set():
            loop_start = time.time()
            frame = self.reader.read()
            if frame is None:
                time.sleep(0.1)
                continue

            timestamp = time.time()
            try:
                result = self.pipeline.process(frame, timestamp)
            except Exception as e:
                logger.error(f"[{self.camera_id}] error saat pipeline.process: {e}")
                time.sleep(0.5)
                continue

            self.frame_bus.update(self.camera_id, frame, result)

            elapsed = time.time() - loop_start
            sleep_time = self._min_interval - elapsed
            if sleep_time > 0:
                time.sleep(sleep_time)

        self.reader.release()
        logger.info(f"[{self.camera_id}] worker berhenti")

    def stop(self):
        self._stop_event.set()
