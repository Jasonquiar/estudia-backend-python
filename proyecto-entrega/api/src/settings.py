"""Configuración desde el entorno. Nada de esto vive en el código ni en el repositorio:
en tu máquina sale de .env (ignorado por git) y en el servidor, de las variables del panel."""
# 📝 Resumen: lo que cambia entre mi PC y el servidor sale del entorno (.env o panel). Vuelta 4: allowed_origins.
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
    # ✅ V4 resuelta · ANTES: return [] (ningún navegador podía leer la API)
    raw = os.environ.get("ALLOWED_ORIGINS") or DEFAULT_ORIGINS  # sin variable (o vacía) → los 2 orígenes locales
    return [origin.strip() for origin in raw.split(",") if origin.strip()]  # partir por comas, sin espacios ni vacíos


def allowed_origin_regex():
    """Opcional: un patrón para aceptar varios orígenes (p. ej. ^https://cafe-ladera-web-[a-z0-9-]+\\.vercel\\.app$). Vacío = ninguno."""
    return os.environ.get("ALLOWED_ORIGIN_REGEX") or None
