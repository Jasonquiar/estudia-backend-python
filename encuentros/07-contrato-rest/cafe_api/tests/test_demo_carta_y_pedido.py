"""Los ejemplos guiados de hoy (ya resueltos): la carta, un pedido inválido y la regla de 2 tazas por persona."""
PEDIDO = {"name": "Camila Rojas", "phone": "3003344556", "sku": "V60", "cups": 2}


def stock(db, sku):
    return db["products"].find_one({"sku": sku})["cups_available"]


def test_menu_lists_four_preparations(api):
    response = api.get("/preparations")
    assert response.status_code == 200
    assert {item["sku"] for item in response.json()} == {"V60", "KYOTO", "SIPHON", "PRENSA"}


def test_valid_order_is_created_and_persisted(api, db):
    response = api.post("/reservations", json=PEDIDO)
    assert response.status_code == 201
    created = response.json()
    assert created["id"] and created["cups"] == 2
    assert db["reservations"].count_documents({"phone": PEDIDO["phone"]}) == 1
    assert stock(db, "V60") == 18


def test_cups_as_text_is_422_before_the_route_runs(api, db):
    response = api.post("/reservations", json={**PEDIDO, "cups": "dos"})
    assert response.status_code == 422
    assert db["reservations"].count_documents({}) == 0
    assert stock(db, "V60") == 20


def test_three_cups_is_409_not_422_and_nothing_changes(api, db):
    response = api.post("/reservations", json={**PEDIDO, "cups": 3})
    assert response.status_code == 409
    assert "2 tazas" in response.json()["detail"]
    assert db["reservations"].count_documents({}) == 0
    assert stock(db, "V60") == 20


def test_two_orders_of_the_same_person_add_up(api, db):
    assert api.post("/reservations", json={**PEDIDO, "cups": 2}).status_code == 201
    second = api.post("/reservations", json={**PEDIDO, "cups": 1})
    assert second.status_code == 409
    assert stock(db, "V60") == 18
