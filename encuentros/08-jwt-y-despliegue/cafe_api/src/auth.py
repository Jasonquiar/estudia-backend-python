"""Registrar y autenticar usuarios. La clave entra por aquí y sale como hash: no se guarda ni se devuelve."""
from security import hash_password, verify_password  # noqa: F401

ROLES = ("barista", "customer")
# hash de una clave cualquiera: se verifica contra él cuando el correo no existe, para que ambas respuestas tarden parecido
_DUMMY_HASH = hash_password("clave-que-nadie-usa")


def register_user(users, email, password, role="customer"):
    if role not in ROLES:
        raise ValueError(f"Rol desconocido: {role}")
    users.create(email, hash_password(password), role)


def authenticate_user(users, email, password):
    """Devuelve el usuario si el correo existe y la clave coincide con su hash; si no, None (sin decir cuál falló)."""
    # TODO (vuelta 1): busca al usuario por correo con users.get_by_email.
    #   Si no existe, o la clave no coincide con su password_hash, devuelve None (la misma respuesta en ambos casos).
    #   Si coincide, devuelve el usuario. Usa verify_password; _DUMMY_HASH sirve para que ambos caminos tarden parecido.
    return None
