from core.items.item import Item
from core.items.item_status import ItemStatus
from systems.inventory_system import InventorySystem


def make_items():
    sword_status = ItemStatus(attack_bonus=15, defense_bonus=0, health_bonus=0)
    sword = Item(1, "Iron Sword", 100, 5, False, 1, "Weapon", "Common", sword_status)
    potion = Item(2, "Health Potion", 25, 1, True, 5, "Consumable", "Common", None)
    shield = Item(3, "Dragon Shield", 850, 8, False, 1, "Armor", "Epic", None)
    bow = Item(4, "Wooden Bow", 50, 3, False, 1, "Weapon", "Rare", None)
    return sword, potion, shield, bow


def test_add_stack_weight():
    sword, potion, _, _ = make_items()
    inv = InventorySystem(capacity=3)
    assert inv.add_item(sword, 1) is True
    assert inv.add_item(potion, 3) is True
    assert inv.add_item(potion, 2) is True
    assert inv.slots[1].quantity == 5
    assert inv.slots[1].slot_index == 1
    assert inv.total_weight == 10.0


def test_add_splits_across_stacks():
    _, potion, _, _ = make_items()
    inv = InventorySystem(capacity=3)
    assert inv.add_item(potion, 12) is True  # 5 + 5 + 2
    assert inv.get_item_quantity(2) == 12
    assert inv.used_slots == 3


def test_add_rejected_when_not_enough_space():
    _, potion, _, _ = make_items()
    inv = InventorySystem(capacity=2)
    assert inv.add_item(potion, 11) is False  # max capacity is 10
    assert inv.used_slots == 0  # no partial add


def test_move_swap():
    sword, potion, _, _ = make_items()
    inv = InventorySystem(capacity=3)
    inv.add_item(sword, 1)
    inv.add_item(potion, 5)
    assert inv.move_item(0, 2) is True
    assert inv.slots[0] is None
    assert inv.slots[2].slot_index == 2
    assert inv.swap_items(1, 2) is True
    assert inv.slots[1].item.name == "Iron Sword"
    assert inv.slots[1].slot_index == 1
    assert inv.slots[2].slot_index == 2


def test_move_merges_stacks():
    _, potion, _, _ = make_items()
    inv = InventorySystem(capacity=3)
    inv.add_item(potion, 5)
    inv.add_item(potion, 2)
    inv.remove_item(0, 3)  # slot 0 = 2, slot 1 = 2
    assert inv.move_item(1, 0) is True
    assert inv.slots[0].quantity == 4
    assert inv.slots[1] is None


def test_stack_all():
    _, potion, _, _ = make_items()
    inv = InventorySystem(capacity=4)
    inv.add_item(potion, 5)
    inv.add_item(potion, 5)
    inv.remove_item(0, 3)
    inv.remove_item(1, 2)  # slot 0 = 2, slot 1 = 3
    inv.stack_all()
    assert inv.slots[0].quantity == 5
    assert inv.get_item_quantity(2) == 5
    assert inv.used_slots == 1


def test_search_filter_sort():
    sword, potion, shield, _ = make_items()
    inv = InventorySystem(capacity=3)
    inv.add_item(sword, 1)
    inv.add_item(potion, 5)
    assert len(inv.search_by_name("Sword")) == 1
    assert len(inv.search_by_id(2)) == 1
    assert len(inv.filter_by_category("Weapon")) == 1
    inv.sort_items(by="price", reverse=True)
    assert inv.slots[0].item.name == "Iron Sword"
    inv.add_item(shield, 1)
    inv.sort_items(by="rarity", reverse=True)
    assert inv.slots[0].item.name == "Dragon Shield"
    inv.sort_items(by="weight")
    assert inv.slots[0].item.name == "Health Potion"


def test_full_inventory():
    sword, potion, shield, bow = make_items()
    inv = InventorySystem(capacity=3)
    inv.add_item(sword, 1)
    inv.add_item(potion, 1)
    inv.add_item(shield, 1)
    assert inv.is_full() is True
    assert inv.add_item(bow, 1) is False
    assert inv.can_add_item(bow, 1) is False
    assert inv.can_add_item(potion, 1) is True  # there is room in the potion stack


def test_remove():
    sword, potion, _, _ = make_items()
    inv = InventorySystem(capacity=3)
    inv.add_item(sword, 1)
    inv.add_item(potion, 5)
    assert inv.remove_item_by_id(2, 3) is True
    assert inv.get_item_quantity(2) == 2
    assert inv.remove_item(0, 1) is True
    assert inv.slots[0] is None
    assert inv.remove_item(0, 1) is False  # empty slot
    assert inv.remove_item_by_id(2, 10) is False  # more than available
    assert inv.has_item(2, 2) is True


def test_invalid_indexes():
    inv = InventorySystem(capacity=3)
    assert inv.move_item(0, 99) is False
    assert inv.remove_item(-1) is False
    assert inv.swap_items(0, 99) is False
    assert inv.get_slot(99) is None


def test_grid_and_expand():
    sword, _, _, _ = make_items()
    inv = InventorySystem(capacity=6, columns=3)
    inv.add_item(sword, 1)
    assert inv.rows == 2
    assert inv.position_to_slot(1, 2) == 5
    assert inv.slot_to_position(4) == (1, 1)
    assert inv.get_slot_by_position(0, 0).item.name == "Iron Sword"
    assert inv.expand_capacity(8) is True
    assert inv.capacity == 8
    assert inv.expand_capacity(4) is False


def run_all():
    tests = [v for k, v in globals().items() if k.startswith("test_")]
    for t in tests:
        t()
        print(f"PASS  {t.__name__}")
    print(f"\nAll {len(tests)} tests passed!")


if __name__ == "__main__":
    run_all()
