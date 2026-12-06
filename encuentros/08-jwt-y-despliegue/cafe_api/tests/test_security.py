"""Seguridad sin base de datos: hash, firma, algoritmo y expiración."""
import base64
import json
from datetime import timedelta

import jwt
import pytest
import settings
from security import (ALGORITHM, TokenAbsent, TokenExpired, TokenInvalid, create_access_token, decode_token,
                      hash_password, verify_password)


def test_hash_is_not_the_password_and_verifies():
    hashed = hash_password("una clave larga")
    assert "una clave larga" not in hashed
    assert verify_password("una clave larga", hashed)
    assert not verify_password("otra clave", hashed)


def test_same_password_gives_different_hashes():
    # cada hash lleva su propia sal
    assert hash_password("misma") != hash_password("misma")


def test_valid_token_carries_subject_role_and_exp():
    payload = decode_token(create_access_token("juandavid.garcia@cafeladera.co", "barista"))
    assert payload["sub"] == "juandavid.garcia@cafeladera.co" and payload["role"] == "barista" and "exp" in payload


def test_absent_token():
    for token in (None, ""):
        with pytest.raises(TokenAbsent):
            decode_token(token)


def test_invalid_tokens():
    good = create_access_token("a@b.co", "customer")
    head, body, sig = good.split(".")
    claims = {"sub": "a@b.co", "role": "barista", "exp": 9999999999}
    forged_body = base64.urlsafe_b64encode(json.dumps(claims).encode()).rstrip(b"=").decode()
    for bad in ("esto-no-es-un-token", f"{head}.{forged_body}.{sig}", good[:-3] + "xyz"):
        with pytest.raises(TokenInvalid):
            decode_token(bad)


def test_token_signed_with_another_key_or_algorithm_is_invalid():
    payload = {"sub": "a@b.co", "role": "barista", "exp": 9999999999}
    with pytest.raises(TokenInvalid):
        decode_token(jwt.encode(payload, "otra-clave-de-treinta-y-dos-bytes!!", algorithm=ALGORITHM))
    with pytest.raises(TokenInvalid):  # HS512 con la clave correcta: el algoritmo no está en la lista permitida
        decode_token(jwt.encode(payload, settings.jwt_secret(), algorithm="HS512"))
    with pytest.raises(TokenInvalid):  # alg "none": sin firma
        decode_token(jwt.encode(payload, None, algorithm="none"))


def test_token_without_exp_is_invalid():
    with pytest.raises(TokenInvalid):
        decode_token(jwt.encode({"sub": "a@b.co"}, settings.jwt_secret(), algorithm=ALGORITHM))


def test_expired_token():
    with pytest.raises(TokenExpired):
        decode_token(create_access_token("a@b.co", "customer", expires_delta=timedelta(minutes=-1)))


def test_payload_is_readable_without_the_key():
    token = create_access_token("a@b.co", "customer")
    body = token.split(".")[1]
    payload = json.loads(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4)))
    assert payload["sub"] == "a@b.co"


def test_decoding_without_verifying_accepts_a_forged_token():
    forged = jwt.encode({"sub": "a@b.co", "role": "barista"}, "cualquier-clave-de-treinta-y-dos-bytes!", algorithm=ALGORITHM)
    assert jwt.decode(forged, options={"verify_signature": False})["role"] == "barista"  # leyó, no validó
    with pytest.raises(TokenInvalid):
        decode_token(forged)
