"""V3 · las reglas viven en el servicio: la prensa no se reserva, sin existencias, sku desconocido. Todo rechazo deja la base igual."""
# 📝 MIS NOTAS (Encuentro 7 · Vuelta 3 · 7 dic 2026)
#
# 🎯 V3: las reglas en el servicio (409) y el descuento atómico en el repositorio.
# 🫵 Se completa en src/products_repo.py (reserve) y src/service.py (create_reservation y _reserve_or_fail).
#
# ▶️ python -m pytest ejercicios/test_v3_reglas_409.py -v
#    HOY: 4 failed, 2 passed.
#      - french_press → 201 en vez de 409 (la PRENSA se reserva y queda en -1)
#      - unknown_sku  → 500 en vez de 404 (se arregla con el TODO de V1 en el servicio)
#      - sold_out y not_enough → 201 en vez de 409 (reserve descuenta siempre)
#    Meta: 6 passed.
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
    # 📝 Arrange directo en la base: deja KYOTO con 1 sola taza para probar el "se acabó".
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
    # 📝 Una prueba "de arquitectura": lee main.py como TEXTO y exige que no tenga reglas ni MongoDB.
    #    ⚠️ Si escribes la regla en la ruta (en vez del servicio), esta prueba te avisa.
    """Comprobación textual limitada: main.py no menciona la constante de 2 tazas ni el $inc.
    No prueba por sí sola que las rutas sean delgadas."""
    source = (Path(__file__).resolve().parent.parent / "src" / "main.py").read_text(encoding="utf-8")
    assert "$inc" not in source and "MAX_CUPS" not in source and "find_one" not in source

# ❓ PREGUNTAS DE REPASO (responde sin mirar arriba)
# 1. ¿Por qué un sku desconocido es 404 y no 409?
# 2. En test_sold_out..., ¿qué tres cosas se revisan después del segundo pedido?
# 3. ¿Qué pasaría si la regla de "reservable" se escribiera en main.py en vez de en el servicio?
