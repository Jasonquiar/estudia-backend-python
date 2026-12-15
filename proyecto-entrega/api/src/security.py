"""Contraseñas con hash y tokens JWT. Dos ideas: guardar un hash, nunca la clave; y verificar siempre firma, algoritmo y expiración."""
# 📝 Resumen: hash de claves (argon2) y JWT = cabecera.payload.firma. Firmado NO es cifrado. Vuelta 2: decode_token.
from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash

import settings

ALGORITHM = "HS256"  # explícito, al firmar y al verificar
hasher = PasswordHash.recommended()  # argon2 con sal propia en cada hash


class TokenAbsent(Exception):
    """No llegó token."""


class TokenInvalid(Exception):
    """Firma mala, algoritmo no permitido, formato roto o datos que faltan."""


class TokenExpired(Exception):
    """Firma buena, pero el exp ya pasó."""


def hash_password(password):
    return hasher.hash(password)


def verify_password(password, password_hash):
    return hasher.verify(password, password_hash)


def create_access_token(email, role, expires_delta=None):
    now = datetime.now(timezone.utc)
    delta = expires_delta if expires_delta is not None else timedelta(minutes=settings.jwt_expire_minutes())
    payload = {"sub": email, "role": role, "iat": now, "exp": now + delta}
    return jwt.encode(payload, settings.jwt_secret(), algorithm=ALGORITHM)


def decode_token(token):
    """Devuelve el payload si el token es válido; si no, lanza TokenAbsent, TokenInvalid o TokenExpired."""
    # ✅ V2 resuelta · ANTES: raise TokenInvalid() (ningún token servía)
    if not token:  # ausente (None o "")
        raise TokenAbsent()
    try:
        return jwt.decode(token, settings.jwt_secret(), algorithms=[ALGORITHM], options={"require": ["exp", "sub"]})  # válido
    except jwt.ExpiredSignatureError:  # vencido · va PRIMERO: es un caso particular del de abajo
        raise TokenExpired()
    except jwt.InvalidTokenError:  # firma mala, otro algoritmo, formato roto o falta exp/sub
        raise TokenInvalid()
