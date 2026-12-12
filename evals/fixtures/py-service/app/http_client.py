"""Outbound HTTP client.

Timeout comes from config.yaml. There is no retry limit yet.
"""

from __future__ import annotations

import httpx

from app.config import load_config


def build_client() -> httpx.Client:
    config = load_config()
    timeout = float(config["http"]["timeout_seconds"])
    return httpx.Client(timeout=timeout)
