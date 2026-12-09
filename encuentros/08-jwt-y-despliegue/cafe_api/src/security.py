"""Contraseñas con hash y tokens JWT. Dos ideas: guardar un hash, nunca la clave; y verificar siempre firma, algoritmo y expiración."""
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
    # TODO (vuelta 2): sin token -> TokenAbsent. Con token, verifica con jwt.decode: la clave de settings.jwt_secret(),
    #   el algoritmo explícito (ALGORITHM) y exp y sub obligatorios (options).
    #   Un token vencido -> TokenExpired; cualquier otro fallo -> TokenInvalid.
    #   Ojo con el orden de los except: ExpiredSignatureError es un caso particular de InvalidTokenError.
    raise TokenInvalid()
