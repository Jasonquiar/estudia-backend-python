"""V4 · pruebas HTTP que comparan la respuesta con el estado persistido, y el PATCH que solo acepta `tazas`.
Completa test_delete_gives_the_cups_back; las demás ya están escritas y esperan que ReservationPatch use extra="forbid"."""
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
    assert response is not None
    pytest.fail("TODO V4: completa las comprobaciones del DELETE")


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


@pytest.mark.parametrize("call", ["get", "delete"])
def test_malformed_and_unknown_ids_are_404_not_500(api, call):
    for reservation_id in ("no-es-un-id", "665f1c2ab3e4d5f6a7b8c9d0"):
        assert getattr(api, call)(f"/reservations/{reservation_id}").status_code == 404
    assert api.patch("/reservations/no-es-un-id", json={"cups": 1}).status_code == 404
