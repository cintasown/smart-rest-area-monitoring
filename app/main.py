"""
Mode headless: menjalankan semua CameraWorker tanpa dashboard Streamlit.
Berguna untuk deployment server yang hanya butuh logging/DB/alert,
atau untuk debugging pipeline tanpa UI.

Untuk dashboard interaktif, jalankan:
    streamlit run app/dashboard/Home.py
(dashboard punya runtime sendiri yang embedded, lihat app/core/runtime.py)

Jalankan:
    python -m app.main
"""
import time
import signal
import sys

from app.core.runtime import build_runtime
from app.utils.logger import get_logger

logger = get_logger("main")


def main():
    logger.info("Membangun runtime & memulai semua CameraWorker...")
    runtime = build_runtime(
        cameras_path="config/cameras.yaml",
        profiles_path="config/profiles.yaml",
        db_path="data/events.db",
        start_workers=True,
    )
    logger.info(f"{len(runtime.workers)} kamera aktif: {list(runtime.workers.keys())}")

    def handle_shutdown(sig, frame):
        logger.info("Menghentikan semua worker...")
        for worker in runtime.workers.values():
            worker.stop()
        sys.exit(0)

    signal.signal(signal.SIGINT, handle_shutdown)
    signal.signal(signal.SIGTERM, handle_shutdown)

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        handle_shutdown(None, None)


if __name__ == "__main__":
    main()
