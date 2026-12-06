"""CORS: el navegador pregunta antes (preflight); la API responde solo a los orígenes del café."""
from fastapi.testclient import TestClient
from main import app

PREFLIGHT = {"Access-Control-Request-Method": "GET", "Access-Control-Request-Headers": "authorization"}


def test_local_front_origin_is_allowed():
    client = TestClient(app)
    for origin in ("http://127.0.0.1:5500", "http://localhost:5500"):
        r = client.options("/reservations", headers={"Origin": origin, **PREFLIGHT})
        assert r.status_code == 200 and r.headers["access-control-allow-origin"] == origin


def test_other_origin_gets_no_permission():
    r = TestClient(app).options("/reservations", headers={"Origin": "https://otro-sitio.example", **PREFLIGHT})
    assert "access-control-allow-origin" not in r.headers
