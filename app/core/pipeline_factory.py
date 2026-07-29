from app.modules.detection.yolo_detector import YoloDetector
from app.modules.detection.mock_detector import MockDetector
from app.modules.tracking.bytetrack_tracker import ByteTrackTracker
from app.modules.tracking.botsort_tracker import BotSortTracker
from app.modules.tracking.null_tracker import NullTracker
from app.modules.behavior.behavior_engine import BehaviorEngine
from app.modules.behavior.null_behavior import NullBehaviorEngine
from app.modules.risk.risk_scorer import RiskScorer
from app.modules.zones.roi_manager import RoiManager
from app.core.pipeline import CameraPipeline

TRACKER_REGISTRY = {
    "bytetrack": ByteTrackTracker,
    "botsort": BotSortTracker,
}


class PipelineFactory:
    """
    Merakit CameraPipeline dari CameraConfig. Ini SATU-SATUNYA tempat yang
    memutuskan strategi mana yang dipakai berdasarkan flag enabled/disabled
    di config. Menambah kamera baru tidak memerlukan perubahan di kelas ini.
    """

    def __init__(self, event_bus, use_mock_detector: bool = False):
        self.event_bus = event_bus
        # use_mock_detector=True berguna untuk testing pipeline tanpa
        # menginstall ultralytics / tanpa GPU (lihat tests/).
        self.use_mock_detector = use_mock_detector

    def build(self, camera_id: str, cfg) -> CameraPipeline:
        if self.use_mock_detector:
            detector = MockDetector()
        else:
            detector = YoloDetector(
                model_path=cfg.detection.model,
                classes=cfg.detection.classes,
                conf_threshold=cfg.detection.conf_threshold,
            )

        if cfg.tracking.enabled:
            tracker_cls = TRACKER_REGISTRY.get(cfg.tracking.algorithm)
            if tracker_cls is None:
                raise ValueError(
                    f"[{camera_id}] algoritma tracking '{cfg.tracking.algorithm}' tidak dikenal. "
                    f"Pilihan: {list(TRACKER_REGISTRY.keys())}"
                )
            tracker = tracker_cls()
        else:
            tracker = NullTracker()

        if cfg.behavior.enabled:
            behavior_engine = BehaviorEngine.from_rule_names(cfg.behavior.rules, cfg.behavior)
            risk_scorer = RiskScorer(cfg.risk.weights, cfg.risk.thresholds)
        else:
            behavior_engine = NullBehaviorEngine()
            risk_scorer = None

        roi_manager = RoiManager(cfg.roi.polygon)

        return CameraPipeline(
            camera_id=camera_id,
            detector=detector,
            tracker=tracker,
            behavior_engine=behavior_engine,
            risk_scorer=risk_scorer,
            roi_manager=roi_manager,
            event_bus=self.event_bus,
        )
