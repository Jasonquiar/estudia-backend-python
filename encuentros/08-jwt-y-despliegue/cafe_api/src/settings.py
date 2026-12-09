"""Configuración desde el entorno. Nada de esto vive en el código ni en el repositorio:
en tu máquina sale de .env (ignorado por git) y en el servidor, de las variables del panel."""
import os

DEFAULT_ORIGINS = "http://127.0.0.1:5500,http://localhost:5500"


def jwt_secret():
    secret = os.environ.get("JWT_SECRET")
    if not secret:
        raise RuntimeError("Falta JWT_SECRET: defínela en tu .env o en las variables del servidor")
    return secret


def jwt_expire_minutes():
    return int(os.environ.get("JWT_EXPIRE_MINUTES") or 30)


def allowed_origins():
    # TODO (vuelta 4): lee ALLOWED_ORIGINS del entorno (separados por coma); si no existe o está vacía, usa DEFAULT_ORIGINS.
    #   Devuelve la lista sin espacios ni elementos vacíos.
    return []
