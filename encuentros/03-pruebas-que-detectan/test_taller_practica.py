"""
📝 MIS NOTAS (Encuentro 3 · Pruebas que detectan · 23 nov 2026)

🎯 Idea central:
   🫵 PRÁCTICA EN SALA. Escribir dos pruebas del Taller:
   ✅ una inscripción que se acepta, y ❌ una que se rechaza porque no hay cupo.
   Después, correr el cazador de mutantes para ver si esas pruebas DETECTAN errores.

📋 Pasos (del README):
   1. Completar las dos pruebas → python -m pytest test_taller_practica.py -v
   2. Cazar → python cazar_mutantes.py   (¿cuáles mutantes sobreviven?)
   3. Escribir la prueba que mata al que sobrevivió y volver a cazar.
   📦 Entregable: cuántos mutantes sobrevivieron al principio y qué prueba lo mató.

✅ RESUELTO (30 nov 2026): las dos pruebas + una tercera que mata al mutante sobreviviente.
"""
import pytest
from taller import InscripcionRechazada, Taller
# 📝 Con el cazador, conftest.py hace que "taller" sea un mutante en vez de taller.py.
#    Por eso tus pruebas no se cambian: el import es el mismo.


@pytest.fixture
def guitarra():
    return Taller("Guitarra en la Casa de la Cultura de Manrique", cupo=2)
    # 📝 Cada prueba recibe un taller NUEVO, vacío, con cupo 2.
    #    💡 Cupo 2 es pequeño a propósito: se llena con solo 2 inscripciones.


def test_inscripcion_valida(guitarra):
    # ✅ Cupo 2, se inscribe 1 → quedan 1 (calculado a mano, no copiado del código).
    assert guitarra.inscribir("Valentina") == 1
    assert guitarra.inscritos == ["Valentina"]
    # 📝 Pistas (no es la solución):
    #    - Act: inscribe a una persona.
    #    - Assert: ¿qué DEBE devolver según el caso (cupo 2, 1 inscrita)? Calcúlalo tú,
    #      no lo copies del código (¡acuérdate de test_eco.py!).
    #    - Assert extra: ¿la persona quedó en guitarra.inscritos?


def test_inscripcion_invalida(guitarra):
    # ✅ Arrange: con cupo 2, dos personas lo llenan.
    guitarra.inscribir("Valentina")
    guitarra.inscribir("Samuel")
    # ✅ Act + Assert: la tercera se rechaza por falta de cupo.
    with pytest.raises(InscripcionRechazada, match="no tiene cupos"):
        guitarra.inscribir("Luisa")
    # ✅ El rechazo no cambia el estado: siguen 2.
    assert len(guitarra.inscritos) == 2
    # 📝 Pistas (no es la solución):
    #    - Arrange: llena el taller (¿cuántas personas hacen falta con cupo 2?).
    #    - Act + Assert: la siguiente inscripción, dentro de pytest.raises(..., match=...).
    #      El texto del mensaje está en taller.py.
    #    - Después del with: ¿cuántos inscritos debe haber? (el rechazo no cambia el estado)

# ✅ PASO 3 · Resultado del primer cazado (solo con las 2 pruebas de arriba):
#    mutante_1: MUERE · mutante_2: SOBREVIVE · mutante_3: SOBREVIVE
#    → 2 sobrevivientes. Cada uno rompe una regla que nadie vigilaba:
#      mutante_2 no tiene la regla "no inscribirse dos veces"  → la mata test_inscripcion_repetida
#      mutante_3 solo revisa cupo < 0 en el setter             → la mata test_no_bajar_cupo_bajo_inscritos
#    Después de agregarlas: los 3 mutantes MUEREN.


def test_inscripcion_repetida(guitarra):
    guitarra.inscribir("Valentina")
    with pytest.raises(InscripcionRechazada, match="ya está inscrita"):
        guitarra.inscribir("Valentina")
    assert guitarra.inscritos == ["Valentina"]


def test_no_bajar_cupo_bajo_inscritos(guitarra):
    guitarra.inscribir("Valentina")
    guitarra.inscribir("Samuel")
    with pytest.raises(InscripcionRechazada, match="No se puede dejar 1 cupos"):
        guitarra.cupo = 1
    assert guitarra.cupo == 2


# 📝 🧟 Pistas para el paso 3 (después de cazar):
#    - Con solo estas dos pruebas, ¿qué reglas de taller.py NO estás vigilando?
#      Repasa las 3 reglas en las notas de taller.py.
#    - Cada mutante que sobrevive rompe una regla que ninguna prueba revisa.
#      Escribe una prueba nueva (test_...) para esa regla.
#    - Recuerda: el cazador primero exige que TODAS tus pruebas pasen contra taller.py.

# ❓ PREGUNTAS DE REPASO (responde sin mirar arriba)
# 1. ¿Por qué la fixture usa cupo=2 y no cupo=30?
# 2. En la prueba inválida, ¿por qué vale la pena revisar len(guitarra.inscritos) después del rechazo?
# 3. Si un mutante sobrevive, ¿quiere decir que el código está bien? ¿Qué quiere decir?
#
# ✅ RESPUESTAS (30 nov 2026)
# 1. Con cupo 2 el taller se llena con 2 personas: la prueba del rechazo es corta.
#    Con 30 habría que inscribir 30 personas antes de probar lo importante.
# 2. Porque un rechazo NO debe cambiar el estado: si el código lanzara el error
#    pero igual agregara a la persona, solo esa línea lo detectaría.
# 3. No. Quiere decir que mis pruebas NO detectan ese error: hay una regla sin
#    vigilancia. Hay que escribir la prueba que la vigile.
