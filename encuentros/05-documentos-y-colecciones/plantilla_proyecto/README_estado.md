## Persistencia: estado

| Parte | Estado | Evidencia |
|---|---|---|
| Documentos de prueba creados en MongoDB (`<proyecto>_dev`) | ejecutado / simulado / pendiente | Salida de `python semilla.py` |
| Una de las tres consultas con PyMongo | ejecutado / simulado / pendiente | Salida de la consulta |
| Repositorio en memoria (si MongoDB no conectó) | simulado: no es MongoDB | Qué bloqueo hubo y qué falta |

Cómo correrlo: `export MONGO_URI=...` y `python semilla.py`. La URI no está en el repositorio.
