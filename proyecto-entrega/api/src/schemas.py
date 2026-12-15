"""Los contratos de entrada y de salida. Los de entrada (`*In`, `*Patch`)
se validan antes de entrar a la ruta; los de salida (`*Out`) comprueban la respuesta después de ejecutarla.
Las claves son las mismas que ya usa la página del café."""

# 📝 Resumen: contratos de entrada y salida. E8: owner y TokenOut · Entrega: kind (Strategy), RegisterIn, UserOut, TastingOut, HealthOut.
# 📝 /docs: el docstring de cada clase es la descripción del schema, y `description` + `examples` de cada Field
#    explican el campo y llenan "Try it out" con datos del café. No cambian la validación.
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator

Kind = Literal["regular", "tasting"]  # otro valor → 422 antes de llegar a la ruta


# ── operación ──────────────────────────────────────────────────────────────


class HealthOut(BaseModel):
    """Respuesta de GET /health: la API está encendida."""

    status: str = Field(description="Siempre `ok` si la API respondió", examples=["ok"])


# ── cuenta ─────────────────────────────────────────────────────────────────


class RegisterIn(BaseModel):
    """Crear cuenta desde la página: siempre como cliente (customer). Las baristas solo se siembran."""

    model_config = ConfigDict(extra="forbid")
    email: str = Field(
        pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$", max_length=120, description="Tu correo: es tu usuario", examples=["laura@ejemplo.co"]
    )
    password: str = Field(min_length=8, max_length=72, description="Tu clave: de 8 a 72 caracteres", examples=["cafe-de-ladera"])


class TokenOut(BaseModel):
    """Respuesta de POST /token: la "pulsera" que demuestra quién eres. Va en el encabezado `Authorization: Bearer <token>`."""

    access_token: str = Field(
        description="El token firmado (JWT). Vence en 30 minutos", examples=["eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."]
    )
    token_type: str = Field("bearer", description="Siempre `bearer`", examples=["bearer"])


class UserOut(BaseModel):
    """Una cuenta, sin la clave."""

    email: str = Field(description="El correo de la cuenta", examples=["laura@ejemplo.co"])
    role: str = Field(description="`customer` (cliente) o `barista`", examples=["customer"])


# ── carta ──────────────────────────────────────────────────────────────────


class PreparationOut(BaseModel):
    """Una preparación de la carta de hoy, con las tazas que quedan."""

    sku: str = Field(description="Código corto de la preparación: se usa para reservar", examples=["V60"])
    name: str = Field(description="Nombre en la carta", examples=["V60"])
    description: str = Field(
        description="Cómo es la preparación", examples=["Método de vertido manual que resalta notas florales y acidez vibrante."]
    )
    price: int = Field(description="Precio de una taza, en pesos colombianos", examples=[9000])
    reservable: bool = Field(description="`false` = no se reserva, solo se pide en la barra (la prensa francesa)", examples=[True])
    cups_available: int = Field(description="Tazas que quedan hoy para reservar", examples=[17])


# ── reservas ───────────────────────────────────────────────────────────────


class ReservationIn(BaseModel):
    """Lo que se envía para reservar tazas (`regular`) o un cupo de la cata (`tasting`). Necesita sesión."""

    kind: Kind = Field("regular", description="regular = tazas de la carta · tasting = cupo en la cata del sábado", examples=["regular"])
    name: str = Field(min_length=2, max_length=80, description="Nombre de quien recoge", examples=["Laura Pérez"])
    phone: str = Field(pattern=r"^3\d{9}$", description="Celular colombiano de 10 dígitos", examples=["3001234567"])
    sku: Optional[str] = Field(None, min_length=1, description="Obligatorio en regular; en tasting no se usa", examples=["V60"])
    cups: int = Field(strict=True, ge=1, description="Tazas (regular) o cupos (tasting): entero de 1 en adelante", examples=[2])

    @model_validator(mode="after")
    def sku_only_for_regular(self):
        if self.kind == "regular" and not self.sku:
            raise ValueError("sku es obligatorio para una reserva regular")
        if self.kind == "tasting":
            self.sku = None  # la cata no es una preparación de la carta
        return self


class ReservationPatch(BaseModel):
    """Cambiar las tazas de una reserva. Solo se puede cambiar `cups`: cualquier otro campo da 422."""

    model_config = ConfigDict(extra="forbid")
    cups: int = Field(strict=True, ge=1, description="La nueva cantidad (no la diferencia)", examples=[1])


class ReservationOut(BaseModel):
    """Una reserva guardada."""

    id: str = Field(
        description="Identificador de la reserva: se usa para verla, cambiarla o cancelarla", examples=["6760a1b2c3d4e5f6a7b8c9d0"]
    )
    kind: Kind = Field("regular", description="regular = tazas · tasting = cupo en la cata", examples=["regular"])
    name: str = Field(description="Nombre de quien recoge", examples=["Laura Pérez"])
    phone: str = Field(description="Celular de quien reservó", examples=["3001234567"])
    sku: Optional[str] = Field(None, description="La preparación (vacío en la cata)", examples=["V60"])
    cups: int = Field(description="Tazas o cupos reservados", examples=[2])
    owner: Optional[str] = Field(None, description="Correo de la cuenta que reservó (E8)", examples=["laura@ejemplo.co"])


# ── cata ───────────────────────────────────────────────────────────────────


class TastingOut(BaseModel):
    """Los cupos de la cata del sábado. Público: no muestra quién reservó."""

    seats: int = Field(description="Cupos en total", examples=[8])
    taken: int = Field(description="Cupos ya apartados", examples=[3])
    left: int = Field(description="Cupos libres", examples=[5])
    price: int = Field(description="Precio por persona, en pesos colombianos", examples=[45000])
    max_per_person: int = Field(description="Cupos que puede apartar cada celular", examples=[1])


# ── errores ────────────────────────────────────────────────────────────────


class ErrorOut(BaseModel):
    """Respuesta de error de la API (401, 403, 404, 409): un mensaje para mostrarle a la persona."""

    detail: str = Field(description="Qué pasó, en español", examples=["Máximo 2 tazas por persona al día"])
