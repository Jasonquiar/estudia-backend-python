"""Rutas delgadas: reciben el pedido, llaman al servicio y traducen sus excepciones a 404 y 409.
Aquí no hay reglas del café ni consultas a MongoDB."""

# 📝 MIS NOTAS (Encuentro 7 · 7 dic 2026)
#
# 🎯 Idea central:
#    🪶 La "ventanilla" del café: cada función decorada con @app.get/post/patch/delete es una RUTA.
#    Las rutas son DELGADAS: reciben el pedido, llaman al servicio y devuelven. No deciden nada.
#
# 🔄 Lo que hace FastAPI por ti en cada pedido:
#    1. Busca la ruta por método + camino. Si no existe → 404 {"detail":"Not Found"} (en inglés, genérico).
#    2. Valida el cuerpo con el esquema (ReservationIn, ReservationPatch). Si no encaja → 422.
#    3. Llama a la función. Si el servicio lanza NotFoundError o BusinessRuleError → los handlers de abajo → 404 / 409.
#    4. Filtra la respuesta con response_model y la envía con status_code (201, 200, 204).
#
# ⚠️ OJO: ejercicios/test_v3 lee el TEXTO de este archivo y falla si encuentra palabras de reglas o de
#    MongoDB aquí. Por eso mis notas de este archivo tampoco las escriben.
#
# ▶️ uvicorn main:app --app-dir src --reload   →  http://127.0.0.1:8000/docs
#    "main:app" = en el archivo main.py, la variable app. --app-dir src = busca main.py en src/.
from functools import lru_cache

from fastapi import Depends, FastAPI, Response
from fastapi.responses import JSONResponse

from connection import get_db
from errors import BusinessRuleError, NotFoundError
from products_repo import ProductsRepo
from reservations_repo import ReservationsRepo
from schemas import (
    ErrorOut,
    PreparationOut,
    ReservationIn,
    ReservationOut,
    ReservationPatch,
    ReservationPut,
    TastingOut,
    TastingRegistrationIn,
    TastingRegistrationOut,
)
from service import ReservationService
from tasting_service import TastingService
from tastings_repo import RegistrationsRepo, TastingsRepo

app = FastAPI(
    title="API del Café La Ladera",
    description="La carta de hoy y las reservas. Máximo 2 tazas por persona, la prensa francesa no se reserva.",
    version="1.0",
)


@lru_cache
def _database():
    return get_db()


# 📝 lru_cache guarda el resultado: la conexión a la base se crea UNA vez y se reutiliza en cada pedido.


def get_service() -> ReservationService:
    db = _database()
    return ReservationService(ProductsRepo(db["products"]), ReservationsRepo(db["reservations"]))
    # 📝 Arma el servicio con sus dos repositorios. Las rutas lo piden con Depends(get_service).
    #    En las pruebas, tests/support.py lo REEMPLAZA (dependency_overrides) por uno que usa la base test_<uuid>.


def get_tasting_service() -> TastingService:
    """🚀 RETO cata del sábado: el mismo patrón que get_service, con sus propios repositorios."""
    db = _database()
    return TastingService(TastingsRepo(db["tastings"]), RegistrationsRepo(db["tasting_registrations"]))


@app.exception_handler(NotFoundError)
def not_found(request, exc):
    return JSONResponse(status_code=404, content={"detail": str(exc)})
    # 📝 ⭐ La TRADUCCIÓN: cualquier NotFoundError, venga de donde venga, se vuelve 404 con su mensaje en español.
    #    Por eso las rutas no necesitan try/except.


@app.exception_handler(BusinessRuleError)
def rule_broken(request, exc):
    return JSONResponse(status_code=409, content={"detail": str(exc)})


NOT_FOUND = {404: {"model": ErrorOut, "description": "No existe"}}
# 📝 NOT_FOUND y CONFLICT no cambian lo que hace la ruta: solo DOCUMENTAN en /docs que puede responder 404 o 409.
CONFLICT = {409: {"model": ErrorOut, "description": "Los datos son válidos pero una regla del café los rechaza"}}


@app.get("/preparations", response_model=list[PreparationOut], summary="La carta de hoy")
def list_preparations(service: ReservationService = Depends(get_service)):
    return service.list_preparations()


# TODO (V1): GET /preparations/{sku} con response_model=PreparationOut y responses=NOT_FOUND;
@app.get("/preparations/{sku}", response_model=PreparationOut, responses=NOT_FOUND, summary="Una preparación")
def read_preparation(sku: str, service: ReservationService = Depends(get_service)):
    return service.get_preparation(sku)


#            la función recibe sku y service (Depends(get_service)) y devuelve service.get_preparation(sku)
# 📝 🫵 Pista V1: copia la FORMA de list_preparations (arriba) y de read_reservation (abajo, que ya tiene
#    un parámetro de ruta entre llaves). Hoy GET /preparations/V60 da 404 "Not Found" porque la ruta no existe.
#    Este TODO va junto con el de service.get_preparation: las dos piezas hacen el 404 en español.
#    🔍 Comprobar: curl -s -w '\n%{http_code}\n' localhost:8000/preparations/CHEMEX  y mirar /docs.


@app.post("/reservations", status_code=201, response_model=ReservationOut, responses={**NOT_FOUND, **CONFLICT}, summary="Reservar")
def create_reservation(data: ReservationIn, service: ReservationService = Depends(get_service)):
    return service.create_reservation(data)
    # 📝 "data: ReservationIn" → FastAPI lee el JSON del cuerpo y lo valida ANTES de llamar a esta función.
    #    Si llega aquí, la forma ya es correcta: solo faltan las reglas (servicio).


@app.get("/reservations/{reservation_id}", response_model=ReservationOut, responses=NOT_FOUND, summary="Una reserva")
def read_reservation(reservation_id: str, service: ReservationService = Depends(get_service)):
    return service.read_reservation(reservation_id)


@app.patch("/reservations/{reservation_id}", response_model=ReservationOut, responses={**NOT_FOUND, **CONFLICT}, summary="Cambiar tazas")
def update_reservation(reservation_id: str, patch: ReservationPatch, service: ReservationService = Depends(get_service)):
    return service.update_cups(reservation_id, patch.cups)


@app.delete("/reservations/{reservation_id}", status_code=204, responses=NOT_FOUND, summary="Cancelar")
def cancel_reservation(reservation_id: str, service: ReservationService = Depends(get_service)):
    service.cancel_reservation(reservation_id)
    return Response(status_code=204)
    # 📝 204 = "hecho, y no hay nada que mostrar": la respuesta va VACÍA (sin JSON).


# ---- 🚀 RETO "PUT frente a PATCH" (Para después) ----
@app.put("/reservations/{reservation_id}", response_model=ReservationOut, responses={**NOT_FOUND, **CONFLICT}, summary="Reemplazar reserva")
def replace_reservation(reservation_id: str, data: ReservationPut, service: ReservationService = Depends(get_service)):
    return service.replace_reservation(reservation_id, data)
    # 📝 PUT exige el cuerpo COMPLETO (name, phone, sku, cups): si falta uno → 422. PATCH solo recibe cups.


# ---- 🚀 RETO "La cata del sábado como recurso" (Para después) ----
@app.get("/tastings", response_model=list[TastingOut], summary="Las catas")
def list_tastings(service: TastingService = Depends(get_tasting_service)):
    return service.list_tastings()


@app.get("/tastings/{code}", response_model=TastingOut, responses=NOT_FOUND, summary="Una cata")
def read_tasting(code: str, service: TastingService = Depends(get_tasting_service)):
    return service.get_tasting(code)


@app.post(
    "/tastings/{code}/registrations",
    status_code=201,
    response_model=TastingRegistrationOut,
    responses={**NOT_FOUND, **CONFLICT},
    summary="Inscribirse en la cata",
)
def register_to_tasting(code: str, data: TastingRegistrationIn, service: TastingService = Depends(get_tasting_service)):
    return service.register(code, data)
    # 📝 Sin cupos → 409 (regla del negocio), igual que "No quedan tazas".


@app.get(
    "/tastings/{code}/registrations/{registration_id}",
    response_model=TastingRegistrationOut,
    responses=NOT_FOUND,
    summary="Una inscripción",
)
def read_registration(code: str, registration_id: str, service: TastingService = Depends(get_tasting_service)):
    return service.read_registration(code, registration_id)


@app.delete("/tastings/{code}/registrations/{registration_id}", status_code=204, responses=NOT_FOUND, summary="Cancelar inscripción")
def cancel_registration(code: str, registration_id: str, service: TastingService = Depends(get_tasting_service)):
    service.cancel_registration(code, registration_id)
    return Response(status_code=204)

# ❓ PREGUNTAS DE REPASO (responde sin mirar arriba)
# 1. ¿Qué diferencia hay entre el 404 "Not Found" y el 404 "No existe la preparación 'CHEMEX'"? ¿Quién produce cada uno?
# 2. ¿Por qué las rutas no tienen try/except para los errores del servicio?
# 3. ¿Qué hace Depends(get_service) y por qué facilita las pruebas?
