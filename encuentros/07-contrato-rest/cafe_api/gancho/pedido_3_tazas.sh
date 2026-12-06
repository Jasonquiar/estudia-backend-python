#!/usr/bin/env bash
# El mismo pedido que la página rechaza, enviado directo al servidor. El servidor ingenuo lo acepta.
curl -s -i -X POST http://127.0.0.1:8000/reservations \
  -H "Content-Type: application/json" \
  -d '{"name": "Camila Rojas", "phone": "3003344556", "sku": "V60", "cups": 3}'
