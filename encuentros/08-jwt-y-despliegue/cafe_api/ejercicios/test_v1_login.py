"""Vuelta 1 · completa authenticate_user en src/auth.py."""
# 📝 python -m pytest ejercicios/test_v1_login.py -v → 5 passed (antes: 2 failed, 3 passed)


def test_login_returns_a_bearer_token(client, password):
    r = client.post("/token", data={"username": "sofia.gomez@gmail.com", "password": password})
    assert r.status_code == 200
    assert r.json()["token_type"] == "bearer" and r.json()["access_token"].count(".") == 2
    assert password not in r.text and "password_hash" not in r.text


def test_wrong_password_is_401(client):
    r = client.post("/token", data={"username": "sofia.gomez@gmail.com", "password": "no-es-esta"})
    assert r.status_code == 401 and r.json() == {"detail": "Correo o clave incorrectos"}


def test_unknown_email_looks_the_same_as_a_wrong_password(client):
    wrong = client.post("/token", data={"username": "sofia.gomez@gmail.com", "password": "no-es-esta"})
    unknown = client.post("/token", data={"username": "nadie@gmail.com", "password": "no-es-esta"})
    assert unknown.status_code == wrong.status_code == 401 and unknown.json() == wrong.json()


def test_the_database_keeps_a_hash_not_the_password(db, password):
    for user in db["users"].find({}):
        assert user["password_hash"] != password and password not in user["password_hash"]


def test_each_role_gets_its_own_token(client, password):
    for email in ("juandavid.garcia@cafeladera.co", "andres.restrepo@hotmail.com"):
        assert client.post("/token", data={"username": email, "password": password}).status_code == 200
