"""Lee el payload de un JWT SIN la clave: es base64url, no está cifrado.
Uso: python scripts/leer_payload.py <token>   (o: echo $TOKEN | python scripts/leer_payload.py)"""
# 📝 Lee el payload SIN la clave del servidor: firmado no es cifrado.
import base64
import json
import sys

token = (sys.argv[1] if len(sys.argv) > 1 else sys.stdin.read()).strip()
payload = token.split(".")[1]
print(json.dumps(json.loads(base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4))), ensure_ascii=False))
