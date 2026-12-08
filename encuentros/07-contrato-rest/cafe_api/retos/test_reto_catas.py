"""🚀 RETO "La cata del sábado como recurso": /tastings con 8 cupos y $45.000 por persona.
Pregunta del profesor: ¿qué código cuando ya no quedan cupos? → 409 (regla del negocio)."""

PERSON = {"name": "Mateo Pérez", "phone": "3159900112"}
URL = "/tastings/SABADO/registrations"


def seats(db):
    return db["tastings"].find_one({"code": "SABADO"})["seats_available"]


def test_the_tasting_is_a_resource(api):
    assert api.get("/tastings").json() == [{"code": "SABADO", "name": "Cata del sábado", "price": 45000, "seats_available": 8}]
    assert api.get("/tastings/SABADO").status_code == 200
    assert api.get("/tastings/DOMINGO").status_code == 404


def test_register_takes_one_seat(api, db):
    response = api.post(URL, json=PERSON)
    assert response.status_code == 201
    assert response.json()["code"] == "SABADO"
    assert seats(db) == 7
    assert db["tasting_registrations"].count_documents({}) == 1


def test_no_seats_left_is_409_and_changes_nothing(api, db):
    for number in range(8):
        assert api.post(URL, json={"name": f"Persona {number}", "phone": f"300000000{number}"}).status_code == 201
    response = api.post(URL, json=PERSON)  # la persona número 9
    assert response.status_code == 409
    assert "No quedan cupos" in response.json()["detail"]
    assert seats(db) == 0  # nunca negativo
    assert db["tasting_registrations"].count_documents({}) == 8


def test_same_phone_twice_is_409(api, db):
    assert api.post(URL, json=PERSON).status_code == 201
    response = api.post(URL, json={**PERSON, "name": "Otro nombre"})
    assert response.status_code == 409
    assert "ya está inscrito" in response.json()["detail"]
    assert seats(db) == 7  # el segundo intento no gastó cupo


def test_shape_errors_are_422_and_unknown_tasting_is_404(api, db):
    assert api.post(URL, json={**PERSON, "phone": "12345"}).status_code == 422
    assert api.post(URL, json={**PERSON, "price": 0}).status_code == 422  # extra="forbid"
    assert api.post("/tastings/DOMINGO/registrations", json=PERSON).status_code == 404
    assert seats(db) == 8


def test_cancel_gives_the_seat_back(api, db):
    created = api.post(URL, json=PERSON).json()
    response = api.delete(f"{URL}/{created['id']}")
    assert response.status_code == 204
    assert response.content == b""
    assert seats(db) == 8
    assert db["tasting_registrations"].count_documents({}) == 0
    assert api.get(f"{URL}/{created['id']}").status_code == 404
    assert api.delete(f"{URL}/{created['id']}").status_code == 404  # cancelar dos veces no devuelve dos cupos
