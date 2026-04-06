"""Tests for config loading."""

import os
from plaud_pipeline.config import load_config


def test_load_from_yaml(sample_config_yaml, tmp_data_dir):
    cfg = load_config(config_path=sample_config_yaml)
    assert cfg.devices["SERIAL1"] == "pin"
    assert cfg.devices["SERIAL2"] == "note"
    assert "meeting" in cfg.work_keywords
    assert cfg.default_category("pin") == "personal-diary"


def test_load_defaults_when_no_file(tmp_data_dir):
    cfg = load_config(config_path=None)
    assert cfg.devices == {}
    assert cfg.default_category("pin") == "personal-diary"
    assert cfg.default_category("note") == "work-meeting"


def test_env_overrides(tmp_data_dir, monkeypatch):
    monkeypatch.setenv("PLAUD_TOKEN", "test-token-123")
    monkeypatch.setenv("PLAUD_DATA_DIR", str(tmp_data_dir))
    cfg = load_config(config_path=None)
    assert cfg.token == "test-token-123"
    assert cfg.data_dir == tmp_data_dir


def test_missing_token_raises(monkeypatch):
    monkeypatch.delenv("PLAUD_TOKEN", raising=False)
    try:
        load_config(config_path=None, require_token=True)
        assert False, "Should have raised"
    except ValueError as e:
        assert "PLAUD_TOKEN" in str(e)
