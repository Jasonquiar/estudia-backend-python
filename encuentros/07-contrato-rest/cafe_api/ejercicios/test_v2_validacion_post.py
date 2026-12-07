"""V2 · ReservationIn: lo que Pydantic detiene antes de la ruta. Cada 422 comprueba también el estado persistido: no entró nada."""
import pytest

VALID = {"name": "Daniela Pérez", "phone": "3151122334", "sku": "KYOTO", "cups": 1}


@pytest.mark.parametrize("change, field", [
    ({"phone": "12345"}, "phone"),
    ({"phone": "6044441234"}, "phone"),
    ({"name": ""}, "name"),
    ({"name": "A"}, "name"),
    ({"cups": 0}, "cups"),
    ({"cups": 2.5}, "cups"),
    ({"cups": "2"}, "cups"),
])
def test_invalid_field_is_422_and_names_the_field(api, db, change, field):
    response = api.post("/reservations", json={**VALID, **change})
    assert response.status_code == 422
    assert field in [part for error in response.json()["detail"] for part in error["loc"]]
    assert db["reservations"].count_documents({}) == 0


@pytest.mark.parametrize("missing", ["name", "phone", "sku", "cups"])
def test_missing_field_is_422(api, db, missing):
    body = {key: value for key, value in VALID.items() if key != missing}
    assert api.post("/reservations", json=body).status_code == 422
    assert db["reservations"].count_documents({}) == 0


def test_valid_order_is_201_and_has_an_id(api):
    response = api.post("/reservations", json=VALID)
    assert response.status_code == 201
    assert set(response.json()) == {"id", "name", "phone", "sku", "cups"}
