"""Config loader — plaud.yaml + env var overrides."""

import os
from dataclasses import dataclass, field
from pathlib import Path

import yaml


_BUILTIN_DEFAULTS = {
    "pin": "personal-diary",
    "note": "work-meeting",
    "zoom": "work-meeting",
}


@dataclass
class PlaudConfig:
    """Resolved configuration."""

    token: str = ""
    data_dir: Path | None = None
    api_domain: str = "https://api-euc1.plaud.ai"
    devices: dict[str, str] = field(default_factory=dict)
    work_keywords: list[str] = field(default_factory=list)
    personal_keywords: list[str] = field(default_factory=list)
    _default_categories: dict[str, str] = field(default_factory=dict)

    def default_category(self, device: str) -> str:
        return self._default_categories.get(device, _BUILTIN_DEFAULTS.get(device, "voice-memo"))


def load_config(
    config_path: Path | None = None,
    require_token: bool = False,
) -> PlaudConfig:
    """Load config from plaud.yaml (if exists) + env var overrides."""
    cfg = PlaudConfig()

    # Env vars (always override)
    cfg.token = os.environ.get("PLAUD_TOKEN", "")
    data_dir_str = os.environ.get("PLAUD_DATA_DIR", "")
    if data_dir_str:
        cfg.data_dir = Path(data_dir_str)
    cfg.api_domain = os.environ.get("PLAUD_API_DOMAIN", cfg.api_domain)

    # YAML config
    if config_path is None and cfg.data_dir:
        candidate = cfg.data_dir / "plaud.yaml"
        if candidate.exists():
            config_path = candidate

    if config_path is None:
        candidate = Path.home() / ".config" / "plaud" / "plaud.yaml"
        if candidate.exists():
            config_path = candidate

    if config_path and config_path.exists():
        raw = yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}
        cfg.devices = raw.get("devices", {})
        classification = raw.get("classification", {})
        cfg.work_keywords = classification.get("work_keywords", [])
        cfg.personal_keywords = classification.get("personal_keywords", [])
        cfg._default_categories = classification.get("default_category_by_device", {})

    # Defaults for categories if not in yaml
    if not cfg._default_categories:
        cfg._default_categories = dict(_BUILTIN_DEFAULTS)

    if require_token and not cfg.token:
        raise ValueError(
            "PLAUD_TOKEN environment variable is required. "
            "Get it from web.plaud.ai (localStorage → 'token')."
        )

    return cfg
