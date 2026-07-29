"""
Runtime builder.

PENTING soal arsitektur proses:
CameraWorker (thread yang baca RTSP + jalankan pipeline) dan dashboard
Streamlit HARUS berada di proses Python yang SAMA supaya FrameBus
(in-memory, thread-safe) bisa dibaca langsung oleh dashboard tanpa
perlu Redis/IPC di Fase 1.

Karena itu:
- `streamlit run app/dashboard/Home.py` -> Home.py memanggil
  build_runtime() SEKALI (dibungkus st.cache_resource) lalu men-start
  semua CameraWorker di proses Streamlit itu sendiri.
- `python app/main.py` -> mode headless (tanpa dashboard), berguna untuk
  server yang hanya mencatat event ke DB tanpa UI.

Kalau nanti scale ke banyak kamera lintas mesin, ganti isi fungsi ini
untuk memakai Redis-backed FrameBus/EventBus -- kontrak class lain
(CameraPipeline, dst.) tidak perlu berubah.
"""
from __future__ import annotations
from dataclasses import dataclass

from app.core.config_loader import load_config, AppConfig
from app.core.event_bus import EventBus
from app.core.frame_bus import FrameBus
from app.core.pipeline_factory import PipelineFactory
from app.core.camera_worker import CameraWorker
from app.storage.event_repository import EventRepository
from app.alerts.alert_manager import AlertManager
from app.alerts.notifiers.console_notifier import ConsoleNotifier
from app.utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class Runtime:
    config: AppConfig
    event_bus: EventBus
    frame_bus: FrameBus
    repository: EventRepository
    alert_manager: AlertManager
    workers: dict[str, CameraWorker]


def build_runtime(
    cameras_path: str = "config/cameras.yaml",
    profiles_path: str = "config/profiles.yaml",
    db_path: str = "data/events.db",
    start_workers: bool = True,
) -> Runtime:
    config = load_config(cameras_path, profiles_path)

    event_bus = EventBus()
    frame_bus = FrameBus()
    repository = EventRepository(db_path=db_path)

    cooldowns = {cid: cfg.alert.cooldown_seconds for cid, cfg in config.cameras.items()}
    alert_manager = AlertManager(cooldowns=cooldowns, notifiers=[ConsoleNotifier()])

    # EventBus wiring: setiap event disimpan ke DB dan dievaluasi AlertManager
    event_bus.subscribe("person_detected", repository.save_event)
    event_bus.subscribe("person_detected", alert_manager.handle)
    event_bus.subscribe("risk_alert", repository.save_event)
    event_bus.subscribe("risk_alert", alert_manager.handle)

    factory = PipelineFactory(event_bus)

    workers: dict[str, CameraWorker] = {}
    for camera_id, cam_cfg in config.cameras.items():
        pipeline = factory.build(camera_id, cam_cfg)
        worker = CameraWorker(camera_id, cam_cfg, pipeline, frame_bus)
        workers[camera_id] = worker
        if start_workers:
            worker.start()
            logger.info(f"CameraWorker '{camera_id}' started (source={cam_cfg.source}, profile={cam_cfg.profile})")

    return Runtime(
        config=config,
        event_bus=event_bus,
        frame_bus=frame_bus,
        repository=repository,
        alert_manager=alert_manager,
        workers=workers,
    )
