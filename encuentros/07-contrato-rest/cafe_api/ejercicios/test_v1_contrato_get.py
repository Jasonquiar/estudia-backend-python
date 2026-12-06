"""V1 · GET /preparations/{sku}: 200 con el contrato, 404 con su mensaje y los esquemas en /openapi.json (lo que muestra /docs)."""


def test_known_sku_returns_the_preparation(api):
    response = api.get("/preparations/V60")
    assert response.status_code == 200
    assert response.json() == {
        "sku": "V60", "name": "V60", "price": 9000, "reservable": True, "cups_available": 20,
        "description": response.json()["description"],
    }


def test_unknown_sku_is_404_with_a_spanish_detail(api):
    response = api.get("/preparations/CHEMEX")
    assert response.status_code == 404
    assert response.json() == {"detail": "No existe la preparación 'CHEMEX'"}


def test_sku_is_case_sensitive_so_lowercase_is_404(api):
    assert api.get("/preparations/V60").status_code == 200
    assert api.get("/preparations/v60").status_code == 404


def test_docs_describe_the_200_schema_and_the_404(api):
    operation = api.get("/openapi.json").json()["paths"]["/preparations/{sku}"]["get"]
    assert operation["responses"]["200"]["content"]["application/json"]["schema"]["$ref"].endswith("/PreparationOut")
    assert "404" in operation["responses"]
