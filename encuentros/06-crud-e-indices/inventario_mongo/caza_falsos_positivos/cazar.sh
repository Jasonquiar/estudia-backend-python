#!/usr/bin/env bash
# Uso: MONGO_URI=mongodb://localhost:27017 bash cazar.sh   (desde esta carpeta)
# Crea UNA base test_<uuid> para esta demostración, la comparte solo entre las corridas que muestran
# la contaminación y la borra al final. Nunca toca otra base.
set -u
export PYTHONDONTWRITEBYTECODE=1
export CAZA_DB="test_$(python -c 'import uuid; print(uuid.uuid4().hex[:12])')"
echo "Base de la demostración: $CAZA_DB"
echo "### 1. Repositorio correcto, primera corrida"
python -m pytest -q test_debiles.py -p no:cacheprovider 2>&1 | tail -3
echo "### 2. Repositorio ROTO (crear no guarda, set_stock con typo, get con NameError)"
REPO_VARIANT=broken python -m pytest -q test_debiles.py -p no:cacheprovider 2>&1 | tail -3
echo "### 3. Las pruebas de integración de verdad, con el repositorio roto, fallan"
REPO_VARIANT=broken python -m pytest -q test_fuertes.py -p no:cacheprovider 2>&1 | tail -3
python - <<'PY'
import os
import sys
sys.path.insert(0, "../src")
from connection import check_name, new_client
name = check_name(os.environ["CAZA_DB"])
client = new_client()
client.drop_database(name)
client.close()
PY
