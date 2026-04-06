"""Shared test fixtures."""

import os
import pytest
from pathlib import Path


@pytest.fixture
def tmp_data_dir(tmp_path):
    """Create a temporary data directory with sample recordings."""
    return tmp_path


@pytest.fixture
def sample_config_yaml(tmp_path):
    """Create a sample plaud.yaml."""
    config = tmp_path / "plaud.yaml"
    config.write_text(
        "devices:\n"
        '  "SERIAL1": pin\n'
        '  "SERIAL2": note\n'
        "classification:\n"
        "  work_keywords: [meeting, standup]\n"
        "  personal_keywords: [diary, reflection]\n"
        "  default_category_by_device:\n"
        "    pin: personal-diary\n"
        "    note: work-meeting\n"
        "    zoom: work-meeting\n"
    )
    return config
