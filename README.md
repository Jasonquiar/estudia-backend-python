# Backend con Python · EstudIA

Repositorio del curso. Aquí encuentras el código de cada encuentro, la plantilla para tu proyecto y el espacio de conversación del grupo.

**Qué vamos a construir:** una API pequeña en Python con reglas de negocio, pruebas automatizadas, persistencia en MongoDB y una organización en capas que puedas explicar y defender. Cada persona (o equipo) trabaja en **su propio proyecto**. Los ejemplos de los encuentros sirven para practicar una técnica; no son un tema obligatorio.

## Cómo está organizado

```
encuentros/            Código de cada encuentro (demo y práctica)
  01-reglas-de-un-servicio/
  02-donde-vive-la-regla/
  03-pruebas-que-detectan/
  04-integracion-continua/
  05-documentos-y-colecciones/
plantilla-proyecto/    Punto de partida para tu repositorio (con compose.yaml y .env.example)
compose.yaml           MongoDB del curso (docker compose up -d)
.env.example           Variables de entorno de ejemplo (MONGO_URI)
```

Las soluciones de referencia se publican **después** de cada encuentro.

## Cómo usarlo

```bash
git clone <URL de este repositorio>
cd estudia-backend-python
git pull          # al inicio de cada encuentro, para traer lo nuevo
python3 encuentros/01-reglas-de-un-servicio/inventario_v1.py
```

## MongoDB del curso

Desde el encuentro 5 trabajamos con MongoDB. Con [Docker](https://docs.docker.com/get-docker/) instalado, desde la raíz de este repositorio:

```bash
docker compose up -d                          # enciende MongoDB 8 (la primera vez lo descarga)
export MONGO_URI=mongodb://localhost:27017    # PowerShell: $env:MONGO_URI = "mongodb://localhost:27017"
```

Los datos se guardan entre una clase y otra. `docker compose stop` lo apaga; `docker compose down -v` lo borra con sus datos. Solo escucha en tu computador. Si no puedes usar Docker, cada encuentro explica cómo usar Atlas M0 o la contingencia.

Para tu proyecto, `plantilla-proyecto/` trae su propio `compose.yaml` y un `.env.example`: cópialos a tu repositorio y no empiezas de cero.

¿No tienes Python instalado todavía? Puedes copiar el código en https://www.online-python.com mientras lo instalas.

## Conversación del grupo (Discussions)

Usa la pestaña **Discussions** de este repositorio:

| Categoría | Para qué |
|---|---|
| ❓ Dudas | Pregunta diciendo **qué intentaste, qué esperabas y qué pasó** (pega el error o el traceback). |
| 🛠️ Muestra tu avance | Comparte un enlace a tu repo, un commit o una captura y pide una revisión concreta. |
| 📚 Recursos | Documentación, artículos o herramientas que te sirvieron, con una línea de por qué. |
| 💬 General | Todo lo demás. |

Si alguien te ayudó, dilo en la respuesta: reconocer aportes es parte de nuestros acuerdos.

Los avisos oficiales del curso (horarios, cambios, asistencia) siguen llegando por el canal oficial del grupo; Discussions es para aprender juntos.

## Nuestros acuerdos

Los construimos en el primer encuentro. Versión de partida:

1. Nos tratamos con respeto y comentamos el trabajo sin descalificar a su autor.
2. Participamos por distintos medios y pedimos ayuda con una pregunta o una evidencia concreta.
3. Cuidamos el tiempo común y avisamos de dificultades de acceso.
4. Usamos los errores para formular hipótesis, probar y aprender.
5. Protegemos datos y credenciales; comprobamos las sugerencias de IA antes de utilizarlas.
6. Escuchamos, respetamos turnos y reconocemos los aportes de otros.
7. Identificamos fuentes y versiones y distinguimos resultados ejecutados, respuestas preparadas y conclusiones pendientes.

## Antes de subir algo

- **Datos ficticios siempre.** Nada de nombres, documentos o teléfonos de personas reales.
- **Nunca subas credenciales**: contraseñas, tokens, cadenas de conexión ni archivos `.env`. El `.gitignore` ya excluye `.env`; si necesitas mostrar la configuración, usa un `.env.example` con valores de mentira.
- Este repositorio y los suyos son **públicos**. Puedes usar un nombre de usuario que no sea tu nombre real.
- **IA permitida**, siempre que puedas explicar y comprobar lo que entregas.
