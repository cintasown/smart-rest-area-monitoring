"""
BehaviorEngine: agregator sub-rule yang aktif untuk kamera dengan
behavior.enabled == True (Kamera 4, mulai Fase 4).

RULE_REGISTRY sengaja masih kosong di Fase 1 karena rule-rule
(loitering, vehicle_approach, dst.) belum diimplementasikan.
Lihat roadmap Fase 4 & 5.
"""
from .base_behavior import BaseBehaviorEngine

RULE_REGISTRY: dict = {
    # "loitering": LoiteringRule,               # Fase 4
    # "vehicle_approach": VehicleApproachRule,  # Fase 4
    # "vehicle_switching": VehicleSwitchingRule, # Fase 4
    # "peeking": PeekingRule,                          # Fase 5
    # "door_window_interaction": DoorWindowRule,       # Fase 5
    # "object_handling": ObjectHandlingRule,           # Fase 5
}


class BehaviorEngine(BaseBehaviorEngine):
    def __init__(self, active_rules):
        self.active_rules = active_rules

    @classmethod
    def from_rule_names(cls, rule_names, behavior_cfg):
        rules = []
        for name in rule_names:
            if name not in RULE_REGISTRY:
                raise NotImplementedError(
                    f"Behavior rule '{name}' belum diimplementasikan "
                    f"(dijadwalkan di Fase 4/5 roadmap)."
                )
            rules.append(RULE_REGISTRY[name](behavior_cfg))
        return cls(rules)

    def analyze(self, tracks, frame, timestamp):
        events = []
        for rule in self.active_rules:
            events.extend(rule.evaluate(tracks, frame, timestamp))
        return events
