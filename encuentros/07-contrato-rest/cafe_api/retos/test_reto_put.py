"""🚀 RETO "PUT frente a PATCH": PUT /reservations/{id} reemplaza la reserva COMPLETA.
Cada prueba revisa la respuesta Y el estado persistido (la lección de la Vuelta 4)."""

ORDER = {"name": "Mateo Pérez", "phone": "3159900112", "sku": "V60", "cups": 1}


def stock(db, sku):
    return db["products"].find_one({"sku": sku})["cups_available"]


def create(api, **change):
    response = api.post("/reservations", json={**ORDER, **change})
    assert response.status_code == 201
    return response.json()


def test_put_same_sku_only_moves_the_difference(api, db):
    created = create(api)  # 1 V60 → quedan 19
    response = api.put(f"/reservations/{created['id']}", json={**ORDER, "name": "Mateo P.", "cups": 2})
    assert response.status_code == 200
    assert response.json() == {**ORDER, "id": created["id"], "name": "Mateo P.", "cups": 2}
    assert stock(db, "V60") == 18  # se descontó solo 1 más, no 2


def test_put_other_sku_gives_back_old_cups_and_takes_new_ones(api, db):
    created = create(api, cups=2)  # V60: 18
    response = api.put(f"/reservations/{created['id']}", json={**ORDER, "sku": "KYOTO", "cups": 1})
    assert response.status_code == 200
    assert stock(db, "V60") == 20  # las 2 volvieron
    assert stock(db, "KYOTO") == 14  # se tomó 1
    assert db["reservations"].count_documents({}) == 1  # se reemplazó, no se creó otra


def test_put_needs_the_whole_body_422(api, db):
    created = create(api)
    response = api.put(f"/reservations/{created['id']}", json={"cups": 2})  # eso sería un PATCH
    assert response.status_code == 422
    missing = {error["loc"][-1] for error in response.json()["detail"]}
    assert missing == {"name", "phone", "sku"}
    assert stock(db, "V60") == 19  # nada cambió


def test_put_with_an_extra_field_is_422(api, db):
    created = create(api)
    response = api.put(f"/reservations/{created['id']}", json={**ORDER, "price": 1})
    assert response.status_code == 422
    assert db["reservations"].find_one()["cups"] == 1


def test_put_to_prensa_is_409_and_changes_nothing(api, db):
    created = create(api)
    response = api.put(f"/reservations/{created['id']}", json={**ORDER, "sku": "PRENSA"})
    assert response.status_code == 409
    assert "no se reserva" in response.json()["detail"]
    assert db["reservations"].find_one()["sku"] == "V60"
    assert stock(db, "V60") == 19


def test_put_without_cups_left_is_409_and_changes_nothing(api, db):
    created = create(api, cups=2)
    db["products"].update_one({"sku": "KYOTO"}, {"$set": {"cups_available": 0}})
    response = api.put(f"/reservations/{created['id']}", json={**ORDER, "sku": "KYOTO", "cups": 1})
    assert response.status_code == 409
    assert "No quedan tazas" in response.json()["detail"]
    assert stock(db, "V60") == 18  # NO se devolvieron: la reserva sigue siendo de V60
    assert db["reservations"].find_one()["sku"] == "V60"


def test_put_more_than_two_cups_is_409(api, db):
    created = create(api)
    response = api.put(f"/reservations/{created['id']}", json={**ORDER, "cups": 3})
    assert response.status_code == 409
    assert stock(db, "V60") == 19


def test_put_unknown_reservation_or_sku_is_404(api, db):
    assert api.put("/reservations/no-es-un-id", json=ORDER).status_code == 404
    created = create(api)
    response = api.put(f"/reservations/{created['id']}", json={**ORDER, "sku": "CHEMEX"})
    assert response.status_code == 404
    assert stock(db, "V60") == 19
