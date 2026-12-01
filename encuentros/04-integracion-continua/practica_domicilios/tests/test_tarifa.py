"""
📝 MIS NOTAS (Encuentro 4 · Práctica: una función con muchas ramas · 23 nov 2026)

🎯 Idea central:
   Las 9 pruebas que ya existen (7 funciones; tramos_de_distancia cuenta como 3).
   Todas pasan, pero dejan reglas sin ejecutar. Tu trabajo: agregar las que faltan.

▶️ python -m pytest -v                                               → 9 passed
   python -m pytest --cov=tarifa --cov-branch --cov-report=term-missing
     src/tarifa.py   Stmts 36  Miss 8  Branch 32  BrPart 7  Cover 75%
     (la columna Missing te dice QUÉ líneas de tarifa.py no se ejecutan: léela en tu terminal)

🔎 Reglas que ninguna prueba ejecuta todavía (pistas, sin los números esperados):
   - distancia de MÁS de 10 km              - comunas Santa Elena y Belén
   - lluvia (llueve=True)                   - hora de la noche (22 h a 6 h)
   - cliente "empresa" (cerca y lejos)      - cliente "nuevo" a más de 2 km

✅ RESUELTO (30 nov 2026): 23 pruebas nuevas, cada esperado calculado A MANO
   desde las reglas (la cuenta está en el comentario de cada caso).
   Resultado: 9 → 32 pruebas · cobertura de ramas 75 % → 100 %.
"""
import pytest
from tarifa import FueraDeCobertura, calcular_tarifa


def test_distancia_no_positiva():
    with pytest.raises(ValueError, match="Debe ser positiva"):
        calcular_tarifa(0, "Robledo", 10, "regular")


def test_fuera_de_cobertura():
    with pytest.raises(FueraDeCobertura, match="fuera de cobertura"):
        calcular_tarifa(26, "Robledo", 10, "regular")
    # 📝 26 porque es el primer entero FUERA del límite (25). ¿Y 25 justo? Debe atenderse.


@pytest.mark.parametrize("distancia, esperado", [(1.5, 4000), (4, 6000), (8, 9000)])
def test_tramos_de_distancia(distancia, esperado):
    assert calcular_tarifa(distancia, "Robledo", 10, "regular") == esperado
    # 📝 "Robledo", 10 h, "regular": la combinación NEUTRA (sin recargos ni descuentos).
    #    Así cada prueba aísla UNA regla: aquí solo cambia la distancia.
    #    💡 Ojo: 1,5 / 4 / 8 están en la MITAD de cada tramo. Los bordes (2, 5, 10) no se prueban.


def test_recargo_el_poblado():
    assert calcular_tarifa(3, "El Poblado", 10, "regular") == 7500


def test_hora_pico_del_almuerzo():
    assert calcular_tarifa(3, "Robledo", 12, "regular") == 6600
    # 📝 6.000 × 1,10 = 6.600. Solo cambia la hora (12 h = pico del almuerzo).


def test_cliente_frecuente():
    assert calcular_tarifa(3, "Robledo", 10, "frecuente") == 5400
    # 📝 6.000 × 0,90 = 5.400.


def test_cliente_nuevo_cerca_no_paga():
    assert calcular_tarifa(1.5, "Robledo", 10, "nuevo") == 0

# 📝 🫵 Aquí abajo van tus pruebas nuevas (una por regla, con nombre que diga el caso).
# ✅ Base neutra: "Robledo", 10 h, "regular", sin lluvia → solo cambia UNA regla por prueba.


# ✅ Regla 1 · Bordes de cada tramo (justo en el límite pertenece al tramo de abajo).
@pytest.mark.parametrize("distancia, esperado", [
    (2, 4000),     # "hasta 2 km" incluye el 2
    (5, 6000),
    (10, 9000),
    (10.3, 10200),  # 9.000 + 1.200 × ceil(0,3) = 9.000 + 1.200 × 1 ("se cobra completo")
    (12, 11400),    # 9.000 + 1.200 × 2
    (25, 27000),    # 9.000 + 1.200 × 15 → 25 justo SÍ se atiende
])
def test_bordes_y_mas_de_10_km(distancia, esperado):
    assert calcular_tarifa(distancia, "Robledo", 10, "regular") == esperado


# ✅ Regla 2 · Comunas que nadie probaba.
@pytest.mark.parametrize("comuna, esperado", [
    ("Laureles", 7500),     # 6.000 + 1.500
    ("Santa Elena", 9000),  # 6.000 + 3.000
    ("Belén", 6500),        # 6.000 + 500
])
def test_recargo_por_comuna(comuna, esperado):
    assert calcular_tarifa(3, comuna, 10, "regular") == esperado


# ✅ Regla 3 · Lluvia.
def test_recargo_por_lluvia():
    assert calcular_tarifa(3, "Robledo", 10, "regular", llueve=True) == 8000  # 6.000 + 2.000


# ✅ Regla 4 · Horas, con los bordes (21/22, 5/6, 13/14, 19/20).
@pytest.mark.parametrize("hora, esperado", [
    (21, 6000), (22, 7500),  # 22 h ya es noche: 6.000 × 1,25
    (5, 7500), (6, 6000),    # 6 a. m. ya NO es noche
    (13, 6600), (14, 6000),  # pico del almuerzo es de 12 a 14 (sin incluir 14)
    (19, 6600), (20, 6000),  # pico de la tarde de 18 a 20 (sin incluir 20)
])
def test_recargo_por_hora(hora, esperado):
    assert calcular_tarifa(3, "Robledo", hora, "regular") == esperado


# ✅ Regla 5 · Clientes que nadie probaba.
def test_empresa_cerca():
    assert calcular_tarifa(3, "Robledo", 10, "empresa") == 5100  # 6.000 × 0,85


def test_empresa_lejos():
    # 12 km = 11.400 × 0,95 = 10.830 → a la centena → 10.800
    assert calcular_tarifa(12, "Robledo", 10, "empresa") == 10800


def test_cliente_nuevo_lejos_si_paga():
    assert calcular_tarifa(3, "Robledo", 10, "nuevo") == 6000  # el "gratis" es solo hasta 2 km


# ✅ Redondeo a la centena PAR cuando queda justo a la mitad (encabezado de tarifa.py).
#    Belén + lluvia: 6.000 + 500 + 2.000 = 8.500 → frecuente × 0,90 = 7.650 → 7.600
#    Esta es la prueba que me avisaría si un refactor cambiara el redondeo.
def test_redondeo_a_la_centena_par():
    assert calcular_tarifa(3, "Belén", 10, "frecuente", llueve=True) == 7600


# ❓ PREGUNTAS DE REPASO (responde sin mirar arriba)
# 1. ¿Por qué casi todas las pruebas usan "Robledo", 10 h y "regular"?
# 2. ¿Qué prueba agregarías para el borde exacto de 2 km? ¿Y para 25 km?
# 3. Después de tu refactor, ¿cuál de estas pruebas te avisaría si rompiste el recargo de El Poblado?


# ✅ Todas las reglas a la vez (pregunta 1 de repaso de tarifa.py), calculado a mano:
#    11.400 + 3.000 + 2.000 = 16.400 → × 1,25 = 20.500 → × 0,90 = 18.450 → 18.400 (par)
def test_todas_las_reglas_juntas():
    assert calcular_tarifa(12, "Santa Elena", 23, "frecuente", llueve=True) == 18400

#
# ✅ RESPUESTAS (30 nov 2026)
# 1. Es la combinación neutra (sin recargos ni descuentos): así cada prueba cambia
#    UNA sola cosa y, si falla, sé exactamente qué regla se rompió.
# 2. Las de test_bordes_y_mas_de_10_km: 2 km → 4.000 y 25 km → 27.000 (se atiende).
# 3. test_recargo_el_poblado (y test_recargo_por_comuna para Laureles).
