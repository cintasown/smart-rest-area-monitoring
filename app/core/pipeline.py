from dataclasses import dataclass


@dataclass
class PipelineResult:
    camera_id: str
    detections: list
    tracks: list
    behavior_events: list
    risk_score: float | None
    risk_level: str | None


class CameraPipeline:
    """
    Orchestrator tunggal untuk SEMUA kamera. Perilaku berbeda antar kamera
    ditentukan oleh objek strategi (detector/tracker/behavior_engine/risk_scorer)
    yang di-inject oleh PipelineFactory berdasarkan config - BUKAN oleh
    percabangan kode di kelas ini.

    Kamera 1-3 (Fase 1): tracker = NullTracker, behavior_engine = NullBehaviorEngine,
    risk_scorer = None -> otomatis hanya menjalankan detection + ROI filter + alert count.

    Kamera 4 (Fase 3-6): tracker & behavior_engine adalah implementasi asli
    -> pipeline yang sama ini otomatis menjalankan tracking + behavior + risk.
    """

    def __init__(self, camera_id, detector, tracker, behavior_engine,
                 risk_scorer, roi_manager, event_bus):
        self.camera_id = camera_id
        self.detector = detector
        self.tracker = tracker
        self.behavior_engine = behavior_engine
        self.risk_scorer = risk_scorer
        self.roi_manager = roi_manager
        self.event_bus = event_bus

    def process(self, frame, timestamp) -> PipelineResult:
        detections = self.detector.detect(frame)
        detections = self.roi_manager.filter_in_roi(detections)

        tracks = self.tracker.update(detections, frame)
        behavior_events = self.behavior_engine.analyze(tracks, frame, timestamp)

        risk_score, risk_level = (None, None)
        if self.risk_scorer and behavior_events:
            risk_score, risk_level = self.risk_scorer.score(behavior_events)

        # Fase 1: kamera tanpa tracking/behavior -> alert dasar "ada person di ROI"
        if not self.tracker_is_active() and detections:
            self.event_bus.publish("person_detected", {
                "camera_id": self.camera_id,
                "count": len(detections),
                "timestamp": timestamp,
            })

        if risk_level in ("HIGH", "CRITICAL"):
            self.event_bus.publish("risk_alert", {
                "camera_id": self.camera_id,
                "risk_score": risk_score,
                "risk_level": risk_level,
                "events": [e.__dict__ for e in behavior_events],
                "timestamp": timestamp,
            })

        return PipelineResult(self.camera_id, detections, tracks,
                               behavior_events, risk_score, risk_level)

    def tracker_is_active(self) -> bool:
        """True jika tracker BUKAN NullTracker (dipakai untuk keputusan alert dasar)."""
        from app.modules.tracking.null_tracker import NullTracker
        return not isinstance(self.tracker, NullTracker)
