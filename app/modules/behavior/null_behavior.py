from .base_behavior import BaseBehaviorEngine


class NullBehaviorEngine(BaseBehaviorEngine):
    """Null Object Pattern: dipakai ketika config.behavior.enabled == False."""

    def analyze(self, tracks, frame, timestamp):
        return []
