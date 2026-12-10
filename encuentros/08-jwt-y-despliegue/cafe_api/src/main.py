"""Rutas delgadas: reciben el pedido, llaman al servicio y traducen sus excepciones a 404, 409 y 403.
Aquí no hay reglas del café ni consultas a MongoDB. Desde el E8 hay identidad: el token dice quién eres (401 si no se puede saber)
y el servicio decide qué puedes hacer (403 si no)."""
# 📝 Resumen: current_user = ¿quién eres? (401) · el servicio = ¿te toca? (403) · luego 404/409/422 como en el E7.

from functools import lru_cache

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm

import settings
from auth import authenticate_user
from connection import get_db
from errors import BusinessRuleError, ForbiddenError, NotFoundError
from products_repo import ProductsRepo
from reservations_repo import ReservationsRepo
from schemas import ErrorOut, PreparationOut, ReservationIn, ReservationOut, ReservationPatch, TokenOut
from security import TokenAbsent, TokenExpired, TokenInvalid, create_access_token, decode_token
from service import ReservationService
from users_repo import UsersRepo

load_dotenv()  # lee .env si existe; las variables que ya están en el entorno ganan

app = FastAPI(
    title="API del Café La Ladera",
    description="La carta de hoy y las reservas. Máximo 2 tazas por persona, la prensa francesa no se reserva. "
    "Para reservar hay que iniciar sesión (POST /token).",
    version="2.0",
)
# CORS: solo los orígenes de la página del café; el navegador es quien hace cumplir la regla
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins(),  # V4 · se lee 1 vez al arrancar: si cambias el .env, reinicia uvicorn
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)

bearer = OAuth2PasswordBearer(tokenUrl="token", auto_error=False)  # auto_error=False: el mensaje del 401 lo decidimos nosotros
UNAUTHORIZED = {"WWW-Authenticate": "Bearer"}


@lru_cache
def _database():
    return get_db()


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


@app.post("/token", response_model=TokenOut, responses=UNAUTH, summary="Iniciar sesión")
def login(form: OAuth2PasswordRequestForm = Depends(), users: UsersRepo = Depends(get_users)):
    user = authenticate_user(users, form.username, form.password)
    if user is None:
        raise HTTPException(401, "Correo o clave incorrectos", headers=UNAUTHORIZED)
    return {"access_token": create_access_token(user["email"], user["role"]), "token_type": "bearer"}


@app.get("/preparations", response_model=list[PreparationOut], summary="La carta de hoy")
def list_preparations(service: ReservationService = Depends(get_service)):
    return service.list_preparations()


@app.get("/preparations/{sku}", response_model=PreparationOut, responses=NOT_FOUND, summary="Una preparación")
def read_preparation(sku: str, service: ReservationService = Depends(get_service)):
    return service.get_preparation(sku)


@app.post(
    "/reservations", status_code=201, response_model=ReservationOut, responses={**UNAUTH, **NOT_FOUND, **CONFLICT}, summary="Reservar"
)
def create_reservation(data: ReservationIn, user=Depends(current_user), service: ReservationService = Depends(get_service)):
    return service.create_reservation(data, owner=user["email"])


@app.get(
    "/reservations", response_model=list[ReservationOut], responses={**UNAUTH, **FORBIDDEN}, summary="Todas las reservas (solo barista)"
)
def list_reservations(user=Depends(current_user), service: ReservationService = Depends(get_service)):
    return service.list_reservations(user)


@app.get(
    "/reservations/{reservation_id}", response_model=ReservationOut, responses={**UNAUTH, **FORBIDDEN, **NOT_FOUND}, summary="Una reserva"
)
def read_reservation(reservation_id: str, user=Depends(current_user), service: ReservationService = Depends(get_service)):
    return service.read_reservation(reservation_id, user)


@app.patch(
    "/reservations/{reservation_id}",
    response_model=ReservationOut,
    responses={**UNAUTH, **FORBIDDEN, **NOT_FOUND, **CONFLICT},
    summary="Cambiar tazas",
)
def update_reservation(
    reservation_id: str, patch: ReservationPatch, user=Depends(current_user), service: ReservationService = Depends(get_service)
):
    return service.update_cups(reservation_id, patch.cups, user)


@app.delete("/reservations/{reservation_id}", status_code=204, responses={**UNAUTH, **FORBIDDEN, **NOT_FOUND}, summary="Cancelar")
def cancel_reservation(reservation_id: str, user=Depends(current_user), service: ReservationService = Depends(get_service)):
    service.cancel_reservation(reservation_id, user)
    return Response(status_code=204)
