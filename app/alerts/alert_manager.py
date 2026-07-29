import time
import threading


class AlertManager:
    """Menerapkan cooldown per kamera sebelum meneruskan event ke notifier,
    supaya tidak banjir alert di setiap frame selama person masih ada di ROI."""

    def __init__(self, cooldowns: dict[str, float], notifiers: list | None = None):
        self.cooldowns = cooldowns
        self.notifiers = notifiers or []
        self._last_alert_time: dict[str, float] = {}
        self._lock = threading.Lock()

    def handle(self, event_type: str, payload: dict):
        camera_id = payload.get("camera_id")
        now = time.time()
        cooldown = self.cooldowns.get(camera_id, 10.0)

        with self._lock:
            last = self._last_alert_time.get(camera_id, 0)
            if now - last < cooldown:
                return
            self._last_alert_time[camera_id] = now

        for notifier in self.notifiers:
            notifier.send(event_type, payload)
