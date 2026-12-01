"""Reservas de salas en un coworking de Laureles: tres formas de guardar la misma reserva.
Un almacén simulado cuenta cuántas lecturas hace y cuántos documentos modifica.
Sala 3 (Sala Alpujarra) tiene 40 reservas.
"""


class Store:
    def __init__(self):
        self.data = {"rooms": [], "bookings": []}
        self.reads = 0
        self.docs_written = 0

    def insert(self, collection, doc):
        self.data[collection].append(doc)

    def _get(self, doc, path):
        for key in path.split("."):
            doc = doc[key]
        return doc

    def find_one(self, collection, path, value):
        self.reads += 1
        return next(
            (d for d in self.data[collection] if self._get(d, path) == value), None
        )

    def update_many(self, collection, path, value, changes):
        """Cambia los campos de `changes` en todos los documentos donde `path` vale `value`. Devuelve cuántos tocó."""
        touched = 0
        for doc in self.data[collection]:
            if self._get(doc, path) == value:
                for field, new in changes.items():
                    target = doc
                    *parents, last = field.split(".")
                    for key in parents:
                        target = target[key]
                    target[last] = new
                touched += 1
        self.docs_written += touched
        return touched

    def reset_counters(self):
        self.reads = 0
        self.docs_written = 0


MEMBERS = [
    "Valentina Ríos",
    "Camilo Posada",
    "Daniela Ospina",
    "Sebastián Giraldo",
    "Laura Mejía",
]
ROOM = {
    "id": 3,
    "name": "Sala Alpujarra",
    "floor": 2,
    "capacity": 6,
    "hourly_price": 45000,
}


def build(variant):
    store = Store()
    store.insert("rooms", dict(ROOM))
    for i in range(40):
        booking = {
            "id": i,
            "member": MEMBERS[i % 5],
            "date": f"2026-12-{1 + i % 28:02d}",
            "slot": "10:00-11:00",
            "price_paid": 45000,
        }  # foto histórica: lo que pagó ese día
        if variant == "A":  # embebida: la sala completa dentro de la reserva
            booking["room"] = {
                "id": 3,
                "name": ROOM["name"],
                "floor": ROOM["floor"],
                "capacity": ROOM["capacity"],
            }
        elif variant == "B":  # referencia: solo el id de la sala
            booking["room_id"] = 3
        else:  # C: referencia más una copia del nombre, que es lo que muestra la lista
            booking["room_id"] = 3
            booking["room_name"] = ROOM["name"]
        store.insert("bookings", booking)
    return store


# --- Lectura: mostrar la reserva 7 con el nombre de su sala ---
def read_A(store):
    return store.find_one("bookings", "id", 7)


def read_B(store):
    booking = store.find_one("bookings", "id", 7)
    room = store.find_one("rooms", "id", booking["room_id"])
    return booking, room


# --- Cambio 1: la sala cambia de piso (2 -> 3) ---
def move_A(store):
    return store.update_many("bookings", "room.id", 3, {"room.floor": 3})


def move_B(store):
    return store.update_many("rooms", "id", 3, {"floor": 3})


# --- Cambio 2: la sala pasa a llamarse «Sala Pilarica» ---
def rename_A(store):
    return store.update_many("bookings", "room.id", 3, {"room.name": "Sala Pilarica"})


def rename_B(store):
    return store.update_many("rooms", "id", 3, {"name": "Sala Pilarica"})


def rename_C(store):
    # TU TURNO: la variante C guarda el nombre en la sala y también en cada reserva.
    # Esto solo renombra la sala. Completa la función para que ninguna reserva quede con el nombre viejo.
    rooms = store.update_many("rooms", "id", 3, {"name": "Sala Pilarica"})
    bookings = store.update_many(
        "bookings", "room_id", 3, {"room_name": "Sala Pilarica"}
    )
    return rooms + bookings


def measure(label, store, action):
    store.reset_counters()
    action(store)
    return label, store.reads, store.docs_written


rows = []
for variant, read, move, rename in (
    ("A", read_A, move_A, rename_A),
    ("B", read_B, move_B, rename_B),
    ("C", read_A, move_B, rename_C),
):
    s = build(variant)
    _, reads, _ = measure("lectura", s, read)
    moved = 0
    if move:
        _, _, moved = measure("piso", s, move)
    _, _, renamed = measure("nombre", s, rename)
    stale = sum(
        1
        for b in s.data["bookings"]
        if "room_name" in b and b["room_name"] != s.data["rooms"][0]["name"]
    )
    rows.append((variant, reads, moved, renamed, stale))

print(
    "variante | lecturas para mostrar la reserva | documentos al cambiar el piso | documentos al renombrar | reservas con nombre viejo"
)
for variant, reads, moved, renamed, stale in rows:
    print(
        f"   {variant}     |               {reads}                |             {moved}              |           {renamed}           |           {stale}"
    )
if rows[2][4]:
    print(
        f"\nFALTA: {rows[2][4]} reservas de la variante C quedaron con el nombre viejo. Completa rename_C."
    )
else:
    print("\nLa variante C quedó consistente.")


# 📝 MIS NOTAS (Encuentro 5 · La práctica: reservas del coworking · 30 nov 2026)
#
# ✅ Predicciones (y lo que salió):
#    1. ¿Qué variante necesita DOS lecturas para mostrar la reserva con su sala? → B
#       (solo guarda room_id: lee la reserva y luego va a buscar la sala).
#    2. ¿En cuál cambiar el piso modifica 40 documentos? → A
#       (el piso está copiado dentro de cada una de las 40 reservas).
#    3. En C, si SOLO renombras la sala, ¿qué nombre ve la reserva? → el VIEJO
#       ("Sala Alpujarra"): room_name es una copia y nadie la actualizó. Por eso
#       antes de completar rename_C salía "FALTA: 40 reservas ... nombre viejo".
#
# ✅ rename_C completado: dos update_many, uno en rooms y otro en bookings
#    (busca room_id == 3 y cambia room_name). Total: 1 + 40 = 41 documentos.
#
# ✅ Mi elección: VARIANTE C (referencia + copia del nombre).
#    Motivo: lo que más se hace es MOSTRAR la lista de reservas, y la lista solo
#    necesita el nombre → C la muestra con 1 lectura (como A). El piso y la
#    capacidad NO están copiados, así que remodelar cuesta 1 documento (como B).
#    El precio: renombrar toca 41 documentos y hay que ACORDARSE de actualizar la
#    copia. Lo acepto porque renombrar una sala pasa muy rara vez.
#    💰 price_paid queda como foto histórica en las tres variantes: lo que se
#       pagó ese día no cambia aunque la sala cambie de precio.
