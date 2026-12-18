"""Unit test tầng dữ liệu SQLite."""
import numpy as np
import pytest
import sqlite3

from app.db import Database


@pytest.fixture
def db():
    return Database(":memory:")


def test_crud_employee(db):
    e = db.create_employee({"code": "NV9", "name": "Test", "department": "IT"})
    assert e["id"] == 1 and e["faces"] == 0 and e["active"] == 1
    assert db.update_employee(1, {"name": "Đổi tên", "code": None})["name"] == "Đổi tên"
    assert db.list_employees("IT")[0]["code"] == "NV9"
    assert db.delete_employee(1) and db.get_employee(1) is None


def test_unique_code(db):
    db.create_employee({"code": "X", "name": "a"})
    with pytest.raises(sqlite3.IntegrityError):
        db.create_employee({"code": "X", "name": "b"})


def test_embeddings_roundtrip_and_cascade(db):
    db.create_employee({"code": "A", "name": "a"})
    v = np.arange(128, dtype=np.float32)
    db.add_embedding(1, v)
    items = db.all_embeddings()
    assert items[0][0] == 1 and np.array_equal(items[0][1], v)
    db.delete_employee(1)
    assert db.all_embeddings() == []


def test_inactive_employee_excluded_from_matching(db):
    db.create_employee({"code": "A", "name": "a"})
    db.add_embedding(1, np.ones(128, dtype=np.float32))
    db.update_employee(1, {"active": 0})
    assert db.all_embeddings() == []


def test_device_touch_counts_frames(db):
    db.touch_device("cam1"); db.touch_device("cam1")
    assert db.list_devices()[0]["frames"] == 2
