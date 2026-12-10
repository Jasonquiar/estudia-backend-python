# 📝 Mis herramientas · ¿En qué entorno estoy?

Trabajo el curso en **dos entornos** del mismo computador, y cada uno se comporta distinto:

| | 🐧 **WSL** (Ubuntu dentro de Windows) | 🪟 **Windows local** |
|---|---|---|
| Cómo lo reconozco | La terminal dice `jasonquiar@Jasonquiar:~$`. VS Code muestra abajo a la izquierda **"WSL: Ubuntu"**. | PowerShell dice `PS C:\...>`. VS Code **no** muestra "WSL" abajo a la izquierda. |
| MongoDB | El de **Windows**, en `localhost:27017`. Funciona gracias a la red `mirrored` del `.wslconfig`. | El de Windows, en `localhost:27017`. |
| Python | `.venv` creado **en WSL** → `source .venv/bin/activate` | `.venv` creado **en Windows** → `.venv\Scripts\activate` |
| Docker | `docker` es **Podman disfrazado** (no hay Docker Desktop). | No hay Docker (no está instalado Docker Desktop). |
| ¿Necesito Docker para las clases? | **No.** | **No.** |

🧠 **La idea clave:** Docker en este curso solo sirve para **encender un MongoDB** (`compose.yaml`) o el **entorno de Codespaces** (`.devcontainer/`). Yo ya tengo MongoDB 9.0.8 instalado en Windows, y WSL lo ve en `localhost:27017`. Por eso Docker es **opcional**.

## 🔎 El diagnóstico: `donde_estoy.py`

Responde 4 preguntas: en qué sistema estoy, qué Python uso, si responde MongoDB y si funciona Docker. Solo **lee**: no cambia nada.

```sh
# WSL (desde la raíz del repositorio)
python3 mis-herramientas/donde_estoy.py

# Windows (PowerShell, desde la raíz del repositorio)
py mis-herramientas\donde_estoy.py
```

Si lo corro con el `.venv` del encuentro activo y con `MONGO_URI` definida, también me dice la **versión** de MongoDB.

## ❌ "El docker falla" en WSL: por qué y cómo se arregla

**El síntoma:** VS Code (la extensión de Docker o "Reopen in Container") o `docker compose …` fallan con
`DockerException: Error while fetching server API version: … FileNotFoundError` (o `PermissionError`).

**La causa:**
1. El comando `docker` de mi WSL es un **disfraz de Podman** (paquete `podman-docker`). Docker Engine no está instalado.
2. `docker compose` necesita hablar con Podman por un "enchufe" (el *socket* `/run/user/1000/podman/podman.sock`), y ese enchufe está **apagado**.
3. `/var/run/docker.sock` existe, pero es de `root` y del grupo `docker`, y mi usuario no está en ese grupo → `PermissionError`.

**El arreglo** (una sola vez, sin `sudo`):
```sh
systemctl --user enable --now podman.socket                                        # enciende el enchufe y lo deja encendido siempre
echo 'export DOCKER_HOST=unix:///run/user/1000/podman/podman.sock' >> ~/.bashrc    # que docker-compose y VS Code usen ese enchufe
source ~/.bashrc
docker compose -f .devcontainer/compose.yaml ps                                    # ya no debe dar FileNotFoundError
```
Después, **cierra y vuelve a abrir VS Code** para que tome el `DOCKER_HOST`.
Para deshacerlo: `systemctl --user disable --now podman.socket` y borrar esa línea del `~/.bashrc`.

⚠️ **No enciendas `compose.yaml` (el de la raíz) mientras corre el MongoDB de Windows:** los dos quieren el puerto `27017`, y con la red `mirrored` chocan.
Si VS Code ofrece **"Reopen in Container"** al abrir el repositorio, puedo responder **"Don't Show Again"**. Ese contenedor es para Codespaces, y yo no lo necesito.
