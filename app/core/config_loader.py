"""
Config loader: membaca config/cameras.yaml + config/profiles.yaml,
menggabungkan (merge) profile ke tiap kamera, dan menghasilkan
objek CameraConfig yang sudah lengkap & konsisten.

Sengaja tidak pakai pydantic (supaya minim dependency di Fase 1),
tapi tetap divalidasi manual dengan pesan error yang jelas.
"""
from __future__ import annotations
import copy
import os
from dataclasses import dataclass, field
from typing import Any

import yaml


class ConfigError(Exception):
    pass


@dataclass
class DetectionConfig:
    enabled: bool = True
    model: str = "yolov8n.pt"
    classes: list[int] = field(default_factory=lambda: [0])
    conf_threshold: float = 0.5


@dataclass
class TrackingConfig:
    enabled: bool = False
    algorithm: str = "bytetrack"


@dataclass
class BehaviorConfig:
    enabled: bool = False
    rules: list[str] = field(default_factory=list)
    loitering_seconds: float = 30.0
    approach_distance_px: float = 80.0


@dataclass
class RiskConfig:
    enabled: bool = False
    weights: dict = field(default_factory=dict)
    thresholds: dict = field(
        default_factory=lambda: {"low": 30, "medium": 50, "high": 70, "critical": 85}
    )


@dataclass
class AlertConfig:
    cooldown_seconds: float = 10.0


@dataclass
class RoiConfig:
    polygon: list[list[int]] = field(default_factory=list)


@dataclass
class CameraConfig:
    camera_id: str
    name: str
    source: str  # rtsp url / path video / index webcam (string)
    profile: str
    detection: DetectionConfig
    tracking: TrackingConfig
    behavior: BehaviorConfig
    risk: RiskConfig
    alert: AlertConfig
    roi: RoiConfig


@dataclass
class AppConfig:
    cameras: dict[str, CameraConfig]


def _deep_merge(base: dict, override: dict) -> dict:
    """Merge dict 'override' ke atas 'base' secara rekursif."""
    result = copy.deepcopy(base)
    for key, value in (override or {}).items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = _deep_merge(result[key], value)
        else:
            result[key] = value
    return result


def load_config(cameras_path: str, profiles_path: str) -> AppConfig:
    if not os.path.exists(cameras_path):
        raise ConfigError(f"File konfigurasi tidak ditemukan: {cameras_path}")
    if not os.path.exists(profiles_path):
        raise ConfigError(f"File profile tidak ditemukan: {profiles_path}")

    with open(cameras_path, "r") as f:
        raw_cameras = yaml.safe_load(f) or {}
    with open(profiles_path, "r") as f:
        raw_profiles = yaml.safe_load(f) or {}

    profiles = raw_profiles.get("profiles", {})
    cameras_raw = raw_cameras.get("cameras", {})

    if not cameras_raw:
        raise ConfigError("Tidak ada kamera terdefinisi di cameras.yaml (key 'cameras' kosong).")

    cameras: dict[str, CameraConfig] = {}
    for camera_id, cam_raw in cameras_raw.items():
        profile_name = cam_raw.get("profile")
        if profile_name is None:
            raise ConfigError(f"[{camera_id}] wajib punya field 'profile'.")
        if profile_name not in profiles:
            raise ConfigError(
                f"[{camera_id}] profile '{profile_name}' tidak ditemukan di profiles.yaml."
            )

        merged = _deep_merge(profiles[profile_name], cam_raw)

        if "rtsp_url" not in merged and "source" not in merged:
            raise ConfigError(f"[{camera_id}] wajib punya 'rtsp_url' atau 'source'.")
        source = merged.get("source") or merged.get("rtsp_url")

        roi_raw = merged.get("roi", {}) or {}

        detection_raw = merged.get("detection", {}) or {}
        tracking_raw = merged.get("tracking", {}) or {}
        behavior_raw = merged.get("behavior", {}) or {}
        risk_raw = merged.get("risk", {}) or {}
        alert_raw = merged.get("alert", {}) or {}

        if tracking_raw.get("enabled") and not behavior_raw.get("enabled"):
            # valid: tracking bisa aktif tanpa behavior (opsional), tidak error,
            # hanya diinformasikan lewat log saat startup (lihat main.py)
            pass

        if behavior_raw.get("enabled") and not tracking_raw.get("enabled"):
            raise ConfigError(
                f"[{camera_id}] behavior tidak bisa aktif tanpa tracking. "
                f"Set tracking.enabled: true, atau behavior.enabled: false."
            )

        cam_cfg = CameraConfig(
            camera_id=camera_id,
            name=merged.get("name", camera_id),
            source=str(source),
            profile=profile_name,
            detection=DetectionConfig(
                enabled=detection_raw.get("enabled", True),
                model=detection_raw.get("model", "yolov8n.pt"),
                classes=detection_raw.get("classes", [0]),
                conf_threshold=detection_raw.get("conf_threshold", 0.5),
            ),
            tracking=TrackingConfig(
                enabled=tracking_raw.get("enabled", False),
                algorithm=tracking_raw.get("algorithm", "bytetrack"),
            ),
            behavior=BehaviorConfig(
                enabled=behavior_raw.get("enabled", False),
                rules=behavior_raw.get("rules", []),
                loitering_seconds=behavior_raw.get("loitering_seconds", 30.0),
                approach_distance_px=behavior_raw.get("approach_distance_px", 80.0),
            ),
            risk=RiskConfig(
                enabled=risk_raw.get("enabled", False),
                weights=risk_raw.get("weights", {}),
                thresholds=risk_raw.get(
                    "thresholds", {"low": 30, "medium": 50, "high": 70, "critical": 85}
                ),
            ),
            alert=AlertConfig(cooldown_seconds=alert_raw.get("cooldown_seconds", 10.0)),
            roi=RoiConfig(polygon=roi_raw.get("polygon", [])),
        )
        cameras[camera_id] = cam_cfg

    return AppConfig(cameras=cameras)
