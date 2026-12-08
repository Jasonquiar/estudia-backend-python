"""Las operaciones que deciden con una sola escritura: borrar devuelve el documento una sola vez y el cambio de tazas
exige que la reserva siga como se leyó. Son pruebas secuenciales: simulan la lectura obsoleta, no una carrera real."""
# 📝 MIS NOTAS (Encuentro 7 · 7 dic 2026)
#
# 🎯 Pruebas del repositorio SIN HTTP (solo usan db, no api).
#    Comprueban las operaciones "de una sola escritura":
#    - borrar dos veces: la primera devuelve el documento, la segunda None (no se devuelven tazas dos veces).
#    - set_cups con un valor viejo no cambia nada (alguien lo cambió mientras tanto).
#    ⚠️ Como dice el docstring: SIMULAN la lectura vieja paso a paso; no son dos pedidos a la vez de verdad.
#
# ▶️ python -m pytest tests/test_repos_atomicos.py -v   → 3 passed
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

# ❓ PREGUNTAS DE REPASO (responde sin mirar arriba)
# 1. ¿Qué problema evita que delete devuelva None la segunda vez? (Pista: devolver tazas.)
# 2. En test_set_cups..., ¿por qué set_cups(id, 1, 2) devuelve None si la reserva tiene 2 tazas?
