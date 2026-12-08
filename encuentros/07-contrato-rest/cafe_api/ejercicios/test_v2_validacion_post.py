"""V2 · ReservationIn: lo que Pydantic detiene antes de la ruta. Cada 422 comprueba también el estado persistido: no entró nada."""

# 📝 MIS NOTAS (Encuentro 7 · Vuelta 2 · 7 dic 2026)
#
# 🎯 V2: que Pydantic rechace (422) los nombres y teléfonos inválidos, y que NO se guarde nada.
# 🫵 Se completa en src/schemas.py (ReservationIn: name y phone).
#
# ▶️ python -m pytest ejercicios/test_v2_validacion_post.py -v
#    HOY: 4 failed, 8 passed. Fallan phone "12345", phone "6044441234", name "" y name "A"
#    (hoy se aceptan con 201). Los de cups ya pasan: cups ya tiene ge=1 y strict=True.
#    Meta: 12 passed.
import pytest

VALID = {"name": "Daniela Pérez", "phone": "3151122334", "sku": "KYOTO", "cups": 1}


@pytest.mark.parametrize(
    "change, field",
    [
        ({"phone": "12345"}, "phone"),
        ({"phone": "6044441234"}, "phone"),
        ({"name": ""}, "name"),
        ({"name": "A"}, "name"),
        ({"cups": 0}, "cups"),
        ({"cups": 2.5}, "cups"),
        ({"cups": "2"}, "cups"),
    ],
)
def test_invalid_field_is_422_and_names_the_field(api, db, change, field):
    response = api.post("/reservations", json={**VALID, **change})
    assert response.status_code == 422
    assert field in [part for error in response.json()["detail"] for part in error["loc"]]
    # 📝 El 422 de FastAPI trae una lista de errores; cada uno tiene "loc" (dónde): ["body", "phone"].
    #    Esta línea exige que el error señale EL campo correcto (no basta con "algún 422").
    assert db["reservations"].count_documents({}) == 0


@pytest.mark.parametrize("missing", ["name", "phone", "sku", "cups"])
def test_missing_field_is_422(api, db, missing):
    body = {key: value for key, value in VALID.items() if key != missing}
    # 📝 Copia VALID sin una clave: un campo obligatorio que falta también es 422.
    assert api.post("/reservations", json=body).status_code == 422
    assert db["reservations"].count_documents({}) == 0


def test_valid_order_is_201_and_has_an_id(api):
    response = api.post("/reservations", json=VALID)
    assert response.status_code == 201
    assert set(response.json()) == {"id", "name", "phone", "sku", "cups"}


# ❓ PREGUNTAS DE REPASO (responde sin mirar arriba)
# 1. ¿Por qué "6044441234" debe ser 422 si tiene 10 dígitos?
# 2. ¿Qué revisa la línea con error["loc"] que no revisa el status_code?
# 3. ¿Por qué estos rechazos no necesitan al servicio?
