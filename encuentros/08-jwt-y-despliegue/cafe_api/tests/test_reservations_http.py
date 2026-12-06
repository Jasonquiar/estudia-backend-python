"""El contrato del E7 (422, 404, 409) con la identidad del E8 puesta."""

NEW = {"name": "Laura Builes", "phone": "3112458790", "sku": "V60", "cups": 1}


def test_preparations_are_public(client):
    r = client.get("/preparations")
    assert r.status_code == 200 and [p["sku"] for p in r.json()] == ["PRENSA", "V60", "KYOTO", "SIPHON"]
    assert client.get("/preparations/KYOTO").json()["price"] == 12000
    assert client.get("/preparations/NOEXISTE").status_code == 404


def test_create_201_and_stock_goes_down(client, andres, stock):
    before = stock("V60")
    r = client.post("/reservations", json=NEW, headers=andres)
    assert r.status_code == 201 and r.json()["id"]
    assert stock("V60") == before - 1


def test_422_for_bad_data(client, andres, stock):
    before = stock("V60")
    for bad in ({**NEW, "cups": 0}, {**NEW, "cups": "dos"}, {**NEW, "phone": "123"}, {k: v for k, v in NEW.items() if k != "name"}):
        assert client.post("/reservations", json=bad, headers=andres).status_code == 422
    assert stock("V60") == before


def test_404_unknown_sku(client, andres):
    assert client.post("/reservations", json={**NEW, "sku": "NOEXISTE"}, headers=andres).status_code == 404


def test_409_three_cups_is_a_rule_not_a_format_error(client, andres, stock):
    before = stock("V60")
    r = client.post("/reservations", json={**NEW, "cups": 3}, headers=andres)
    assert r.status_code == 409 and stock("V60") == before


def test_409_two_cups_per_person_adds_up_by_phone(client, andres, stock):
    assert client.post("/reservations", json=NEW, headers=andres).status_code == 201
    assert client.post("/reservations", json={**NEW, "cups": 1}, headers=andres).status_code == 201
    before = stock("V60")
    assert client.post("/reservations", json=NEW, headers=andres).status_code == 409
    assert stock("V60") == before


def test_409_french_press_is_not_reserved(client, andres):
    r = client.post("/reservations", json={**NEW, "sku": "PRENSA"}, headers=andres)
    assert r.status_code == 409 and "prensa" in r.json()["detail"].lower()


def test_409_without_stock(client, andres, db, stock):
    db["products"].update_one({"sku": "SIPHON"}, {"$set": {"cups_available": 0}})
    r = client.post("/reservations", json={**NEW, "sku": "SIPHON"}, headers=andres)
    assert r.status_code == 409 and stock("SIPHON") == 0


def test_get_unknown_and_malformed_ids_are_404(client, barista):
    assert client.get("/reservations/64b7f0c2a1b2c3d4e5f60718", headers=barista).status_code == 404
    assert client.get("/reservations/no-es-un-id", headers=barista).status_code == 404


def test_patch_adjusts_stock_and_forbids_other_fields(client, andres, stock):
    rid = client.post("/reservations", json=NEW, headers=andres).json()["id"]
    before = stock("V60")
    assert client.patch(f"/reservations/{rid}", json={"cups": 2}, headers=andres).json()["cups"] == 2
    assert stock("V60") == before - 1
    assert client.patch(f"/reservations/{rid}", json={"cups": 2, "sku": "SIPHON"}, headers=andres).status_code == 422
    assert client.patch(f"/reservations/{rid}", json={"cups": 3}, headers=andres).status_code == 409
