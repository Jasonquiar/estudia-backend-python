"""📝 ¿Dónde estoy? Diagnóstico del entorno para el curso (funciona en Windows, WSL, Linux y Codespaces).

Uso (desde cualquier carpeta del repositorio, con cualquier Python 3):
    WSL / Linux:   python3 mis-herramientas/donde_estoy.py
    Windows:       py mis-herramientas\\donde_estoy.py

Solo LEE: no instala, no enciende ni cambia nada. Responde 4 preguntas:
  1. ¿En qué sistema estoy?        (Windows, WSL, Linux, Codespaces o Dev Container)
  2. ¿Qué Python estoy usando?     (¿es el .venv del encuentro?)
  3. ¿Responde MongoDB?            (¿en qué dirección y qué versión?)
  4. ¿Funciona Docker?             (¿es Docker de verdad o Podman disfrazado? ¿está encendido?)
"""

import os
import platform
import shutil
import socket
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlparse

OK, NO, OJO = "✅", "❌", "⚠️ "


def run(cmd, timeout=8):
    """Ejecuta un comando y devuelve (código, salida). Nunca lanza excepción."""
    try:
        done = subprocess.run(cmd, check=False, capture_output=True, text=True, timeout=timeout)
        return done.returncode, (done.stdout + done.stderr).strip()
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 1, str(exc)


# ---------- 1. El sistema ----------
def detect_system():
    if os.environ.get("CODESPACES") == "true":
        return "codespaces"
    if Path("/.dockerenv").exists() or os.environ.get("REMOTE_CONTAINERS") or os.environ.get("DEVCONTAINER"):
        return "devcontainer"
    if platform.system() == "Windows":
        return "windows"
    if "microsoft" in platform.release().lower() or os.environ.get("WSL_DISTRO_NAME"):
        return "wsl"
    return platform.system().lower()


def wsl_networking():
    """Lee networkingMode del .wslconfig de Windows (mirrored = WSL y Windows comparten localhost)."""
    for config in Path("/mnt/c/Users").glob("*/.wslconfig"):
        try:
            for line in config.read_text(errors="ignore").splitlines():
                if line.strip().lower().startswith("networkingmode"):
                    return line.split("=", 1)[1].strip()
        except OSError:
            continue
    return "nat (por defecto)"


NAMES = {
    "windows": "🪟 Windows (local)",
    "wsl": "🐧 WSL (Linux dentro de Windows)",
    "codespaces": "☁️  GitHub Codespaces",
    "devcontainer": "📦 Dev Container (dentro de un contenedor)",
    "linux": "🐧 Linux",
    "darwin": "🍎 macOS",
}


def show_system(kind):
    print("\n1️⃣  SISTEMA")
    print(f"   {NAMES.get(kind, kind)} · {platform.platform()}")
    if kind == "wsl":
        net = wsl_networking()
        print(f"   Distribución: {os.environ.get('WSL_DISTRO_NAME', '?')} · red: {net}")
        if net.lower() == "mirrored":
            print(f"   {OK} Red 'mirrored': localhost en WSL es el MISMO localhost de Windows.")
            print("      Por eso el MongoDB instalado en Windows responde aquí en localhost:27017.")


# ---------- 2. Python ----------
def show_python(kind):
    print("\n2️⃣  PYTHON")
    print(f"   Ejecutable: {sys.executable}")
    print(f"   Versión:    {platform.python_version()}")
    venv = os.environ.get("VIRTUAL_ENV")
    if venv:
        print(f"   {OK} Entorno virtual activo: {venv}")
        if kind == "wsl" and venv.startswith("/mnt/"):
            print(f"   {OJO}Ese .venv vive en el disco de Windows: en WSL es lento y puede fallar.")
    else:
        print(f"   {OJO}No hay entorno virtual activo. Entra a la carpeta del encuentro y actívalo:")
        print("      WSL/Linux: source .venv/bin/activate   ·   Windows: .venv\\Scripts\\activate")
    print("   💡 Un .venv creado en WSL NO sirve en Windows (y al revés): cada sistema necesita el suyo.")


# ---------- 3. MongoDB ----------
def show_mongo():
    print("\n3️⃣  MONGODB")
    uri = os.environ.get("MONGO_URI")
    if not uri:
        print(f"   {OJO}MONGO_URI no está definida (las pruebas saldrán 'skipped'). Pruebo con la de por defecto.")
        print("      WSL/Linux: export MONGO_URI=mongodb://localhost:27017")
        print('      Windows (PowerShell): $env:MONGO_URI = "mongodb://localhost:27017"')
        uri = "mongodb://localhost:27017"
    print(f"   URI: {uri}")
    if uri.startswith("mongodb+srv://"):
        print("   (Atlas en la nube: no reviso el puerto; pymongo lo comprobará abajo si está instalado.)")
    else:
        parsed = urlparse(uri)
        host, port = parsed.hostname or "localhost", parsed.port or 27017
        try:
            with socket.create_connection((host, port), timeout=2):
                print(f"   {OK} Algo escucha en {host}:{port}.")
        except OSError:
            print(f"   {NO} Nada escucha en {host}:{port}. Enciende MongoDB (servicio de Windows o 'docker compose up -d').")
            return
    try:
        from pymongo import MongoClient
        from pymongo.errors import PyMongoError
    except ImportError:
        print("   (pymongo no está en este Python: activa el .venv del encuentro para ver la versión.)")
        return
    try:
        info = MongoClient(uri, serverSelectionTimeoutMS=3000).server_info()
        print(f"   {OK} MongoDB {info['version']} responde.")
    except PyMongoError as exc:
        print(f"   {NO} El puerto responde pero MongoDB no: {type(exc).__name__}.")


# ---------- 4. Docker ----------
def show_docker(kind):
    print("\n4️⃣  DOCKER")
    if kind in ("codespaces", "devcontainer"):
        print(f"   {OK} Estás DENTRO del contenedor: MongoDB es el servicio 'mongo' del devcontainer. No necesitas Docker aquí.")
        return
    path = shutil.which("docker")
    if not path:
        print(f"   {NO} No hay comando 'docker' en este sistema.")
        print("      No pasa nada si usas el MongoDB instalado (sección 3). Docker solo hace falta para 'docker compose up -d'.")
        return
    _, version = run(["docker", "--version"])
    is_podman = "podman" in version.lower()
    if is_podman:
        print(f"   {OJO}'docker' es PODMAN disfrazado ({path}). No es Docker de verdad.")
    else:
        print(f"   Comando: {path} · {version}")
    code, out = run(["docker", "info"])
    if code == 0:
        print(f"   {OK} El motor de contenedores responde.")
    else:
        print(f"   {NO} El motor de contenedores NO responde:")
        print(f"      {out.splitlines()[-1][:160] if out else '(sin mensaje)'}")
    if is_podman:
        sock = Path(f"/run/user/{os.getuid()}/podman/podman.sock") if hasattr(os, "getuid") else None
        if sock and not sock.exists():
            print(f"   {NO} El 'enchufe' de Podman está apagado → 'docker compose' falla con FileNotFoundError.")
            print("      Arreglo (una sola vez, sin sudo):  systemctl --user enable --now podman.socket")
        elif sock:
            print(f"   {OK} El 'enchufe' de Podman está encendido: {sock}")
            if os.environ.get("DOCKER_HOST") != f"unix://{sock}":
                print(f"   {OJO}DOCKER_HOST no apunta a Podman (docker-compose y VS Code lo necesitan):")
                print(f"      echo 'export DOCKER_HOST=unix://{sock}' >> ~/.bashrc && source ~/.bashrc")


# ---------- Resumen ----------
def show_summary(kind):
    print("\n🧭 QUÉ USAR EN ESTE ENTORNO")
    if kind == "wsl":
        print("   • MongoDB: el de Windows, en localhost:27017 (gracias a la red 'mirrored'). No necesitas Docker para las clases.")
        print("   • No enciendas el compose.yaml de la raíz mientras corre el MongoDB de Windows: ambos quieren el puerto 27017.")
        print("   • Python: el .venv de cada encuentro, creado DENTRO de WSL (source .venv/bin/activate).")
    elif kind == "windows":
        print("   • MongoDB: el servicio de Windows en localhost:27017.")
        print("   • Python: un .venv creado EN Windows (py -m venv .venv · .venv\\Scripts\\activate). Los de WSL no sirven aquí.")
        print("   • Docker: solo si instalas Docker Desktop; para las clases no hace falta.")
    elif kind in ("codespaces", "devcontainer"):
        print("   • Todo viene listo: MONGO_URI=mongodb://localhost:27017 apunta al servicio 'mongo' del contenedor.")
    else:
        print("   • MongoDB con 'docker compose up -d' desde la raíz, o uno instalado. MONGO_URI=mongodb://localhost:27017")


def main():
    kind = detect_system()
    print("🔎 ¿DÓNDE ESTOY?  (diagnóstico de solo lectura)")
    show_system(kind)
    show_python(kind)
    show_mongo()
    show_docker(kind)
    show_summary(kind)
    print()


if __name__ == "__main__":
    main()
