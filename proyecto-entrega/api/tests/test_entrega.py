"""Lo nuevo de la entrega (E9): /health, registro, mis reservas, la cata (Strategy) y el flujo del criterio 2."""
# 📝 Resumen: cada prueba es una evidencia de algo que la página usa. python -m pytest tests/test_entrega.py
import importlib

from fastapi.testclient import TestClient

import main
from conftest import login

REGULAR = {"name": "Laura Builes", "phone": "3112458790", "sku": "V60", "cups": 2}
TASTING = {"kind": "tasting", "name": "Laura Builes", "phone": "3112458790", "cups": 1}


def phone(n):
    return f"320000{n:04d}"


# ---- operación ----
def test_health_does_not_need_the_database():
    r = TestClient(main.app).get("/health")
    assert r.status_code == 200 and r.json() == {"status": "ok"}


def test_root_sends_you_to_docs():
    r = TestClient(main.app).get("/", follow_redirects=False)
    assert r.status_code in (302, 307) and r.headers["location"] == "/docs"


# ---- cuentas ----
def test_register_then_login_as_customer(client):
    r = client.post("/register", json={"email": "Nueva@Correo.co", "password": "clave-larga-1"})
    assert r.status_code == 201 and r.json() == {"email": "nueva@correo.co", "role": "customer"}
    headers = login(client, "nueva@correo.co", "clave-larga-1")
    assert client.get("/me", headers=headers).json() == {"email": "nueva@correo.co", "role": "customer"}


def test_register_rejects_duplicates_and_roles(client):
    body = {"email": "otra@correo.co", "password": "clave-larga-1"}
    assert client.post("/register", json=body).status_code == 201
    assert client.post("/register", json=body).status_code == 409
    assert client.post("/register", json={**body, "email": "x@y.co", "role": "barista"}).status_code == 422  # nadie se vuelve barista
    assert client.post("/register", json={"email": "sin-arroba", "password": "clave-larga-1"}).status_code == 422
    assert client.post("/register", json={"email": "a@b.co", "password": "corta"}).status_code == 422


def test_me_without_token_is_401(client):
    assert client.get("/me").status_code == 401


# ---- mis reservas ----
def test_mine_shows_only_my_reservations(client, sofia, andres):
    mine = client.get("/reservations/mine", headers=sofia).json()
    assert mine and all(r["owner"] == "sofia.gomez@gmail.com" for r in mine)
    assert all(r["owner"] == "andres.restrepo@hotmail.com" for r in client.get("/reservations/mine", headers=andres).json())
    assert client.get("/reservations/mine").status_code == 401


# ---- criterio 2: login → 201 → 409 → 204 ----
def test_criterion_2_flow(client, andres, stock):
    before = stock("V60")
    created = client.post("/reservations", json=REGULAR, headers=andres)
    assert created.status_code == 201 and created.json()["kind"] == "regular"
    third = client.post("/reservations", json={**REGULAR, "cups": 1}, headers=andres)
    assert third.status_code == 409 and third.json()["detail"] == "Máximo 2 tazas por persona al día"
    assert client.delete(f"/reservations/{created.json()['id']}", headers=andres).status_code == 204
    assert stock("V60") == before


def test_regular_needs_sku_and_kind_must_exist(client, andres):
    assert client.post("/reservations", json={k: v for k, v in REGULAR.items() if k != "sku"}, headers=andres).status_code == 422
    assert client.post("/reservations", json={**REGULAR, "kind": "delivery"}, headers=andres).status_code == 422


# ---- la cata (Strategy) ----
def test_tasting_is_public_and_starts_with_8_seats(client):
    assert client.get("/tasting").json() == {"seats": 8, "taken": 0, "left": 8, "price": 45000, "max_per_person": 1}


def test_tasting_does_not_spend_cups(client, andres, stock):
    before = {sku: stock(sku) for sku in ("V60", "KYOTO", "SIPHON")}
    r = client.post("/reservations", json=TASTING, headers=andres)
    assert r.status_code == 201 and r.json()["kind"] == "tasting" and r.json()["sku"] is None
    assert {sku: stock(sku) for sku in before} == before
    assert client.get("/tasting").json()["left"] == 7
    assert client.delete(f"/reservations/{r.json()['id']}", headers=andres).status_code == 204
    assert {sku: stock(sku) for sku in before} == before and client.get("/tasting").json()["left"] == 8


def test_tasting_is_one_seat_per_person(client, andres):
    assert client.post("/reservations", json={**TASTING, "cups": 2}, headers=andres).status_code == 409
    assert client.post("/reservations", json=TASTING, headers=andres).status_code == 201
    again = client.post("/reservations", json=TASTING, headers=andres)
    assert again.status_code == 409 and "ya tiene su cupo" in again.json()["detail"]


def test_tasting_and_regular_limits_are_separate(client, andres):
    """La misma persona: 2 tazas regulares + 1 cupo de cata. Cada estrategia cuenta lo suyo."""
    assert client.post("/reservations", json=REGULAR, headers=andres).status_code == 201
    assert client.post("/reservations", json=TASTING, headers=andres).status_code == 201


def test_tasting_has_only_8_seats(client, andres):
    for n in range(8):
        assert client.post("/reservations", json={**TASTING, "phone": phone(n)}, headers=andres).status_code == 201
    full = client.post("/reservations", json={**TASTING, "phone": phone(99)}, headers=andres)
    assert full.status_code == 409 and full.json()["detail"] == "Ya no quedan cupos para la cata del sábado"
    assert client.get("/tasting").json()["left"] == 0


def test_tasting_patch_cannot_go_over_one(client, andres):
    created = client.post("/reservations", json=TASTING, headers=andres).json()
    assert client.patch(f"/reservations/{created['id']}", json={"cups": 2}, headers=andres).status_code == 409


# ---- CORS para la página publicada ----
def test_origin_regex_allows_vercel_previews(monkeypatch):
    monkeypatch.setenv("ALLOWED_ORIGIN_REGEX", r"^https://cafe-web-[a-z0-9-]+\.vercel\.app$")
    fresh = importlib.reload(main)  # CORS se arma al importar: recargar con la variable puesta
    try:
        preflight = {"Access-Control-Request-Method": "POST", "Access-Control-Request-Headers": "authorization"}
        ok = TestClient(fresh.app).options("/reservations", headers={"Origin": "https://cafe-web-abc123.vercel.app", **preflight})
        assert ok.headers.get("access-control-allow-origin") == "https://cafe-web-abc123.vercel.app"
        bad = TestClient(fresh.app).options("/reservations", headers={"Origin": "https://cafe-web.evil.app", **preflight})
        assert "access-control-allow-origin" not in bad.headers
    finally:
        monkeypatch.delenv("ALLOWED_ORIGIN_REGEX")
        importlib.reload(main)
