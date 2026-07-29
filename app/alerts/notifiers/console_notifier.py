from datetime import datetime
from .base_notifier import BaseNotifier


class ConsoleNotifier(BaseNotifier):
    """Notifier paling sederhana: print ke terminal. Ganti/​tambah dengan
    TelegramNotifier / WebhookNotifier di Fase 2 tanpa mengubah AlertManager."""

    def send(self, event_type: str, payload: dict):
        ts = datetime.fromtimestamp(payload.get("timestamp", 0)).strftime("%H:%M:%S")
        camera_id = payload.get("camera_id")
        if event_type == "person_detected":
            print(f"🚨 [{ts}] {camera_id}: {payload.get('count')} person terdeteksi di area terlarang!")
        elif event_type == "risk_alert":
            print(f"🚨 [{ts}] {camera_id}: RISK {payload.get('risk_level')} (score={payload.get('risk_score')})")
        else:
            print(f"[{ts}] {camera_id}: event '{event_type}' - {payload}")
