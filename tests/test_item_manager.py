import pytest
from core.items.item import Item
from core.items.item_status import ItemStatus
from systems.item_service import ItemManager


def make_item(item_id, name, item_type, rarity, price=10):
    return Item(
        item_id=item_id,
        name=name,
        price=price,
        weight=1,
        is_stackable=False,
        max_stack=1,
        item_type=item_type,
        rarity=rarity,
        status=ItemStatus(0, 0, 0),
    )


@pytest.fixture
def items():
    return [
        make_item(1, "Iron Sword", "Weapon", "Common", price=100),
        make_item(2, "Dragon Shield", "Armor", "Epic", price=850),
        make_item(3, "Health Potion", "Consumable", "Common", price=25),
        make_item(4, "Phoenix Feather", "Material", "Legendary", price=2000),
        make_item(5, "iron sword", "Weapon", "Rare", price=300),
    ]


@pytest.fixture
def manager(items):
    return ItemManager(items)


# ---------- Construction ----------

def test_len_matches_initial_items(manager):
    assert len(manager) == 5


def test_empty_manager():
    mgr = ItemManager()
    assert len(mgr) == 0
    assert mgr.search_by_id(1) is None
    assert mgr.filter() == []
    assert mgr.classify_by_type() == {}


def test_duplicate_id_in_constructor_raises():
    with pytest.raises(ValueError):
        ItemManager([make_item(1, "A", "Weapon", "Common"),
                     make_item(1, "B", "Weapon", "Common")])


# ---------- Search by ID ----------

def test_search_by_id_returns_item(manager):
    assert manager.search_by_id(2).name == "Dragon Shield"


def test_search_by_id_missing_returns_none(manager):
    assert manager.search_by_id(99) is None


def test_search_by_id_returns_same_object(manager, items):
    assert manager.search_by_id(1) is items[0]


# ---------- Search by name ----------

def test_search_by_name_is_case_insensitive(manager):
    names = [i.item_id for i in manager.search_by_name("IRON SWORD")]
    assert sorted(names) == [1, 5]


def test_search_by_name_strips_whitespace(manager):
    assert len(manager.search_by_name("  Iron Sword  ")) == 2


def test_search_by_name_unknown_returns_empty_list(manager):
    assert manager.search_by_name("Unknown") == []


# ---------- Classification ----------

def test_classify_by_type_groups_correctly(manager):
    groups = manager.classify_by_type()
    assert sorted(i.item_id for i in groups["Weapon"]) == [1, 5]
    assert [i.item_id for i in groups["Armor"]] == [2]
    assert set(groups) == {"Weapon", "Armor", "Consumable", "Material"}


def test_classify_by_rarity_groups_correctly(manager):
    groups = manager.classify_by_rarity()
    assert sorted(i.item_id for i in groups["Common"]) == [1, 3]
    assert set(groups) == {"Common", "Epic", "Rare", "Legendary"}


def test_classify_returns_same_objects(manager, items):
    groups = manager.classify_by_type()
    assert groups["Armor"][0] is items[1]


# ---------- Filtering ----------

def test_filter_no_arguments_returns_all(manager):
    assert len(manager.filter()) == 5


def test_filter_by_type(manager):
    result = manager.filter(item_type="Weapon")
    assert sorted(i.item_id for i in result) == [1, 5]


def test_filter_by_rarity(manager):
    result = manager.filter(rarity="Common")
    assert sorted(i.item_id for i in result) == [1, 3]


def test_filter_by_type_and_rarity(manager):
    result = manager.filter(item_type="Weapon", rarity="Rare")
    assert [i.item_id for i in result] == [5]


def test_filter_no_match_returns_empty(manager):
    assert manager.filter(item_type="Material", rarity="Common") == []


def test_filter_unknown_type_returns_empty(manager):
    assert manager.filter(item_type="Spell") == []
    

def test_filter_by_rarity_only_uses_rarity_index(manager):
    result = manager.filter(rarity="Epic")
    assert [i.item_id for i in result] == [2]


def test_filter_unknown_rarity_returns_empty(manager):
    assert manager.filter(rarity="Mythic") == []


def test_filter_unknown_type_with_known_rarity_returns_empty(manager):
    assert manager.filter(item_type="Spell", rarity="Common") == []


def test_filter_after_remove_skips_emptied_bucket(manager):
    manager.remove_item(2)              # only Epic item
    assert manager.filter(rarity="Epic") == []


# ---------- Add ----------

def test_add_item_is_searchable_everywhere(manager):
    new = make_item(6, "Magic Crystal", "Material", "Rare")
    manager.add_item(new)
    assert len(manager) == 6
    assert manager.search_by_id(6) is new
    assert manager.search_by_name("magic crystal") == [new]
    assert new in manager.filter(item_type="Material", rarity="Rare")
    assert new in manager.classify_by_type()["Material"]


def test_add_duplicate_id_raises(manager):
    with pytest.raises(ValueError):
        manager.add_item(make_item(1, "Other", "Weapon", "Common"))
    assert len(manager) == 5


# ---------- Remove ----------

def test_remove_existing_item(manager):
    assert manager.remove_item(3) is True
    assert manager.search_by_id(3) is None
    assert len(manager) == 4


def test_remove_unknown_id_returns_false(manager):
    assert manager.remove_item(99) is False
    assert len(manager) == 5


def test_remove_updates_name_index(manager):
    manager.remove_item(5)
    assert [i.item_id for i in manager.search_by_name("iron sword")] == [1]


def test_remove_updates_type_and_rarity_filters(manager):
    manager.remove_item(5)
    assert [i.item_id for i in manager.filter(item_type="Weapon")] == [1]
    assert [i.item_id for i in manager.filter(rarity="Rare")] == []


def test_remove_last_item_of_type_hides_it_from_classification(manager):
    manager.remove_item(2)                     # only Armor item
    assert "Armor" not in manager.classify_by_type()
    assert "Epic" not in manager.classify_by_rarity()


def test_remove_then_readd_restores_item(manager, items):
    # Undo of a removal re-adds the same object
    manager.remove_item(1)
    manager.add_item(items[0])
    assert manager.search_by_id(1) is items[0]
    assert len(manager) == 5
    assert items[0] in manager.filter(item_type="Weapon")


def test_remove_all_items_leaves_manager_empty(items):
    mgr = ItemManager(items)
    for item in items:
        assert mgr.remove_item(item.item_id) is True
    assert len(mgr) == 0
    assert mgr.filter() == []
    assert mgr.classify_by_type() == {}
    assert mgr.search_by_name("iron sword") == []