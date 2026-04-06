"""Classification engine — config-driven, no hardcoded serials or keywords.

Ported from ~/Atlas/bin/plaud_classify.py with config parameterization.
"""

import re

from plaud_pipeline.config import PlaudConfig


def resolve_device(serial_number: str, scene: int, cfg: PlaudConfig) -> str:
    """Resolve device type from serial number and scene."""
    if scene == 101:
        return "zoom"
    return cfg.devices.get(serial_number, "unknown")


def classify_category(
    title: str,
    device: str,
    speakers: int,
    duration_str: str,
    cfg: PlaudConfig,
) -> tuple[str, str]:
    """Hybrid rule-based categorizer. Returns (category, confidence)."""
    title_lower = title.lower()

    dur_sec = 0
    m = re.match(r"(?:(\d+)h\s*)?(?:(\d+)m\s*)?(\d+)s", duration_str)
    if m:
        dur_sec = int(m.group(1) or 0) * 3600 + int(m.group(2) or 0) * 60 + int(m.group(3))

    work_kw = cfg.work_keywords
    personal_kw = cfg.personal_keywords

    # High confidence rules
    if device == "pin" and speakers <= 1:
        if personal_kw and any(kw in title_lower for kw in personal_kw):
            return "personal-diary", "high"

    if device == "pin" and speakers <= 1 and dur_sec < 180:
        return "voice-memo", "high"

    if device == "pin" and speakers <= 1:
        if not work_kw or not any(kw in title_lower for kw in work_kw):
            return "personal-diary", "high"

    if device == "note" and work_kw:
        if any(kw in title_lower for kw in work_kw):
            return "work-meeting", "high"

    if re.search(r"1-1|1on1|f2f.*1-1|<>", title_lower):
        return "work-1on1", "high"

    if "interview" in title_lower:
        return "interview", "high"

    if device == "pin" and speakers > 1 and personal_kw:
        if any(kw in title_lower for kw in personal_kw):
            return "personal-conversation", "high"

    if device == "note" and speakers <= 1:
        return "voice-memo", "hold"

    # Fallback by device
    if device == "note":
        return "work-meeting", "hold"
    if device == "pin" and speakers > 1:
        return "personal-conversation", "hold"
    if device == "pin":
        return "personal-diary", "hold"
    if device == "zoom":
        return "work-meeting", "high"

    return "voice-memo", "hold"


def classify_sensitivity(category: str, device: str) -> str:
    """Determine sensitivity from category + device."""
    if category in ("personal-diary", "personal-conversation"):
        return "personal"
    if category in ("work-meeting", "work-1on1", "interview"):
        return "work"
    if category == "voice-memo":
        return "personal" if device == "pin" else "unknown"
    return "unknown"
