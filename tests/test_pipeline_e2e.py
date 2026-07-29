"""
Test end-to-end TANPA ultralytics/streamlit - memverifikasi seluruh
arsitektur (config loader, ROI filter, Null Object pattern, EventBus,
AlertManager, EventRepository, CameraWorker) benar-benar terhubung
dan berjalan, memakai MockDetector sebagai pengganti YOLO asli.

Jalankan:
    python tests/test_pipeline_e2e.py
"""
import os
import sys
import time
import tempfile

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, PROJECT_ROOT)
os.chdir(PROJECT_ROOT)

from app.core.config_loader import load_config
from app.core.event_bus import EventBus
from app.core.frame_bus import FrameBus
from app.core.pipeline_factory import PipelineFactory
from app.core.camera_worker import CameraWorker
from app.storage.event_repository import EventRepository
from app.alerts.alert_manager import AlertManager
from app.alerts.notifiers.console_notifier import ConsoleNotifier

from tests.generate_sample_video import generate as generate_sample_video


def run_test():
    sample_video = os.path.join(PROJECT_ROOT, "tests", "sample_video.mp4")
    if not os.path.exists(sample_video):
        generate_sample_video(sample_video, seconds=6, fps=10)

    print("\n=== 1) Load config ===")
    config = load_config(
        os.path.join(PROJECT_ROOT, "config", "cameras.yaml"),
        os.path.join(PROJECT_ROOT, "config", "profiles.yaml"),
    )
    assert "camera_1" in config.cameras
    assert config.cameras["camera_1"].tracking.enabled is False
    print(f"OK - {len(config.cameras)} kamera termuat: {list(config.cameras.keys())}")

    print("\n=== 2) Override source jadi video sample (bukan RTSP asli) ===")
    for cam_cfg in config.cameras.values():
        cam_cfg.source = sample_video
    print("OK")

    print("\n=== 3) Build EventBus, FrameBus, Repository (temp db), AlertManager ===")
    event_bus = EventBus()
    frame_bus = FrameBus()

    tmp_db = tempfile.NamedTemporaryFile(suffix=".db", delete=False).name
    repository = EventRepository(db_path=tmp_db)

    received_events = []

    def capture(event_type, payload):
        received_events.append((event_type, payload))

    event_bus.subscribe("person_detected", repository.save_event)
    event_bus.subscribe("person_detected", capture)

    cooldowns = {cid: 1.0 for cid in config.cameras}  # cooldown pendek untuk test cepat
    alert_manager = AlertManager(cooldowns=cooldowns, notifiers=[ConsoleNotifier()])
    event_bus.subscribe("person_detected", alert_manager.handle)
    print("OK")

    print("\n=== 4) Build pipeline via PipelineFactory (MockDetector, tanpa ultralytics) ===")
    factory = PipelineFactory(event_bus, use_mock_detector=True)
    pipelines = {cid: factory.build(cid, cfg) for cid, cfg in config.cameras.items()}
    for cid, pipeline in pipelines.items():
        print(f"  - {cid}: tracker={type(pipeline.tracker).__name__}, "
              f"behavior_engine={type(pipeline.behavior_engine).__name__}, "
              f"roi_active={pipeline.roi_manager.is_active()}")
    print("OK")

    print("\n=== 5) Jalankan CameraWorker selama beberapa detik ===")
    workers = []
    for cid, cfg in config.cameras.items():
        worker = CameraWorker(cid, cfg, pipelines[cid], frame_bus, target_fps=15)
        worker.start()
        workers.append(worker)

    time.sleep(4)

    for worker in workers:
        worker.stop()
    for worker in workers:
        worker.join(timeout=2)
    print("OK - semua worker berhenti")

    print("\n=== 6) Verifikasi FrameBus terisi untuk semua kamera ===")
    for cid in config.cameras:
        entry = frame_bus.get(cid)
        assert entry is not None, f"FrameBus kosong untuk {cid}"
        assert entry["frame"] is not None
        assert entry["result"].camera_id == cid
    print("OK - semua kamera punya frame + result terbaru")

    print("\n=== 7) Verifikasi event mengalir (person_detected) ===")
    print(f"Jumlah event tertangkap selama test: {len(received_events)}")
    assert len(received_events) > 0, "Tidak ada event person_detected yang tertangkap!"
    print("OK")

    print("\n=== 8) Verifikasi event tersimpan ke DB (EventRepository) ===")
    rows = repository.query_recent(limit=50)
    print(f"Jumlah baris di DB: {len(rows)}")
    assert len(rows) > 0
    print("Contoh baris:", rows[0])

    print("\n✅ SEMUA TEST LULUS - arsitektur Fase 1 terhubung & berjalan end-to-end.")


if __name__ == "__main__":
    run_test()
