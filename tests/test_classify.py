"""Tests for classification engine — ported from Atlas tests/test_plaud_classify.py."""

from plaud_pipeline.classify import resolve_device, classify_category, classify_sensitivity
from plaud_pipeline.config import PlaudConfig


def _cfg(**overrides) -> PlaudConfig:
    defaults = dict(
        devices={"8820B50253581945": "pin", "8883164043105543": "note"},
        work_keywords=["meeting", "standup", "sprint", "board", "strateg"],
        personal_keywords=["diary", "reflection", "дневник", "conversation"],
    )
    defaults.update(overrides)
    return PlaudConfig(**defaults)


# --- resolve_device ---

def test_pin_serial():
    cfg = _cfg()
    assert resolve_device("8820B50253581945", 1, cfg) == "pin"

def test_note_serial():
    cfg = _cfg()
    assert resolve_device("8883164043105543", 1, cfg) == "note"

def test_zoom_scene():
    cfg = _cfg()
    assert resolve_device("anything", 101, cfg) == "zoom"

def test_unknown_serial():
    cfg = _cfg()
    assert resolve_device("9999999999999999", 1, cfg) == "unknown"


# --- classify_category ---

def test_sub_minute_voice_memo():
    cfg = _cfg()
    cat, _ = classify_category("Quick thought", "pin", 1, "49s", cfg)
    assert cat == "voice-memo"

def test_pin_solo_diary():
    cfg = _cfg()
    cat, conf = classify_category("Дневник утро", "pin", 1, "8m 46s", cfg)
    assert cat == "personal-diary"

def test_note_work_keyword():
    cfg = _cfg()
    cat, conf = classify_category("Board Meeting", "note", 3, "1h 2m 3s", cfg)
    assert cat == "work-meeting"
    assert conf == "high"

def test_1on1_pattern():
    cfg = _cfg()
    cat, _ = classify_category("John 1-1 weekly", "note", 2, "30m 0s", cfg)
    assert cat == "work-1on1"

def test_interview():
    cfg = _cfg()
    cat, _ = classify_category("Interview with candidate", "pin", 2, "45m 0s", cfg)
    assert cat == "interview"


# --- classify_sensitivity ---

def test_work_meeting_sensitivity():
    assert classify_sensitivity("work-meeting", "note") == "work"

def test_diary_sensitivity():
    assert classify_sensitivity("personal-diary", "pin") == "personal"

def test_voice_memo_pin_sensitivity():
    assert classify_sensitivity("voice-memo", "pin") == "personal"

def test_voice_memo_note_sensitivity():
    assert classify_sensitivity("voice-memo", "note") == "unknown"
