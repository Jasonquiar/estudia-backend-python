"""Los cuatro estados del token, vistos desde HTTP: ausente, inválido y vencido son 401; válido pasa."""
from datetime import timedelta

import jwt
import settings
from conftest import TEST_PASSWORD
from security import ALGORITHM, create_access_token

BODY = {"name": "Laura Builes", "phone": "3112458790", "sku": "V60", "cups": 1}


def test_token_returns_bearer_and_no_password(client):
    r = client.post("/token", data={"username": "andres.restrepo@hotmail.com", "password": TEST_PASSWORD})
    assert r.status_code == 200
    assert r.json()["token_type"] == "bearer" and TEST_PASSWORD not in r.text and "password_hash" not in r.text


def test_wrong_password_and_unknown_email_look_the_same(client):
    wrong = client.post("/token", data={"username": "andres.restrepo@hotmail.com", "password": "mala"})
    unknown = client.post("/token", data={"username": "nadie@gmail.com", "password": "mala"})
    assert wrong.status_code == unknown.status_code == 401
    assert wrong.json() == unknown.json()


def test_users_store_a_hash_not_the_password(db):
    for user in db["users"].find({}):
        assert user["password_hash"] != TEST_PASSWORD and TEST_PASSWORD not in user["password_hash"]


def test_absent_token_is_401(client, stock):
    before = stock("V60")
    r = client.post("/reservations", json=BODY)
    assert r.status_code == 401 and r.json() == {"detail": "Falta el token"}
    assert stock("V60") == before


def test_invalid_token_is_401(client):
    for bad in ("esto-no-es-un-token", create_access_token("andres.restrepo@hotmail.com", "customer")[:-4] + "abcd"):
        r = client.post("/reservations", json=BODY, headers={"Authorization": f"Bearer {bad}"})
        assert r.status_code == 401 and r.json() == {"detail": "Token inválido"}


def test_token_signed_with_another_key_is_401(client):
    forged = jwt.encode({"sub": "juandavid.garcia@cafeladera.co", "role": "barista", "exp": 9999999999}, "x" * 40, algorithm=ALGORITHM)
    r = client.get("/reservations", headers={"Authorization": f"Bearer {forged}"})
    assert r.status_code == 401


def test_expired_token_is_401_not_403(client):
    old = create_access_token("juandavid.garcia@cafeladera.co", "barista", expires_delta=timedelta(minutes=-5))
    r = client.get("/reservations", headers={"Authorization": f"Bearer {old}"})
    assert r.status_code == 401 and "venció" in r.json()["detail"]


def test_valid_token_creates_reservation_with_owner(client, andres):
    r = client.post("/reservations", json=BODY, headers=andres)
    assert r.status_code == 201 and r.json()["owner"] == "andres.restrepo@hotmail.com"


def test_token_of_a_deleted_user_is_401(client, db):
    token = create_access_token("fantasma@gmail.com", "barista")
    r = client.get("/reservations", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 401


def test_secret_comes_from_the_environment(monkeypatch):
    monkeypatch.delenv("JWT_SECRET")
    try:
        settings.jwt_secret()
    except RuntimeError as exc:
        assert "JWT_SECRET" in str(exc)
    else:
        raise AssertionError("debió fallar sin JWT_SECRET")
