# Modelo documental

Proyecto: _nombre de tu proyecto_

## 1. Tres consultas que mi aplicación necesita

| # | Consulta (en una frase) | ¿Con qué filtro? | ¿Qué datos necesito juntos? |
|---|---|---|---|
| 1 | | | |
| 2 | | | |
| 3 | | | |

## 2. Forma de los documentos

Una colección principal (la que más usan las tres consultas). Un documento de ejemplo con datos de prueba:

```json
{
}
```

## 3. Decisión: embebido o referencia

| Dato | Embebido o referencia | Se lee junto con... | Cambia por separado cuando... | Duplicación que acepto y regla para mantenerla |
|---|---|---|---|---|
| | | | | |

## 4. Una regla de validación

- Regla (en una frase):
- Dónde vive: en el objeto (clase) / en la base (validador `$jsonSchema`) / en las dos
- Qué pasa cuando se rompe:

## 5. Una consulta ejecutada en papel

La consulta número ___ sobre mi documento de ejemplo: ¿cuántos viajes a la base necesita?
