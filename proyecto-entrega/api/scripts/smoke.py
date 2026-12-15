"""Prueba de humo contra la API PUBLICADA: la evidencia de los criterios 1 y 2, sin claves de nadie.
  python scripts/smoke.py https://<tu-api>.vercel.app
  python scripts/smoke.py https://<tu-api>.vercel.app https://<tu-web>.vercel.app      (además revisa la página y CORS)
Crea una cuenta de cliente nueva (correo al azar), reserva, choca con la regla y borra lo que reservó.
Solo usa la biblioteca estándar: corre con cualquier Python 3, sin instalar nada."""
# 📝 Resumen: health → docs → carta → registro → login → 201 → 409 → 204 (+ página y CORS si das la URL de la web).
import json
import secrets
import sys
import time
import urllib.error
import urllib.parse
import urllib.request


def call(method, url, body=None, headers=None, form=False):
    """Devuelve (código, cuerpo JSON o texto, cabeceras, milisegundos). Nunca lanza por un 4xx/5xx: el código ES la evidencia."""
    data = None
    headers = dict(headers or {})
    if body is not None and form:
        data = urllib.parse.urlencode(body).encode()
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    elif body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(url, data=data, headers=headers, method=method)
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            status, raw, head = response.status, response.read(), response.headers
    except urllib.error.HTTPError as exc:
        status, raw, head = exc.code, exc.read(), exc.headers
    except (urllib.error.URLError, TimeoutError) as exc:  # nadie respondió: apagado, URL mala o sin red
        status, raw, head = 0, json.dumps({"detail": str(getattr(exc, "reason", exc))}).encode(), {}
    ms = round((time.perf_counter() - start) * 1000)
    try:
        payload = json.loads(raw) if raw else None
    except ValueError:
        payload = raw.decode(errors="replace")[:80]
    return status, payload, head, ms


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    api = sys.argv[1].rstrip("/")
    web = sys.argv[2].rstrip("/") if len(sys.argv) > 2 else None
    results = []

    def check(label, ok, detail):
        ok = bool(ok)
        results.append(ok)
        print(f"{'✅' if ok else '❌'} {label:<42} {detail}")

    status, body, _, ms = call("GET", f"{api}/health")
    cold = "(la primera puede tardar: arranque en frío)"
    check("GET /health → 200", status == 200 and body == {"status": "ok"}, f"{status} · {ms} ms {cold}")
    status, _, _, ms = call("GET", f"{api}/docs")
    check("GET /docs → 200", status == 200, f"{status} · {ms} ms")
    status, body, _, ms = call("GET", f"{api}/preparations")
    ok = status == 200 and isinstance(body, list) and body
    check("GET /preparations → 200 (lee la base)", ok, f"{status} · {ms} ms · {len(body) if ok else body}")
    if status != 200:
        sys.exit("Sin carta no sigo: revisa MONGO_URI, MONGO_DB, Network Access en Atlas y que hayas sembrado (seed.py).")

    email, password = f"humo-{secrets.token_hex(4)}@prueba.co", secrets.token_urlsafe(12)
    status, _, _, ms = call("POST", f"{api}/register", {"email": email, "password": password})
    check("POST /register → 201", status == 201, f"{status} · {email}")
    status, body, _, ms = call("POST", f"{api}/token", {"username": email, "password": password}, form=True)
    check("POST /token → 200", status == 200, f"{status} · {ms} ms")
    if status != 200:
        sys.exit("Sin token no sigo.")
    auth = {"Authorization": f"Bearer {body['access_token']}"}

    phone = "3" + "".join(secrets.choice("0123456789") for _ in range(9))
    sku = next(p["sku"] for p in body_list(api) if p["reservable"] and p["cups_available"] >= 2)
    reservation = {"name": "Prueba de humo", "phone": phone, "sku": sku, "cups": 2}
    status, created, _, ms = call("POST", f"{api}/reservations", reservation, auth)
    check(f"POST /reservations 2 × {sku} → 201", status == 201, f"{status} · {ms} ms")
    status, body, _, ms = call("POST", f"{api}/reservations", {**reservation, "cups": 1}, auth)
    check("otra taza, mismo celular → 409", status == 409, f"{status} · {body.get('detail') if isinstance(body, dict) else body}")
    if isinstance(created, dict) and "id" in created:
        status, _, _, ms = call("DELETE", f"{api}/reservations/{created['id']}", headers=auth)
        check("DELETE /reservations/{id} → 204", status == 204, f"{status} · las tazas vuelven a la carta")

    if web:
        status, _, _, ms = call("GET", web)
        check("La página publicada → 200", status == 200, f"{status} · {web}")
        preflight = {"Origin": web, "Access-Control-Request-Method": "POST", "Access-Control-Request-Headers": "authorization"}
        status, _, head, _ = call("OPTIONS", f"{api}/reservations", headers=preflight)
        allowed = head.get("access-control-allow-origin")
        check("CORS: la API acepta a la página", allowed == web, f"{status} · allow-origin={allowed} (si falta: ALLOWED_ORIGINS en Vercel)")

    print(f"\n{sum(results)}/{len(results)} comprobaciones bien · {time.strftime('%Y-%m-%d %H:%M')}")
    sys.exit(0 if all(results) else 1)


def body_list(api):
    return call("GET", f"{api}/preparations")[1]


if __name__ == "__main__":
    main()
