"""Rutas delgadas: reciben el pedido, llaman al servicio y traducen sus excepciones a 404 y 409.
Aquí no hay reglas del café ni consultas a MongoDB."""
from functools import lru_cache

from fastapi import Depends, FastAPI, Response
from fastapi.responses import JSONResponse

from connection import get_db
from errors import BusinessRuleError, NotFoundError
from products_repo import ProductsRepo
from reservations_repo import ReservationsRepo
from schemas import ErrorOut, PreparationOut, ReservationIn, ReservationOut, ReservationPatch
from service import ReservationService

app = FastAPI(
    title="API del Café La Ladera",
    description="La carta de hoy y las reservas. Máximo 2 tazas por persona, la prensa francesa no se reserva.",
    version="1.0",
)


@lru_cache
def _database():
    return get_db()


def get_service() -> ReservationService:
    db = _database()
    return ReservationService(ProductsRepo(db["products"]), ReservationsRepo(db["reservations"]))


@app.exception_handler(NotFoundError)
def not_found(request, exc):
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(BusinessRuleError)
def rule_broken(request, exc):
    return JSONResponse(status_code=409, content={"detail": str(exc)})


NOT_FOUND = {404: {"model": ErrorOut, "description": "No existe"}}
CONFLICT = {409: {"model": ErrorOut, "description": "Los datos son válidos pero una regla del café los rechaza"}}


@app.get("/preparations", response_model=list[PreparationOut], summary="La carta de hoy")
def list_preparations(service: ReservationService = Depends(get_service)):
    return service.list_preparations()


# TODO (V1): GET /preparations/{sku} con response_model=PreparationOut y responses=NOT_FOUND;
#            la función recibe sku y service (Depends(get_service)) y devuelve service.get_preparation(sku)


@app.post("/reservations", status_code=201, response_model=ReservationOut, responses={**NOT_FOUND, **CONFLICT}, summary="Reservar")
def create_reservation(data: ReservationIn, service: ReservationService = Depends(get_service)):
    return service.create_reservation(data)


@app.get("/reservations/{reservation_id}", response_model=ReservationOut, responses=NOT_FOUND, summary="Una reserva")
def read_reservation(reservation_id: str, service: ReservationService = Depends(get_service)):
    return service.read_reservation(reservation_id)


@app.patch("/reservations/{reservation_id}", response_model=ReservationOut, responses={**NOT_FOUND, **CONFLICT}, summary="Cambiar tazas")
def update_reservation(
    reservation_id: str, patch: ReservationPatch, service: ReservationService = Depends(get_service)
):
    return service.update_cups(reservation_id, patch.cups)


@app.delete("/reservations/{reservation_id}", status_code=204, responses=NOT_FOUND, summary="Cancelar")
def cancel_reservation(reservation_id: str, service: ReservationService = Depends(get_service)):
    service.cancel_reservation(reservation_id)
    return Response(status_code=204)
