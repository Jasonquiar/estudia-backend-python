"""Rutas delgadas: reciben el pedido, llaman al servicio y traducen sus excepciones a 404, 409 y 403.
Aquí no hay reglas del café ni consultas a MongoDB. Desde el E8 hay identidad: el token dice quién eres (401 si no se puede saber)
y el servicio decide qué puedes hacer (403 si no)."""

# 📝 Resumen: current_user = ¿quién eres? (401) · el servicio = ¿te toca? (403) · luego 404/409/422 como en el E7.
# 📝 Entrega (E9): Vercel ejecuta este archivo como función → sys.path, /health, / → /docs, registro, mis reservas y la cata.
import os
import sys

# Vercel importa src/main.py desde la raíz del proyecto: sin esta línea, `import settings` falla (ModuleNotFoundError)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from functools import lru_cache  # noqa: E402

from dotenv import load_dotenv  # noqa: E402
from fastapi import Depends, FastAPI, HTTPException, Response  # noqa: E402
from fastapi.middleware.cors import CORSMiddleware  # noqa: E402
from fastapi.responses import JSONResponse, RedirectResponse  # noqa: E402
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm  # noqa: E402
from pymongo.errors import DuplicateKeyError  # noqa: E402

import settings  # noqa: E402
from auth import authenticate_user, register_user  # noqa: E402
from connection import get_db  # noqa: E402
from errors import BusinessRuleError, ForbiddenError, NotFoundError  # noqa: E402
from products_repo import ProductsRepo  # noqa: E402
from reservations_repo import ReservationsRepo  # noqa: E402
from schemas import (  # noqa: E402
    ErrorOut,
    HealthOut,
    PreparationOut,
    RegisterIn,
    ReservationIn,
    ReservationOut,
    ReservationPatch,
    TastingOut,
    TokenOut,
    UserOut,
)
from security import TokenAbsent, TokenExpired, TokenInvalid, create_access_token, decode_token  # noqa: E402
from service import ReservationService  # noqa: E402
from users_repo import UsersRepo  # noqa: E402

load_dotenv()  # lee .env si existe; las variables que ya están en el entorno ganan

# Los grupos de /docs, en el orden en que se muestran. Cada ruta elige el suyo con tags=[...]
TAGS = [
    {"name": "operación", "description": "¿Está encendida la API? No toca la base de datos."},
    {"name": "cuenta", "description": "Crear cuenta, iniciar sesión y ver quién eres. El token de POST /token se usa con **Authorize**."},
    {"name": "carta", "description": "Las preparaciones de hoy y las tazas que quedan. No necesita sesión."},
    {"name": "reservas", "description": "Reservar, ver, cambiar y cancelar **tus** reservas. Máximo 2 tazas por persona al día."},
    {"name": "cata", "description": 'La cata del sábado: 8 cupos, 1 por persona. Se reserva con POST /reservations y `kind: "tasting"`.'},
    {"name": "barista", "description": "Solo para la barista: todas las reservas del día. Un cliente recibe 403."},
]

app = FastAPI(
    openapi_tags=TAGS,
    title="API del Café La Ladera",
    description="La carta de hoy, las reservas y la cata del sábado. Máximo 2 tazas por persona, la prensa francesa no se reserva; "
    "la cata tiene 8 cupos, 1 por persona. Para reservar hay que iniciar sesión (POST /token) o crear cuenta (POST /register). "
    "Página del café: https://github.com/jasonquiar/estudia-backend-python/tree/proyecto-final/proyecto-entrega",
    version="3.0",
)

# Los schemas de /docs en el mismo orden que los tags (FastAPI los ordena por abecedario).
# Los tres últimos los crea FastAPI solo: el formulario de /token y el error 422.
SCHEMA_ORDER = {
    "HealthOut": None,
    "RegisterIn": None,
    "Body_login_token_post": "El formulario de POST /token (lo arma FastAPI): `username` = tu correo, `password` = tu clave.",
    "TokenOut": None,
    "UserOut": None,
    "PreparationOut": None,
    "ReservationIn": None,
    "ReservationPatch": None,
    "ReservationOut": None,
    "TastingOut": None,
    "ErrorOut": None,
    "HTTPValidationError": "Respuesta 422 (la arma FastAPI): el pedido no cumple el contrato. Trae la lista de campos que fallaron.",
    "ValidationError": "Un campo que falló: `loc` dice dónde, `msg` dice por qué.",
}
_default_openapi = app.openapi


def ordered_openapi():
    """El mismo OpenAPI de FastAPI, con los schemas reordenados y descritos. Se arma 1 vez y queda guardado."""
    if app.openapi_schema:
        return app.openapi_schema
    spec = _default_openapi()
    schemas = spec.get("components", {}).get("schemas", {})
    for name, description in SCHEMA_ORDER.items():
        if description and name in schemas:
            schemas[name]["description"] = description
    known = [n for n in SCHEMA_ORDER if n in schemas]
    others = [n for n in schemas if n not in SCHEMA_ORDER]  # uno nuevo sin lugar asignado: al final, no se pierde
    spec["components"]["schemas"] = {n: schemas[n] for n in known + others}
    return spec


app.openapi = ordered_openapi

# CORS: solo los orígenes de la página del café; el navegador es quien hace cumplir la regla
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins(),  # V4 · se lee 1 vez al arrancar: si cambias el .env, reinicia uvicorn
    allow_origin_regex=settings.allowed_origin_regex(),  # opcional: p. ej. las URL de Preview de Vercel
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)

bearer = OAuth2PasswordBearer(tokenUrl="token", auto_error=False)  # auto_error=False: el mensaje del 401 lo decidimos nosotros
UNAUTHORIZED = {"WWW-Authenticate": "Bearer"}


@lru_cache
def _database():
    try:
        return get_db()
    except SystemExit as exc:  # connection.py corta con sys.exit; en un servidor eso debe ser una respuesta, no un proceso muerto
        raise HTTPException(503, f"Base de datos no disponible: {exc}")


def get_service() -> ReservationService:
    db = _database()
    return ReservationService(ProductsRepo(db["products"]), ReservationsRepo(db["reservations"]))


def get_users() -> UsersRepo:
    return UsersRepo(_database()["users"])


def current_user(token=Depends(bearer), users: UsersRepo = Depends(get_users)):
    """Autenticación: ¿quién eres? Ausente, inválido y vencido terminan aquí en 401; el válido sigue."""
    try:
        payload = decode_token(token)
    except TokenAbsent:
        raise HTTPException(401, "Falta el token", headers=UNAUTHORIZED)
    except TokenExpired:
        raise HTTPException(401, "El token venció: inicia sesión de nuevo", headers=UNAUTHORIZED)
    except TokenInvalid:
        raise HTTPException(401, "Token inválido", headers=UNAUTHORIZED)
    user = users.get_by_email(payload["sub"])
    if user is None:
        raise HTTPException(401, "Token inválido", headers=UNAUTHORIZED)
    return {"email": user["email"], "role": user["role"]}  # el rol sale de la base, no del token


@app.exception_handler(NotFoundError)
def not_found(request, exc):
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(BusinessRuleError)
def rule_broken(request, exc):
    return JSONResponse(status_code=409, content={"detail": str(exc)})


@app.exception_handler(ForbiddenError)
def forbidden(request, exc):
    return JSONResponse(status_code=403, content={"detail": str(exc)})


NOT_FOUND = {404: {"model": ErrorOut, "description": "No existe"}}
CONFLICT = {409: {"model": ErrorOut, "description": "Los datos son válidos pero una regla del café los rechaza"}}
UNAUTH = {401: {"model": ErrorOut, "description": "Sin token, token inválido o token vencido"}}
FORBIDDEN = {403: {"model": ErrorOut, "description": "Token válido, pero la regla no te lo permite"}}


@app.get("/", include_in_schema=False)
def home():
    return RedirectResponse("/docs")


@app.get("/health", response_model=HealthOut, summary="¿Está encendida?", tags=["operación"])
def health():
    """No toca la base: responde 200 si la función arrancó (Vercel la encontró y las importaciones funcionan)."""
    return {"status": "ok"}


@app.post(
    "/register",
    status_code=201,
    response_model=UserOut,
    responses={409: {"model": ErrorOut, "description": "Ese correo ya existe"}},
    summary="Crear cuenta (cliente)",
    tags=["cuenta"],
)
def register(data: RegisterIn, users: UsersRepo = Depends(get_users)):
    try:
        register_user(users, data.email.lower(), data.password, "customer")  # nunca barista desde afuera
    except DuplicateKeyError:
        raise HTTPException(409, "Ese correo ya tiene cuenta: inicia sesión")
    return {"email": data.email.lower(), "role": "customer"}


@app.get("/tasting", response_model=TastingOut, summary="Cupos de la cata del sábado", tags=["cata"])
def tasting(service: ReservationService = Depends(get_service)):
    return service.tasting_status()


@app.post("/token", response_model=TokenOut, responses=UNAUTH, summary="Iniciar sesión", tags=["cuenta"])
def login(form: OAuth2PasswordRequestForm = Depends(), users: UsersRepo = Depends(get_users)):
    user = authenticate_user(users, form.username, form.password)
    if user is None:
        raise HTTPException(401, "Correo o clave incorrectos", headers=UNAUTHORIZED)
    return {"access_token": create_access_token(user["email"], user["role"]), "token_type": "bearer"}


@app.get("/me", response_model=UserOut, responses=UNAUTH, summary="¿Quién soy?", tags=["cuenta"])
def me(user=Depends(current_user)):
    return user


@app.get("/preparations", response_model=list[PreparationOut], summary="La carta de hoy", tags=["carta"])
def list_preparations(service: ReservationService = Depends(get_service)):
    return service.list_preparations()


@app.get("/preparations/{sku}", response_model=PreparationOut, responses=NOT_FOUND, summary="Una preparación", tags=["carta"])
def read_preparation(sku: str, service: ReservationService = Depends(get_service)):
    return service.get_preparation(sku)


@app.post(
    "/reservations",
    status_code=201,
    response_model=ReservationOut,
    responses={**UNAUTH, **NOT_FOUND, **CONFLICT},
    summary="Reservar",
    tags=["reservas"],
)
def create_reservation(data: ReservationIn, user=Depends(current_user), service: ReservationService = Depends(get_service)):
    return service.create_reservation(data, owner=user["email"])


@app.get(
    "/reservations",
    response_model=list[ReservationOut],
    responses={**UNAUTH, **FORBIDDEN},
    summary="Todas las reservas (solo barista)",
    tags=["barista"],
)
def list_reservations(user=Depends(current_user), service: ReservationService = Depends(get_service)):
    return service.list_reservations(user)


@app.get("/reservations/mine", response_model=list[ReservationOut], responses=UNAUTH, summary="Mis reservas", tags=["reservas"])
def my_reservations(user=Depends(current_user), service: ReservationService = Depends(get_service)):
    return service.list_mine(user)


@app.get(
    "/reservations/{reservation_id}",
    response_model=ReservationOut,
    responses={**UNAUTH, **FORBIDDEN, **NOT_FOUND},
    summary="Una reserva",
    tags=["reservas"],
)
def read_reservation(reservation_id: str, user=Depends(current_user), service: ReservationService = Depends(get_service)):
    return service.read_reservation(reservation_id, user)


@app.patch(
    "/reservations/{reservation_id}",
    response_model=ReservationOut,
    responses={**UNAUTH, **FORBIDDEN, **NOT_FOUND, **CONFLICT},
    summary="Cambiar tazas",
    tags=["reservas"],
)
def update_reservation(
    reservation_id: str, patch: ReservationPatch, user=Depends(current_user), service: ReservationService = Depends(get_service)
):
    return service.update_cups(reservation_id, patch.cups, user)


@app.delete(
    "/reservations/{reservation_id}", status_code=204, responses={**UNAUTH, **FORBIDDEN, **NOT_FOUND}, summary="Cancelar", tags=["reservas"]
)
def cancel_reservation(reservation_id: str, user=Depends(current_user), service: ReservationService = Depends(get_service)):
    service.cancel_reservation(reservation_id, user)
    return Response(status_code=204)
