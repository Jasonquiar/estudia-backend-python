#!/usr/bin/env bash
# Instala mongosh (la consola de MongoDB) desde el repositorio oficial de MongoDB para Debian.
# Si algo falla, el codespace sigue funcionando: Python y PyMongo no dependen de mongosh.
set -euo pipefail
if command -v mongosh >/dev/null; then echo "✔ mongosh ya estaba instalado"; exit 0; fi
curl -fsSL https://pgp.mongodb.com/server-8.0.asc | sudo gpg --batch --yes --dearmor -o /usr/share/keyrings/mongodb-server-8.0.gpg
echo "deb [ signed-by=/usr/share/keyrings/mongodb-server-8.0.gpg ] https://repo.mongodb.org/apt/debian bookworm/mongodb-org/8.0 main" \
  | sudo tee /etc/apt/sources.list.d/mongodb-org-8.0.list >/dev/null
# Solo la fuente de MongoDB: otras fuentes de la imagen base (p. ej. yarn) pueden tener firmas vencidas.
sudo apt-get update -qq -o Dir::Etc::sourcelist=sources.list.d/mongodb-org-8.0.list -o Dir::Etc::sourceparts=- -o APT::Get::List-Cleanup=0
sudo apt-get install -y -qq mongodb-mongosh >/dev/null
echo "✔ mongosh $(mongosh --version) instalado"
