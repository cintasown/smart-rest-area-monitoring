import threading
from collections import defaultdict


class EventBus:
    """Pub-sub sederhana. subscribe(event_type, handler) lalu publish(event_type, payload)."""

    def __init__(self):
        self._subscribers: dict[str, list] = defaultdict(list)
        self._lock = threading.Lock()

    def subscribe(self, event_type: str, handler):
        with self._lock:
            self._subscribers[event_type].append(handler)

    def publish(self, event_type: str, payload: dict):
        with self._lock:
            handlers = list(self._subscribers.get(event_type, []))
        for handler in handlers:
            try:
                handler(event_type, payload)
            except Exception as e:
                # Satu handler error tidak boleh menghentikan handler lain
                # atau menghentikan pipeline deteksi.
                print(f"[EventBus] Handler '{handler}' error untuk event '{event_type}': {e}")
