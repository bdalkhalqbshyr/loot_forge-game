import pytest
from data_structures.linked_list import LinkedList


def test_append_keeps_order():
    ll = LinkedList()
    for x in [1, 2, 3]:
        ll.append(x)
    assert list(ll.iter()) == [1, 2, 3]
    assert len(ll) == 3


def test_prepend_adds_to_head():
    ll = LinkedList()
    ll.append(2)
    ll.prepend(1)
    assert list(ll.iter()) == [1, 2]


def test_insert_at_head_middle_tail():
    ll = LinkedList()
    ll.append(1)
    ll.append(3)
    ll.insert_at(2, 1)          # data first, then index
    ll.insert_at(0, 0)
    ll.insert_at(4, len(ll))
    assert list(ll.iter()) == [0, 1, 2, 3, 4]


def test_insert_at_invalid_index_raises():
    with pytest.raises(IndexError):
        LinkedList().insert_at("x", 2)


def test_get_returns_data_at_index():
    ll = LinkedList()
    ll.append("a")
    ll.append("b")
    assert ll.get(0) == "a"
    assert ll.get(1) == "b"


def test_get_invalid_index_raises():
    ll = LinkedList()
    ll.append("a")
    with pytest.raises(IndexError):
        ll.get(5)


def test_nodeat_returns_node():
    ll = LinkedList()
    ll.append("a")
    ll.append("b")
    assert ll.nodeat(1).data == "b"


def test_delete_by_value_head_middle_tail():
    ll = LinkedList()
    for x in [1, 2, 3, 4]:
        ll.append(x)
    assert ll.delete_by_value(1) is True     # head
    assert ll.delete_by_value(3) is True     # middle
    assert ll.delete_by_value(4) is True     # tail
    assert list(ll.iter()) == [2]
    assert len(ll) == 1


def test_delete_by_value_missing_returns_false():
    ll = LinkedList()
    ll.append(1)
    assert ll.delete_by_value(99) is False
    assert len(ll) == 1


def test_delete_by_value_on_empty_returns_false():
    assert LinkedList().delete_by_value(1) is False


def test_delete_at_head_middle_tail():
    ll = LinkedList()
    for x in [10, 20, 30]:
        ll.append(x)
    ll.delete_at(0)                          # head
    assert list(ll.iter()) == [20, 30]
    ll.delete_at(1)                          # tail
    assert list(ll.iter()) == [20]


def test_delete_at_invalid_index_raises():
    ll = LinkedList()
    ll.append(1)
    with pytest.raises(IndexError):
        ll.delete_at(5)


def test_search_returns_node_or_none():
    ll = LinkedList()
    ll.append("a")
    ll.append("b")
    assert ll.search("b").data == "b"
    assert ll.search("z") is None


def test_contains():
    ll = LinkedList()
    ll.append("a")
    assert ll.contains("a") is True
    assert ll.contains("z") is False


def test_is_empty_property():
    ll = LinkedList()
    assert ll.is_empty
    ll.append(1)
    assert not ll.is_empty