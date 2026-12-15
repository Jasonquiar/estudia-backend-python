"""Registrar y autenticar usuarios. La clave entra por aquí y sale como hash: no se guarda ni se devuelve."""
# 📝 Resumen: login. La clave se compara con su hash; nunca se guarda ni se devuelve. Vuelta 1: authenticate_user.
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
    # ✅ V1 resuelta · ANTES: return None (nadie podía iniciar sesión)
    user = users.get_by_email(email)  # {email, password_hash, role} o None
    if user is None:
        verify_password(password, _DUMMY_HASH)  # gasta el mismo tiempo: no se nota que el correo no existe
        return None
    if not verify_password(password, user["password_hash"]):  # clave mala → misma respuesta
        return None
    return user  # correo y clave correctos
