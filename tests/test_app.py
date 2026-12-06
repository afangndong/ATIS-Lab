import io
import json
from wsgiref.util import setup_testing_defaults

from atis_demo.app import app


def get(path):
    environ = {"PATH_INFO": path, "REQUEST_METHOD": "GET", "wsgi.input": io.BytesIO()}
    setup_testing_defaults(environ)
    result = {}

    def start_response(status, headers, exc_info=None):
        result["status"] = int(status.split()[0])

    result["body"] = b"".join(app(environ, start_response)).decode()
    return result


def test_health_ok(monkeypatch):
    monkeypatch.delenv("APP_FORCE_UNHEALTHY", raising=False)
    res = get("/health")
    assert res["status"] == 200
    assert json.loads(res["body"])["status"] == "ok"


def test_health_broken(monkeypatch): 
    monkeypatch.setenv("APP_FORCE_UNHEALTHY", "1")
    assert get("/health")["status"] == 503


def test_index_shows_environment(monkeypatch):
    monkeypatch.setenv("APP_ENVIRONMENT", "test")
    assert json.loads(get("/")["body"])["environment"] == "test"


def test_metrics():
    assert "atis_demo_requests_total" in get("/metrics")["body"]


def test_ping():
    assert json.loads(get("/api/ping")["body"]) == {"pong": True}
