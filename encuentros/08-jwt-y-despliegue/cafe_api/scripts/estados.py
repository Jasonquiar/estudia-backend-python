"""Demo de la vuelta 2: los cuatro estados de un token. Necesita JWT_SECRET en el entorno o en .env. Uso: python scripts/estados.py"""
# 📝 Salida: sin token → absent · bueno → valid · alterado → invalid · vencido → expired (necesita JWT_SECRET en .env).
import sys
from datetime import timedelta
from pathlib import Path

from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
from security import TokenAbsent, TokenExpired, TokenInvalid, create_access_token, decode_token  # noqa: E402

load_dotenv()
STATES = {TokenAbsent: "absent", TokenInvalid: "invalid", TokenExpired: "expired"}


def state(token):
    try:
        decode_token(token)
    except (TokenAbsent, TokenInvalid, TokenExpired) as exc:
        return STATES[type(exc)]
    return "valid"


good = create_access_token("sofia.gomez@gmail.com", "customer")
old = create_access_token("sofia.gomez@gmail.com", "customer", expires_delta=timedelta(minutes=-1))
for name, token in [("sin token", None), ("token bueno", good), ("token alterado", good[:-3] + "xyz"), ("vencido hace 1 min", old)]:
    print(f"{name:20} -> {state(token)}")
