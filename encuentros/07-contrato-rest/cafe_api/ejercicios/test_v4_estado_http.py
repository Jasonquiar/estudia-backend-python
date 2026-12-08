"""V4 · pruebas HTTP que comparan la respuesta con el estado persistido, y el PATCH que solo acepta `tazas`.
Completa test_delete_gives_the_cups_back; las demás ya están escritas y esperan que ReservationPatch use extra="forbid"."""

# 📝 MIS NOTAS (Encuentro 7 · Vuelta 4 · 7 dic 2026)
#
# 🎯 V4: PATCH solo acepta "cups" (422 con cualquier otro campo) y una prueba de DELETE que compara
#    la respuesta con lo que quedó en la base.
#    (El docstring dice "tazas", pero el campo se llama "cups".)
# 🫵 Se completa en DOS lugares: src/schemas.py (ReservationPatch con extra="forbid")
#    y AQUÍ: test_delete_gives_the_cups_back (escribir los asserts).
#
# ▶️ python -m pytest ejercicios/test_v4_estado_http.py -v
#    HOY: 2 failed, 5 passed.
#      - test_delete_gives_the_cups_back → "Failed: TODO V4…" (el pytest.fail a propósito)
#      - test_patch_with_a_field_that_is_not_tazas… → 200 en vez de 422 (Pydantic ignora "price")
#    Meta: 7 passed.
import pytest

ORDER = {"name": "Mateo Pérez", "phone": "3159900112", "sku": "V60", "cups": 2}


def stock(db, sku="V60"):
    return db["products"].find_one({"sku": sku})["cups_available"]


def create(api, **change):
    response = api.post("/reservations", json={**ORDER, **change})
    assert response.status_code == 201
    return response.json()


def test_delete_gives_the_cups_back(api, db):
    created = create(api)
    assert stock(db) == 18
    response = api.delete(f"/reservations/{created['id']}")
    # TODO (V4): comprueba el 204 y el cuerpo vacío, que las existencias volvieron a 20, que la colección quedó vacía
    #            y que un GET posterior de ese id es 404
    assert response.status_code == 204
    assert response.content == b""
    assert stock(db) == 20
    assert db["reservations"].count_documents({}) == 0
    assert api.get(f"/reservations/{created['id']}").status_code == 404
    # 📝 🫵 Pistas (no es la solución): son 4 asserts, uno por cada cosa del TODO.
    #    - El código y el cuerpo vacío: response.status_code y response.content (los bytes del cuerpo).
    #    - Las tazas: usa la función stock(db) de arriba (antes del DELETE eran 18).
    #    - La colección vacía: mira cómo cuenta documentos test_v2 (count_documents).
    #    - El GET posterior: el mismo id con api.get(...) y su status_code.
    #    Y borra el pytest.fail. Comprueba que tu prueba DETECTA: comenta la línea de release en
    #    service.cancel_reservation, corre (¿falla?) y restaura.


def test_patch_with_a_field_that_is_not_tazas_is_422_and_changes_nothing(api, db):
    created = create(api)
    response = api.patch(f"/reservations/{created['id']}", json={"cups": 1, "price": 1})
    assert response.status_code == 422
    assert db["reservations"].find_one({"phone": ORDER["phone"]})["cups"] == 2
    assert stock(db) == 18


def test_patch_fewer_cups_releases_the_difference(api, db):
    created = create(api)
    response = api.patch(f"/reservations/{created['id']}", json={"cups": 1})
    assert response.status_code == 200 and response.json()["cups"] == 1
    assert stock(db) == 19


def test_patch_more_cups_reserves_the_difference(api, db):
    created = create(api, cups=1)
    assert api.patch(f"/reservations/{created['id']}", json={"cups": 2}).status_code == 200
    assert stock(db) == 18


def test_patch_to_three_cups_is_409_and_nothing_changes(api, db):
    created = create(api, cups=1)
    response = api.patch(f"/reservations/{created['id']}", json={"cups": 3})
    assert response.status_code == 409
    assert db["reservations"].find_one({"phone": ORDER["phone"]})["cups"] == 1
    assert stock(db) == 19


# 📝 getattr(api, "get") es lo mismo que api.get: así la misma prueba corre con GET y con DELETE.
#    Un id mal formado ("no-es-un-id") o que no existe debe ser 404, nunca 500.
@pytest.mark.parametrize("call", ["get", "delete"])
def test_malformed_and_unknown_ids_are_404_not_500(api, call):
    for reservation_id in ("no-es-un-id", "665f1c2ab3e4d5f6a7b8c9d0"):
        assert getattr(api, call)(f"/reservations/{reservation_id}").status_code == 404
    assert api.patch("/reservations/no-es-un-id", json={"cups": 1}).status_code == 404


# ❓ PREGUNTAS DE REPASO (responde sin mirar arriba)
# 1. ¿Por qué una prueba de DELETE debe revisar las tazas y no solo el 204?
# 2. Sin extra="forbid", ¿qué le pasa al campo "price" del PATCH? ¿Por qué eso es peligroso?
# 3. ¿Qué diferencia hay entre PATCH (cambiar una parte) y PUT (reemplazar todo)? (Reto de "Para después".)
