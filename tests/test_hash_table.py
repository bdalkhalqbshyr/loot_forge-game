import pytest
from data_structures.hash_table import HashTable


class Collider:
    """Every instance hashes to the same bucket, to force collisions."""

    def __init__(self, v):
        self.v = v

    def __hash__(self):
        return 1

    def __eq__(self, other):
        return isinstance(other, Collider) and self.v == other.v


def test_insert_and_search():
    ht = HashTable()
    ht.insert("sword", 100)
    assert ht.search("sword") == 100
    assert len(ht) == 1


def test_insert_existing_key_updates_value():
    ht = HashTable()
    ht.insert("sword", 100)
    ht.insert("sword", 150)
    assert ht.search("sword") == 150
    assert len(ht) == 1


def test_search_missing_key_returns_default():
    ht = HashTable()
    assert ht.search("nope") is None
    assert ht.search("nope", 0) == 0


def test_len_and_contains_with_none_value():
    ht = HashTable()
    ht.insert("a", None)
    assert len(ht) == 1
    assert "a" in ht          # key exists even though value is None
    assert "b" not in ht


def test_delete_existing_and_missing():
    ht = HashTable()
    ht.insert("a", 1)
    assert ht.delete("a") is True
    assert ht.search("a") is None
    assert ht.delete("a") is False
    assert ht.is_empty()


def test_is_empty():
    ht = HashTable()
    assert ht.is_empty()
    ht.insert("a", 1)
    assert not ht.is_empty()


def test_invalid_capacity_raises():
    with pytest.raises(ValueError):
        HashTable(capacity=0)


def test_collision_handling():
    ht = HashTable()
    a, b, c = Collider("a"), Collider("b"), Collider("c")
    ht.insert(a, 1)
    ht.insert(b, 2)
    ht.insert(c, 3)
    assert ht.search(a) == 1
    assert ht.search(b) == 2
    assert ht.search(c) == 3
    ht.delete(b)
    assert ht.search(b) is None
    assert ht.search(a) == 1


def test_resize_keeps_all_items():
    ht = HashTable(capacity=4)
    for i in range(1000):
        ht.insert(i, i * 2)
    assert len(ht) == 1000
    assert ht.capacity > 4
    assert all(ht.search(i) == i * 2 for i in range(1000))


def test_keys_and_values():
    ht = HashTable()
    ht.insert("x", 1)
    ht.insert("y", 2)
    assert sorted(ht.keys()) == ["x", "y"]
    assert sorted(ht.values()) == [1, 2]