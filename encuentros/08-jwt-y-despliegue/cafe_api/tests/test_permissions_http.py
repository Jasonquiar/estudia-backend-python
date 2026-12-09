"""Autorización: con token válido, la regla decide. Es 403, no 401."""


def reservation_id_of(client, barista, email):
    return next(r["id"] for r in client.get("/reservations", headers=barista).json() if r["owner"] == email)


def test_only_barista_lists_reservations(client, barista):
    r = client.get("/reservations", headers=barista)
    assert r.status_code == 200 and len(r.json()) == 6
    assert all("phone" in item for item in r.json())


def test_customer_cannot_list_reservations(client, andres):
    r = client.get("/reservations", headers=andres)
    assert r.status_code == 403 and r.json() == {"detail": "Solo la barista ve la lista de reservas"}


def test_list_without_token_is_401(client):
    assert client.get("/reservations").status_code == 401


def test_customer_cannot_cancel_someone_elses_reservation(client, barista, andres, db, stock):
    rid = reservation_id_of(client, barista, "sofia.gomez@gmail.com")
    before, count = stock("V60"), db["reservations"].count_documents({})
    r = client.delete(f"/reservations/{rid}", headers=andres)
    assert r.status_code == 403
    assert db["reservations"].count_documents({}) == count and stock("V60") == before  # nada cambió


def test_owner_cancels_and_cups_come_back(client, barista, sofia, stock):
    rid = reservation_id_of(client, barista, "sofia.gomez@gmail.com")
    before = stock("V60")
    assert client.delete(f"/reservations/{rid}", headers=sofia).status_code == 204
    assert stock("V60") == before + 2
    assert client.get(f"/reservations/{rid}", headers=barista).status_code == 404


def test_barista_cancels_anyone_s_reservation(client, barista):
    rid = reservation_id_of(client, barista, "andres.restrepo@hotmail.com")
    assert client.delete(f"/reservations/{rid}", headers=barista).status_code == 204


def test_customer_cannot_read_or_change_someone_elses_reservation(client, barista, andres):
    rid = reservation_id_of(client, barista, "sofia.gomez@gmail.com")
    assert client.get(f"/reservations/{rid}", headers=andres).status_code == 403
    assert client.patch(f"/reservations/{rid}", json={"cups": 1}, headers=andres).status_code == 403
