class RiskScorer:
    """Menghitung risk score dari kumpulan BehaviorEvent (Fase 6, Kamera 4)."""

    def __init__(self, weights: dict, thresholds: dict):
        self.weights = weights
        self.thresholds = thresholds

    def score(self, behavior_events):
        total = sum(self.weights.get(e.rule_name, 0) for e in behavior_events)
        total = min(total, 100)
        return total, self._level(total)

    def _level(self, score):
        t = self.thresholds
        if score >= t.get("critical", 85):
            return "CRITICAL"
        if score >= t.get("high", 70):
            return "HIGH"
        if score >= t.get("medium", 50):
            return "MEDIUM"
        return "LOW"
