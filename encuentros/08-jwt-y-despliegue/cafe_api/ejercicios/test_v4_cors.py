"""Vuelta 4 · completa allowed_origins en src/settings.py. CORS desde HTTP y desde el entorno."""
# 📝 python -m pytest ejercicios/test_v4_cors.py -v → 4 passed (antes: 3 failed, 1 passed)
import settings
from fastapi.testclient import TestClient
from main import app

PREFLIGHT = {"Access-Control-Request-Method": "GET", "Access-Control-Request-Headers": "authorization"}


def test_default_origins_are_the_local_front(monkeypatch):
    monkeypatch.delenv("ALLOWED_ORIGINS", raising=False)
    assert settings.allowed_origins() == ["http://127.0.0.1:5500", "http://localhost:5500"]


def test_origins_come_from_the_environment_without_spaces_or_blanks(monkeypatch):
    monkeypatch.setenv("ALLOWED_ORIGINS", " https://cafe-ladera.example , ,http://localhost:5500")
    assert settings.allowed_origins() == ["https://cafe-ladera.example", "http://localhost:5500"]


def test_the_page_origin_can_read_the_api():
    for origin in ("http://127.0.0.1:5500", "http://localhost:5500"):
        r = TestClient(app).options("/reservations", headers={"Origin": origin, **PREFLIGHT})
        assert r.status_code == 200 and r.headers["access-control-allow-origin"] == origin


def test_another_origin_gets_no_permission():
    r = TestClient(app).options("/reservations", headers={"Origin": "https://otro-sitio.example", **PREFLIGHT})
    assert "access-control-allow-origin" not in r.headers
