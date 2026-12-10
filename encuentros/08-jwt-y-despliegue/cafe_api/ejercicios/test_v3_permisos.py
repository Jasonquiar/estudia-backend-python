"""Vuelta 3 · completa authorize en src/service.py. Con identidad fijada: aquí solo se prueba la regla (403), no el token."""
# 📝 python -m pytest ejercicios/test_v3_permisos.py -v → 5 passed (antes: 2 failed, 3 passed)


def reservation_id(client, email):
    return next(r["id"] for r in _all(client) if r["owner"] == email)


def _all(client):
    from main import app, current_user
    previous = app.dependency_overrides.get(current_user)
    app.dependency_overrides[current_user] = lambda: {"email": "juandavid.garcia@cafeladera.co", "role": "barista"}
    data = client.get("/reservations").json()
    app.dependency_overrides[current_user] = previous
    return data


def test_a_customer_cannot_cancel_someone_elses_reservation(client, act_as, stock, db):
    rid = reservation_id(client, "sofia.gomez@gmail.com")
    before, count = stock("V60"), db["reservations"].count_documents({})
    act_as("andres.restrepo@hotmail.com", "customer")
    assert client.delete(f"/reservations/{rid}").status_code == 403
    assert db["reservations"].count_documents({}) == count and stock("V60") == before


def test_the_owner_cancels_hers_and_the_cups_come_back(client, act_as, stock):
    rid = reservation_id(client, "sofia.gomez@gmail.com")
    before = stock("V60")
    act_as("sofia.gomez@gmail.com", "customer")
    assert client.delete(f"/reservations/{rid}").status_code == 204
    assert stock("V60") == before + 2


def test_the_barista_cancels_anyones(client, act_as):
    rid = reservation_id(client, "andres.restrepo@hotmail.com")
    act_as("juandavid.garcia@cafeladera.co", "barista")
    assert client.delete(f"/reservations/{rid}").status_code == 204


def test_a_customer_cannot_read_or_change_someone_elses(client, act_as):
    rid = reservation_id(client, "sofia.gomez@gmail.com")
    act_as("andres.restrepo@hotmail.com", "customer")
    assert client.get(f"/reservations/{rid}").status_code == 403
    assert client.patch(f"/reservations/{rid}", json={"cups": 1}).status_code == 403


def test_only_the_barista_lists(client, act_as):
    act_as("andres.restrepo@hotmail.com", "customer")
    assert client.get("/reservations").status_code == 403
    act_as("juandavid.garcia@cafeladera.co", "barista")
    assert client.get("/reservations").status_code == 200
