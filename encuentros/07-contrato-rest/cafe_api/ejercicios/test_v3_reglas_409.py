"""V3 · las reglas viven en el servicio: la prensa no se reserva, sin existencias, sku desconocido. Todo rechazo deja la base igual."""
from pathlib import Path


def order(sku="V60", cups=1, phone="3001234567"):
    return {"name": "Laura Torres", "phone": phone, "sku": sku, "cups": cups}


def stock(db, sku):
    return db["products"].find_one({"sku": sku})["cups_available"]


def test_french_press_is_not_reservable_409(api, db):
    response = api.post("/reservations", json=order("PRENSA"))
    assert response.status_code == 409
    assert "no se reserva" in response.json()["detail"]
    assert db["reservations"].count_documents({}) == 0
    assert stock(db, "PRENSA") == 0


def test_unknown_sku_is_404_not_409(api, db):
    response = api.post("/reservations", json=order("CHEMEX"))
    assert response.status_code == 404
    assert db["reservations"].count_documents({}) == 0


def test_reserve_discounts_the_requested_cups(api, db):
    assert api.post("/reservations", json=order("SIPHON", 2)).status_code == 201
    assert stock(db, "SIPHON") == 13


def test_sold_out_is_409_and_stock_stays_at_zero(api, db):
    db["products"].update_one({"sku": "KYOTO"}, {"$set": {"cups_available": 1}})
    assert api.post("/reservations", json=order("KYOTO", 1, "3101111111")).status_code == 201
    response = api.post("/reservations", json=order("KYOTO", 1, "3102222222"))
    assert response.status_code == 409
    assert "No quedan tazas" in response.json()["detail"]
    assert stock(db, "KYOTO") == 0
    assert db["reservations"].count_documents({"sku": "KYOTO"}) == 1


def test_not_enough_for_the_request_changes_nothing(api, db):
    db["products"].update_one({"sku": "SIPHON"}, {"$set": {"cups_available": 1}})
    assert api.post("/reservations", json=order("SIPHON", 2)).status_code == 409
    assert stock(db, "SIPHON") == 1


def test_main_has_no_rule_constants_nor_inc():
    """Comprobación textual limitada: main.py no menciona la constante de 2 tazas ni el $inc.
    No prueba por sí sola que las rutas sean delgadas."""
    source = (Path(__file__).resolve().parent.parent / "src" / "main.py").read_text(encoding="utf-8")
    assert "$inc" not in source and "MAX_CUPS" not in source and "find_one" not in source
