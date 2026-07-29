from .base_tracker import BaseTracker


class NullTracker(BaseTracker):
    """
    Null Object Pattern: dipakai ketika config.tracking.enabled == False.
    Membuat CameraPipeline tidak perlu tahu/peduli apakah tracking aktif -
    ia selalu memanggil tracker.update(...), hasilnya saja yang kosong.
    """

    def update(self, detections, frame):
        return []
