"""Tarifa de un domicilio en Medellín, en pesos colombianos.

Reglas, en este orden:
1. Distancia: hasta 2 km, 4.000; hasta 5 km, 6.000; hasta 10 km, 9.000; más de 10 km,
   9.000 más 1.200 por cada km adicional (se cobra completo). Más de 25 km no se atiende.
2. Comuna: El Poblado y Laureles, +1.500; Santa Elena, +3.000; Belén, +500.
3. Lluvia: +2.000.
4. Hora: de 10 p. m. a 6 a. m., +25 %; de 12 a 2 p. m. y de 6 a 8 p. m., +10 %.
5. Cliente: frecuente, -10 %; empresa, -15 % hasta 10 km y -5 % si es más lejos;
   nuevo, gratis hasta 2 km.
El valor final se redondea a la centena; si queda justo a la mitad, a la centena par (7.650 → 7.600).
"""
# 📝 MIS NOTAS (Encuentro 4 · Práctica: una función con muchas ramas · 23 nov 2026)
#
# 🎯 Idea central:
#    Una sola función, calcular_tarifa, con MUCHAS decisiones (if/elif/or/and).
#    Las pruebas actuales pasan, pero:
#    📊 la cobertura de ramas es 75 % (hay reglas que ninguna prueba ejecuta), y
#    🌳 Ruff dice: C901 `calcular_tarifa` is too complex (17 > 10).
#
# 🧮 Ejemplo calculado A MANO desde las reglas (no desde el código):
#    3 km, El Poblado, 10 a. m., regular, sin lluvia
#    → distancia 6.000 + comuna 1.500 = 7.500 → hora normal → regular → 7.500 ✅ (test_recargo_el_poblado)
#
# ⚠️ El ORDEN importa: los recargos fijos (comuna, lluvia) se suman ANTES de los porcentajes
#    (hora, cliente). Primero sumas, luego multiplicas.
#
# ✅ Práctica RESUELTA (30 nov 2026): ver el bloque ✅ REFACTOR más abajo.
#    1. Leer el reporte de cobertura → elegir una rama sin cubrir → escribir su prueba.
#    2. UNA mejora: retornos tempranos, una tabla (diccionario) o extraer una función.
#    3. Repetir cobertura y ruff. Las pruebas deben seguir verdes.
#    📦 Entregable: complejidad antes/después, cobertura antes/después y qué prueba
#       les habría avisado si la mejora hubiera cambiado el comportamiento.
#
# ▶️ ruff check --isolated --select C901 --config 'lint.mccabe.max-complexity=1' \
#        --output-format concise src/tarifa.py
#    → src/tarifa.py:46:5: C901 `calcular_tarifa` is too complex (17 > 1)   (sale con código 1 a propósito)
#    🧮 ¿De dónde sale 17? 1 (el camino base) + 1 por cada if y cada elif (hay 16).
#       Ruff (mccabe) NO suma los "or"/"and": por eso no pasa de 17.
from math import ceil


class FueraDeCobertura(Exception):
    """El domicilio queda más lejos de lo que se atiende."""


# ✅ REFACTOR (30 nov 2026) · Mejora elegida: TABLAS (diccionarios) + EXTRAER FUNCIONES.
#    Antes: UNA función con 16 if/elif → complejidad 17.
#    Ahora: cada regla vive en su propia función pequeña, y los valores fijos
#    (tramos, comunas, descuentos) están en tablas que se leen como el encabezado.
#    El comportamiento NO cambió: las 31 pruebas siguen verdes y equivalencia.py
#    del profe da 0 diferencias en 7.840 combinaciones.

# ✅ Regla 1 · (hasta km, tarifa). Se recorre en orden y gana el primer tramo que alcance.
TRAMOS = [(2, 4000), (5, 6000), (10, 9000)]
BASE_LEJOS, POR_KM_ADICIONAL = 9000, 1200

# ✅ Regla 2 · Comuna → recargo. Una comuna que no está en la tabla suma 0.
RECARGO_COMUNA = {"El Poblado": 1500, "Laureles": 1500, "Santa Elena": 3000, "Belén": 500}

RECARGO_LLUVIA = 2000


def _validar(distancia_km):
    if distancia_km <= 0:
        raise ValueError(f"Distancia inválida: {distancia_km}. Debe ser positiva")
    if distancia_km > 25:
        raise FueraDeCobertura(f"{distancia_km} km queda fuera de cobertura (máximo 25)")


def _por_distancia(distancia_km):
    for hasta, valor in TRAMOS:
        if distancia_km <= hasta:
            return valor  # ✅ retorno temprano: en cuanto encuentra su tramo, sale
    # 📝 "Se cobra completo": 10,3 km → ceil(0,3) = 1 km adicional → 9.000 + 1.200.
    return BASE_LEJOS + POR_KM_ADICIONAL * ceil(distancia_km - 10)


def _factor_hora(hora):
    # 📝 Bordes: 22 SÍ es noche (>=), 6 NO es noche (<). 14 y 20 ya NO son hora pico.
    if hora >= 22 or hora < 6:
        return 1.25
    if 12 <= hora < 14 or 18 <= hora < 20:
        return 1.10
    return 1


def _aplicar_cliente(tarifa, cliente, distancia_km):
    if cliente == "frecuente":
        return tarifa * 0.90
    if cliente == "empresa":
        return tarifa * (0.85 if distancia_km <= 10 else 0.95)
    if cliente == "nuevo" and distancia_km <= 2:
        return 0
    # 📝 "regular", o "nuevo" a más de 2 km: paga la tarifa completa.
    return tarifa


def calcular_tarifa(distancia_km, comuna, hora, cliente, llueve=False):
    _validar(distancia_km)
    # ⚠️ El ORDEN se conserva: primero se SUMAN los recargos fijos (comuna, lluvia)
    #    y después se MULTIPLICAN los porcentajes (hora, cliente), uno tras otro.
    #    Multiplicar los factores entre sí primero (1,25 × 0,90) podría cambiar
    #    los decimales y, con ellos, el redondeo.
    tarifa = _por_distancia(distancia_km) + RECARGO_COMUNA.get(comuna, 0)
    if llueve:
        tarifa += RECARGO_LLUVIA
    factor = _factor_hora(hora)
    if factor != 1:
        tarifa = tarifa * factor
    tarifa = _aplicar_cliente(tarifa, cliente, distancia_km)
    return int(round(tarifa / 100.0) * 100)
    # 📝 Redondeo a la centena, igual que antes. Python redondea "al par" en la mitad exacta:
    #    7.650 → round(76,5) = 76 → 7.600   ·   7.750 → round(77,5) = 78 → 7.800.
    #    ⚠️ Cambiar el redondeo (por ejemplo a "siempre hacia arriba") cambiaría el
    #       comportamiento: lo vigila test_redondeo_a_la_centena_par.

# ❓ PREGUNTAS DE REPASO (responde sin mirar arriba)
# 1. Calcula A MANO: 12 km, Santa Elena, 23 h, frecuente, con lluvia. ¿Cuánto da? Luego escribe la prueba.
# 2. ¿Por qué "el esperado sale de las reglas, no de leer el código"? ¿Qué pasa si lo sacas del código?
# 3. Si cambias los if de la comuna por un diccionario, ¿qué prueba te avisaría si se te olvida Laureles?
# 4. ¿Bajar la complejidad cambia la cobertura? ¿Y subir la cobertura cambia la complejidad?
#
# ✅ RESPUESTAS (30 nov 2026)
# 1. 12 km → 9.000 + 1.200 × 2 = 11.400 · + Santa Elena 3.000 = 14.400 · + lluvia 2.000
#    = 16.400 · × 1,25 (23 h) = 20.500 · × 0,90 (frecuente) = 18.450 → centena par → 18.400.
#    Prueba: test_todas_las_reglas_juntas.
# 2. Si copias el esperado del código, la prueba repite el error del código y
#    siempre pasa: no detecta nada (como test_eco.py del Encuentro 3).
# 3. test_recargo_por_comuna (el caso "Laureles" → 7.500) y test_recargo_el_poblado.
# 4. No necesariamente: son medidas distintas. La complejidad cuenta caminos del
#    código; la cobertura cuenta cuáles de esos caminos ejecutaron las pruebas.
#    Agregar pruebas no cambia la complejidad; refactorizar puede cambiar cuántas
#    ramas hay que cubrir.
