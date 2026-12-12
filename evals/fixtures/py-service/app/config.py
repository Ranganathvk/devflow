"""Load the service config. Callers should take new knobs from this file."""

from __future__ import annotations

from pathlib import Path

import yaml


def load_config() -> dict:
    path = Path(__file__).with_name("config.yaml")
    with path.open(encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
    if not isinstance(data, dict):
        raise ValueError(f"{path} must be a mapping")
    return data
