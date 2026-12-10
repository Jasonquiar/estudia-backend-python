"""Demo de la vuelta 1: el hash nunca es la clave, y cada hash lleva su propia sal. Uso: python scripts/hash_demo.py"""
# 📝 Salida: hash $argon2id$… · ¿mismo hash dos veces? False (la sal) · verify buena True · mala False.
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
from security import hash_password, verify_password  # noqa: E402

h1, h2 = hash_password("una clave larga"), hash_password("una clave larga")
print("hash:", h1[:34] + "…")
print("¿mismo hash dos veces?", h1 == h2)
print("verify (clave buena):", verify_password("una clave larga", h1))
print("verify (clave mala):", verify_password("otra clave", h1))
