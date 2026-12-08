"""V1 · GET /preparations/{sku}: 200 con el contrato, 404 con su mensaje y los esquemas en /openapi.json (lo que muestra /docs)."""

# 📝 MIS NOTAS (Encuentro 7 · Vuelta 1 · 7 dic 2026)
#
# 🎯 V1: la ruta GET /preparations/{sku} con su 404 en español.
# 🫵 Se completa en DOS archivos:  src/main.py (la ruta)  +  src/service.py (get_preparation lanza NotFoundError).
#
# ▶️ python -m pytest ejercicios/test_v1_contrato_get.py -v
#    HOY: 4 failed (la ruta no existe: todo es 404 "Not Found", y /openapi.json no la tiene → KeyError).
#    Meta: 4 passed.


def test_known_sku_returns_the_preparation(api):
    response = api.get("/preparations/V60")
    assert response.status_code == 200
    assert response.json() == {
        "sku": "V60", "name": "V60", "price": 9000, "reservable": True, "cups_available": 20,
        "description": response.json()["description"],
        # 📝 La descripción es larga: la prueba no la copia, solo exige que la clave exista.
    }


def test_unknown_sku_is_404_with_a_spanish_detail(api):
    response = api.get("/preparations/CHEMEX")
    assert response.status_code == 404
    assert response.json() == {"detail": "No existe la preparación 'CHEMEX'"}


def test_sku_is_case_sensitive_so_lowercase_is_404(api):
    # 📝 "v60" ≠ "V60": MongoDB distingue mayúsculas. Que sea 404 es parte del contrato.
    assert api.get("/preparations/V60").status_code == 200
    assert api.get("/preparations/v60").status_code == 404


def test_docs_describe_the_200_schema_and_the_404(api):
    # 📝 Revisa la DOCUMENTACIÓN (/openapi.json, lo que dibuja /docs): que diga que el 200 usa PreparationOut
    #    y que existe un 404. Eso lo logran response_model= y responses= en la ruta.
    operation = api.get("/openapi.json").json()["paths"]["/preparations/{sku}"]["get"]
    assert operation["responses"]["200"]["content"]["application/json"]["schema"]["$ref"].endswith("/PreparationOut")
    assert "404" in operation["responses"]

# ❓ PREGUNTAS DE REPASO (responde sin mirar arriba)
# 1. ¿Por qué hacen falta dos cambios (ruta y servicio) para que el 404 diga "No existe la preparación 'CHEMEX'"?
# 2. ¿Para qué sirve que /docs muestre el 404, si la API ya lo devuelve?
