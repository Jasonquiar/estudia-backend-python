#!/usr/bin/env bash
# 📝 MIS NOTAS (Encuentro 7 · El gancho · 7 dic 2026)
# 🎯 Un pedido de 3 tazas enviado DIRECTO al servidor, saltándose la página (que solo permite 2).
# 🔍 Las partes de curl:
#    -s  silencioso (sin barra de progreso)   -i  muestra también el código HTTP y los encabezados
#    -X POST  el método                       -H  un encabezado: "lo que te mando es JSON"
#    -d '{...}'  el cuerpo del pedido
#    \  al final de la línea = "el comando sigue en la línea de abajo"
# ▶️ Con el servidor ingenuo corriendo (ver servidor_ingenuo.py), desde cafe_api/:
#      bash gancho/pedido_3_tazas.sh
#    → HTTP/1.1 201 Created ... {"saved":true,"cups":3}   🤥 lo aceptó
#    Con la API REAL (src/main.py) el mismo pedido da 409: "Máximo 2 tazas por persona al día".
# El mismo pedido que la página rechaza, enviado directo al servidor. El servidor ingenuo lo acepta.
curl -s -i -X POST http://127.0.0.1:8000/reservations \
  -H "Content-Type: application/json" \
  -d '{"name": "Camila Rojas", "phone": "3003344556", "sku": "V60", "cups": 3}'
