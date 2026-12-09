"""Las operaciones que deciden con una sola escritura: borrar devuelve el documento una sola vez y el cambio de tazas
exige que la reserva siga como se leyó. Son pruebas secuenciales: simulan la lectura obsoleta, no una carrera real."""
from reservations_repo import ReservationsRepo

RESERVA = {"name": "Paula Ramírez", "phone": "3151122334", "sku": "V60", "cups": 2}


def test_delete_returns_the_document_once(db):
    repo = ReservationsRepo(db["reservations"])
    created = repo.create(RESERVA)
    first = repo.delete(str(created["_id"]))
    assert first["cups"] == 2
    assert repo.delete(str(created["_id"])) is None


def test_set_cups_with_a_stale_previous_value_changes_nothing(db):
    repo = ReservationsRepo(db["reservations"])
    created = repo.create(RESERVA)
    assert repo.set_cups(str(created["_id"]), 1, 2) is None
    assert db["reservations"].find_one({"_id": created["_id"]})["cups"] == 2
    assert repo.set_cups(str(created["_id"]), 2, 1)["cups"] == 1


def test_delete_with_a_malformed_id_is_none(db):
    assert ReservationsRepo(db["reservations"]).delete("no-es-un-id") is None
