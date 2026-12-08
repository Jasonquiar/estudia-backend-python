"""Los contratos de entrada y de salida. Los de entrada (`*In`, `*Patch`)
se validan antes de entrar a la ruta; los de salida (`*Out`) comprueban la respuesta después de ejecutarla.
Las claves van en español porque son las mismas que ya usa la página del café."""

# 📝 MIS NOTAS (Encuentro 7 · 7 dic 2026)
#
# 🎯 Idea central:
#    Un esquema es la "plantilla" de un dato. FastAPI compara el JSON que llega con la plantilla:
#    si no encaja, responde 422 SIN entrar a la ruta (el servicio ni se entera).
#
# 📋 Los cuatro contratos:
#    PreparationOut    → lo que SALE al pedir la carta (una preparación)
#    ReservationIn     → lo que ENTRA al crear una reserva (POST)        🫵 V2
#    ReservationOut    → lo que SALE al leer/crear una reserva (con id)
#    ReservationPatch  → lo que ENTRA al cambiar una reserva (PATCH)     🫵 V4
#
# ⚠️ OJO: el docstring de arriba dice "claves en español", pero son en inglés (name, phone, cups):
#    el README del profesor dice lo correcto.
from pydantic import BaseModel, ConfigDict, Field


class PreparationOut(BaseModel):
    sku: str
    name: str
    description: str
    price: int
    reservable: bool
    cups_available: int


class ReservationIn(BaseModel):
    # TODO (V2): name con min_length=2 y max_length=80
    name: str = Field(min_length=2, max_length=80)
    # 📝 🫵 Pista V2: hoy "name" acepta cualquier texto, incluso "" o "A" (por eso 2 pruebas de V2 fallan).
    #    Mira cómo está escrito "sku" dos líneas abajo: ese es el patrón (tipo = Field(...)).
    # TODO (V2): phone con pattern r"^3\d{9}$" (celular de 10 dígitos que empieza por 3)
    phone: str = Field(pattern=r"^3\d{9}$")
    # 📝 🫵 Pista V2: el pattern es una expresión regular:  ^ inicio · 3 un tres · \d{9} nueve dígitos · $ fin.
    #    "12345" (corto) y "6044441234" (fijo de Medellín, empieza por 6) deben dar 422.
    #    💡 La r antes de las comillas (r"...") evita que Python interprete la barra \.
    sku: str = Field(min_length=1)
    cups: int = Field(strict=True, ge=1, description="Entero de 1 en adelante")
    # 📝 ge=1 → "greater or equal": 1 o más (0 da 422).
    #    strict=True → solo un entero de verdad: "2" (texto) y 2.5 dan 422. Sin strict, Pydantic convertiría "2" en 2.
    #    ⚠️ Pydantic NO revisa el máximo de 2 tazas: 3 tazas tiene la FORMA correcta. Eso es una REGLA → 409 en el servicio.


class ReservationOut(BaseModel):
    id: str
    # 📝 En MongoDB es _id (un ObjectId); hacia afuera viaja como "id" (texto). Lo convierte public() en service.py.
    name: str
    phone: str
    sku: str
    cups: int


class ReservationPatch(BaseModel):
    # TODO (V4): importa ConfigDict y agrega model_config = ConfigDict(extra="forbid"): un campo no previsto debe ser 422
    # 📝 🫵 Pista V4: por defecto Pydantic IGNORA en silencio los campos que no conoce.
    #    {"cups": 1, "price": 1} hoy pasa (200) y el "price" se pierde sin aviso. Con extra="forbid" → 422.
    #    El import va arriba, junto a BaseModel y Field.
    model_config = ConfigDict(extra="forbid")
    cups: int = Field(strict=True, ge=1)


class ErrorOut(BaseModel):
    detail: str


# 🚀 RETO "PUT frente a PATCH" (Para después). El PUT REEMPLAZA la reserva completa,
#    así que exige TODOS los campos (los mismos de ReservationIn) y prohíbe los que sobran.
#    PATCH = "cambia solo esto" (cups) · PUT = "deja la reserva exactamente así".
class ReservationPut(ReservationIn):
    model_config = ConfigDict(extra="forbid")


# 🚀 RETO "La cata del sábado como recurso" (Para después).
class TastingOut(BaseModel):
    code: str
    name: str
    price: int
    seats_available: int


class TastingRegistrationIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=2, max_length=80)
    phone: str = Field(pattern=r"^3\d{9}$")


class TastingRegistrationOut(BaseModel):
    id: str
    code: str
    name: str
    phone: str


# ❓ PREGUNTAS DE REPASO (responde sin mirar arriba)
# 1. ¿Por qué 3 tazas NO es un 422? ¿Dónde se rechaza y con qué código?
# 2. ¿Qué pasaría con "cups": "2" si quitaras strict=True?
# 3. ¿Por qué un PATCH con un campo desconocido debería ser 422 y no simplemente ignorarse?
