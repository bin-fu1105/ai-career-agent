import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from fastapi.testclient import TestClient

from main import REQUIRED_ENV_VARS, app, config_status, missing_config

client = TestClient(app)

HEALTH_KEYS = {"status", "missing"}


def _set_required_env(monkeypatch, **overrides):
    values = {
        "DEEPSEEK_API_KEY": "test-deepseek-key",
        "ADZUNA_APP_ID": "test-adzuna-id",
        "ADZUNA_APP_KEY": "test-adzuna-key",
    }
    values.update(overrides)
    for name, value in values.items():
        if value is None:
            monkeypatch.delenv(name, raising=False)
        else:
            monkeypatch.setenv(name, value)


def test_config_status_ok_when_all_keys_present(monkeypatch):
    _set_required_env(monkeypatch)

    status = config_status()

    assert status["status"] == "ok"
    assert status["missing"] == []
    assert missing_config() == []


def test_config_status_lists_each_missing_key(monkeypatch):
    _set_required_env(
        monkeypatch,
        DEEPSEEK_API_KEY=None,
        ADZUNA_APP_ID=" ",
        ADZUNA_APP_KEY="test-adzuna-key",
    )

    status = config_status()

    assert status["status"] == "unhealthy"
    assert status["missing"] == ["DEEPSEEK_API_KEY", "ADZUNA_APP_ID"]


def test_health_ok_when_all_keys_present(monkeypatch):
    _set_required_env(monkeypatch)

    response = client.get("/health")

    assert response.status_code == 200
    body = response.json()
    assert set(body.keys()) == HEALTH_KEYS
    assert body["status"] == "ok"
    assert body["missing"] == []


def test_health_unhealthy_when_deepseek_key_missing(monkeypatch):
    _set_required_env(monkeypatch, DEEPSEEK_API_KEY=None)

    response = client.get("/health")

    assert response.status_code == 503
    body = response.json()
    assert body["status"] == "unhealthy"
    assert body["missing"] == ["DEEPSEEK_API_KEY"]


def test_health_unhealthy_when_adzuna_keys_missing(monkeypatch):
    _set_required_env(
        monkeypatch,
        ADZUNA_APP_ID=None,
        ADZUNA_APP_KEY=None,
    )

    response = client.get("/health")

    assert response.status_code == 503
    body = response.json()
    assert body["status"] == "unhealthy"
    assert set(body["missing"]) == {"ADZUNA_APP_ID", "ADZUNA_APP_KEY"}
    assert set(body["missing"]).issubset(REQUIRED_ENV_VARS)
