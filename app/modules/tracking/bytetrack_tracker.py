from .base_tracker import BaseTracker


class ByteTrackTracker(BaseTracker):
    """
    Placeholder untuk Fase 3. Akan membungkus implementasi ByteTrack
    (mis. dari package 'ultralytics' built-in tracker atau 'supervision').
    Sengaja belum diisi penuh di Fase 1 karena Fase 1 hanya untuk
    Kamera 1-3 (tracking dinonaktifkan / NullTracker).
    """

    def __init__(self, *args, **kwargs):
        pass

    def update(self, detections, frame):
        raise NotImplementedError(
            "ByteTrackTracker belum diimplementasikan. "
            "Ini adalah bagian dari Fase 3 (Kamera 4 - tracking)."
        )
