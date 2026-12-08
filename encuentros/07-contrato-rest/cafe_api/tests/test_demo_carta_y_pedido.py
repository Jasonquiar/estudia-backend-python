"""Los ejemplos guiados de hoy (ya resueltos): la carta, un pedido inválido y la regla de 2 tazas por persona."""
# 📝 MIS NOTAS (Encuentro 7 · 7 dic 2026)
#
# 🎯 🧭 Los ejemplos guiados: el profesor los muestra en clase y ya pasan.
#    Son el MODELO de lo que voy a escribir en ejercicios/: pedir por HTTP y luego revisar la base.
#
# 🔍 El patrón de cada prueba:
#    1. Act:    response = api.post(...) / api.get(...)
#    2. Assert: response.status_code == ...          (lo que DICE la API)
#    3. Assert: db["..."].count_documents(...) / stock (lo que QUEDÓ en la base)  ← lo nuevo de hoy
#
# ▶️ python -m pytest tests/test_demo_carta_y_pedido.py -v   → 5 passed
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
    # 📝 20 - 2 = 18. El esperado sale de la carta (20) y del pedido (2), no del código.


def test_cups_as_text_is_422_before_the_route_runs(api, db):
    # 📝 "dos" no es un entero → 422 de Pydantic. La ruta ni se ejecuta: por eso la base sigue igual.
    response = api.post("/reservations", json={**PEDIDO, "cups": "dos"})
    assert response.status_code == 422
    assert db["reservations"].count_documents({}) == 0
    assert stock(db, "V60") == 20


def test_three_cups_is_409_not_422_and_nothing_changes(api, db):
    # 📝 ⭐ La respuesta a la pregunta del día: el mismo pedido del gancho, ahora contra la API real → 409.
    #    3 SÍ es un entero válido (forma correcta) → no es 422. Lo que lo rechaza es una REGLA → 409.
    response = api.post("/reservations", json={**PEDIDO, "cups": 3})
    assert response.status_code == 409
    assert "2 tazas" in response.json()["detail"]
    assert db["reservations"].count_documents({}) == 0
    assert stock(db, "V60") == 20


def test_two_orders_of_the_same_person_add_up(api, db):
    # 📝 La regla es POR PERSONA (por teléfono), no por pedido: 2 + 1 = 3 > 2 → el segundo es 409.
    assert api.post("/reservations", json={**PEDIDO, "cups": 2}).status_code == 201
    second = api.post("/reservations", json={**PEDIDO, "cups": 1})
    assert second.status_code == 409
    assert stock(db, "V60") == 18

# ❓ PREGUNTAS DE REPASO (responde sin mirar arriba)
# 1. ¿Por qué cada prueba revisa la base además del código de respuesta?
# 2. ¿Qué distingue un 422 de un 409 en estas pruebas?
# 3. ¿Por qué después de un rechazo las tazas de V60 siguen en 20?
