import os
import sys
import uuid
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from bookings_repo import BookingRepository, InvalidId, ObjectId  # noqa: E402

BOOKING = {"room_id": 3, "member": "Valentina Ríos", "date": "2026-12-04", "slot": "10:00-11:00"}


@pytest.fixture
def repo():
    uri = os.environ.get("MONGO_URI")
    if not uri:  # sin MongoDB: doble en memoria (no prueba persistencia)
        from fake_mongo import Collection
        yield BookingRepository(Collection())
        return
    from pymongo import MongoClient
    from pymongo.errors import PyMongoError
    client = MongoClient(uri, serverSelectionTimeoutMS=2000)
    try:
        client.admin.command("ping")
    except PyMongoError as exc:
        client.close()
        pytest.skip(f"MongoDB no responde en MONGO_URI ({type(exc).__name__})")
    name = f"test_{uuid.uuid4().hex[:12]}"  # base propia de esta prueba: solo se borra esa
    try:
        yield BookingRepository(client[name]["bookings"])
    finally:
        client.drop_database(name)
        client.close()


def test_create_then_get(repo):
    booking_id = str(repo.create(BOOKING).inserted_id)
    stored = repo.get(booking_id)
    assert stored["room_id"] == 3
    assert stored["slot"] == "10:00-11:00"


def test_get_unknown_id_is_none(repo):
    assert repo.get(str(ObjectId())) is None


def test_get_malformed_id_raises(repo):
    with pytest.raises(InvalidId):
        repo.get("abc123")


def test_set_slot_changes_the_stored_value(repo):
    booking_id = str(repo.create(BOOKING).inserted_id)
    result = repo.set_slot(booking_id, "14:00-15:00")
    assert (result.matched_count, result.modified_count) == (1, 1)
    assert repo.get(booking_id)["slot"] == "14:00-15:00"


def test_set_slot_with_same_value_modifies_nothing(repo):
    booking_id = str(repo.create(BOOKING).inserted_id)
    result = repo.set_slot(booking_id, "10:00-11:00")
    assert (result.matched_count, result.modified_count) == (1, 0)


def test_set_slot_unknown_id_matches_nothing(repo):
    result = repo.set_slot(str(ObjectId()), "14:00-15:00")
    assert result.matched_count == 0


def test_cancel_deletes_once(repo):
    booking_id = str(repo.create(BOOKING).inserted_id)
    assert repo.cancel(booking_id).deleted_count == 1
    assert repo.get(booking_id) is None
    assert repo.cancel(booking_id).deleted_count == 0
