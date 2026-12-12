"""Checks the fixture can run. They do not describe the architecture smell."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("FIXTURE_DB", str(tmp_path / "app.db"))
    from app.main import app

    with TestClient(app) as test_client:
        yield test_client


def test_public_profile_keeps_legacy_name(client):
    response = client.get("/users/u1/profile")
    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "Ada"
    assert body["display_name"] == "Ada"


def test_outbound_client_reads_timeout_from_config():
    from app.http_client import build_client

    http = build_client()
    try:
        assert http.timeout.read == 5.0
    finally:
        http.close()
