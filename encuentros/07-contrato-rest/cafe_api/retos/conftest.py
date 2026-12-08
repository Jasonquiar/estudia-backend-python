"""🚀 Retos "Para después": las mismas fixtures de tests/ (base test_<uuid> + API real), y además
la cata del sábado sembrada y get_tasting_service apuntando a la base de prueba.
Se corren aparte, para que la meta del profesor siga siendo `37 passed`:  python -m pytest retos -v"""

import pytest
import support

from main import app, get_tasting_service
from seed import seed_tastings
from tasting_service import TastingService
from tastings_repo import RegistrationsRepo, TastingsRepo


@pytest.fixture
def db():
    yield from support.isolated_database()


@pytest.fixture
def api(db):
    client = support.http_client(db)  # siembra la carta y reemplaza get_service
    seed_tastings(db)
    service = TastingService(TastingsRepo(db["tastings"]), RegistrationsRepo(db["tasting_registrations"]))
    app.dependency_overrides[get_tasting_service] = lambda: service
    yield client
    support.clear_overrides()
