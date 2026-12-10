"""Vuelta 2 · completa decode_token en src/security.py. Los cuatro estados, vistos desde HTTP."""
# 📝 python -m pytest ejercicios/test_v2_estados.py -v → 6 passed (antes: 4 failed, 2 passed)
from datetime import timedelta

import jwt
import pytest
import settings
from security import ALGORITHM, TokenAbsent, TokenExpired, TokenInvalid, create_access_token, decode_token

BARISTA = "juandavid.garcia@cafeladera.co"


def bearer(token):
    return {"Authorization": f"Bearer {token}"}


def test_absent_token_is_401(client):
    r = client.get("/reservations")
    assert r.status_code == 401 and r.json() == {"detail": "Falta el token"}


def test_invalid_tokens_are_401(client):
    good = create_access_token(BARISTA, "barista")
    other_key = jwt.encode({"sub": BARISTA, "exp": 9999999999}, "x" * 40, algorithm=ALGORITHM)
    for bad in ("esto-no-es-un-token", good[:-3] + "xyz", other_key):
        r = client.get("/reservations", headers=bearer(bad))
        assert r.status_code == 401 and r.json() == {"detail": "Token inválido"}


def test_only_the_explicit_algorithm_and_an_exp_are_accepted(client):
    payload = {"sub": BARISTA, "exp": 9999999999}
    for bad in (jwt.encode(payload, settings.jwt_secret(), algorithm="HS512"), jwt.encode(payload, None, algorithm="none"),
                jwt.encode({"sub": BARISTA}, settings.jwt_secret(), algorithm=ALGORITHM)):
        assert client.get("/reservations", headers=bearer(bad)).status_code == 401


def test_expired_token_is_401_not_403(client):
    old = create_access_token(BARISTA, "barista", expires_delta=timedelta(minutes=-5))
    r = client.get("/reservations", headers=bearer(old))
    assert r.status_code == 401 and "venció" in r.json()["detail"]


def test_valid_token_passes(client):
    assert client.get("/reservations", headers=bearer(create_access_token(BARISTA, "barista"))).status_code == 200


def test_decode_token_raises_one_exception_per_state():
    with pytest.raises(TokenAbsent):
        decode_token(None)
    with pytest.raises(TokenInvalid):
        decode_token("esto-no-es-un-token")
    with pytest.raises(TokenExpired):
        decode_token(create_access_token(BARISTA, "barista", expires_delta=timedelta(minutes=-1)))
    assert decode_token(create_access_token(BARISTA, "barista"))["sub"] == BARISTA
