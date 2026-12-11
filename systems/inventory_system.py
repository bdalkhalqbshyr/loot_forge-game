from core.inventory.inventory_item import InventoryItem
from data_structures.custom_array import CustomArray


class InventorySystem:
    """Main inventory system for the player (Inventory Grid), built on the core classes."""

    RARITY_ORDER = {
        "common": 1,
        "uncommon": 2,
        "rare": 3,
        "epic": 4,
        "legendary": 5,
    }

    def __init__(self, capacity: int = 20, columns: int = 5):
        if not isinstance(columns, int) or columns < 1:
            raise ValueError("Inventory columns must be positive.")
        self.slots = CustomArray(capacity)
        self.columns = columns  # number of columns in the grid
        self._next_id = 1

    # ==================== Core properties ====================

    @property
    def capacity(self) -> int:
        return self.slots.capacity

    @property
    def rows(self) -> int:
        """Number of rows in the grid."""
        return (self.capacity + self.columns - 1) // self.columns

    @property
    def used_slots(self) -> int:
        """Number of occupied slots (counted directly, not via len)."""
        count = 0
        for i in range(self.capacity):
            if self.slots[i] is not None:
                count += 1
        return count

    @property
    def available_slots(self) -> int:
        return self.capacity - self.used_slots

    @property
    def items(self) -> list:
        """List of occupied slots only."""
        return [
            self.slots[i] for i in range(self.capacity) if self.slots[i] is not None
        ]

    @property
    def total_weight(self) -> float:
        weight = 0.0
        for inv_item in self.items:
            weight += getattr(inv_item.item, "weight", 0) * inv_item.quantity
        return weight

    def is_full(self) -> bool:
        return self.used_slots >= self.capacity

    def _is_valid_slot(self, slot_index: int) -> bool:
        return type(slot_index) is int and 0 <= slot_index < self.capacity

    # ==================== Grid (rows and columns) ====================

    def position_to_slot(self, row: int, col: int) -> int:
        """Convert (row, col) to a slot index. Returns -1 if outside the grid."""
        if not (0 <= row < self.rows and 0 <= col < self.columns):
            return -1
        index = row * self.columns + col
        return index if index < self.capacity else -1

    def slot_to_position(self, slot_index: int):
        """Convert a slot index to (row, col)."""
        if not self._is_valid_slot(slot_index):
            return None
        return slot_index // self.columns, slot_index % self.columns

    def get_slot_by_position(self, row: int, col: int):
        index = self.position_to_slot(row, col)
        return None if index == -1 else self.slots[index]

    # ==================== Query and search ====================

    def get_slot(self, slot_index: int):
        if not self._is_valid_slot(slot_index):
            return None
        return self.slots[slot_index]

    def get_item_quantity(self, item_id: int) -> int:
        total = 0
        for i in range(self.capacity):
            inv_item = self.slots[i]
            if inv_item is not None and inv_item.item.item_id == item_id:
                total += inv_item.quantity
        return total

    def search_by_name(self, name: str) -> list:
        results = []
        for i in range(self.capacity):
            inv_item = self.slots[i]
            if inv_item is not None and name.lower() in inv_item.item.name.lower():
                results.append(inv_item)
        return results

    def search_by_id(self, item_id: int) -> list:
        results = []
        for i in range(self.capacity):
            inv_item = self.slots[i]
            if inv_item is not None and inv_item.item.item_id == item_id:
                results.append(inv_item)
        return results

    def filter_by_category(self, category: str) -> list:
        results = []
        for i in range(self.capacity):
            inv_item = self.slots[i]
            if (
                inv_item is not None
                and str(getattr(inv_item.item, "item_type", "")).lower()
                == category.lower()
            ):
                results.append(inv_item)
        return results

    # ==================== Add and remove ====================

    def add_item(self, item, quantity: int = 1) -> bool:
        """Add an item with stacking. Rejects the whole add if there is not enough space."""
        if type(quantity) is not int or quantity <= 0:
            return False

        is_stackable = getattr(item, "is_stackable", False)
        max_stack = getattr(item, "max_stack", 1) if is_stackable else 1

        if not self.can_add_item(item, quantity):
            return False

        # 1. stack into existing slots of the same item
        if is_stackable:
            for i in range(self.capacity):
                inv_item = self.slots[i]
                if inv_item is not None and inv_item.item.item_id == item.item_id:
                    space_left = max_stack - inv_item.quantity
                    if space_left > 0:
                        added = min(quantity, space_left)
                        inv_item.quantity += added
                        quantity -= added
                        if quantity == 0:
                            return True

        # 2. put the remainder into empty slots
        for index, slot in enumerate(self.slots):
            if slot is None:
                added = min(quantity, max_stack)
                self.slots[index] = InventoryItem(self._next_id, item, index, added)
                self._next_id += 1
                quantity -= added
                if quantity == 0:
                    break
        return True

    def snapshot(self):
        """Copy slot identities and quantities in O(capacity) for atomic operations."""
        return self._next_id, tuple(
            (slot.inventory_item_id, slot.item, slot.quantity) if slot else None
            for slot in self.slots
        )

    def restore(self, snapshot):
        """Restore a snapshot without sharing mutable stack records."""
        self._next_id, slots = snapshot
        self.slots = CustomArray(len(slots))
        for index, entry in enumerate(slots):
            if entry is not None:
                identity, item, quantity = entry
                self.slots[index] = InventoryItem(identity, item, index, quantity)

    def remove_item(self, slot_index: int, quantity: int = 1) -> bool:
        """Remove a quantity from a specific slot."""
        if not self._is_valid_slot(slot_index):
            return False
        inv_item = self.slots[slot_index]
        if inv_item is None or type(quantity) is not int or quantity <= 0 or inv_item.quantity < quantity:
            return False

        inv_item.quantity -= quantity
        if inv_item.quantity == 0:
            self.slots[slot_index] = None
        return True

    def remove_item_by_id(self, item_id: int, quantity: int = 1) -> bool:
        """Remove a quantity of an item by ID (for crafting and selling)."""
        if type(quantity) is not int or quantity <= 0 or self.get_item_quantity(item_id) < quantity:
            return False

        for i in range(self.capacity):
            inv_item = self.slots[i]
            if inv_item is not None and inv_item.item.item_id == item_id:
                removed = min(quantity, inv_item.quantity)
                inv_item.quantity -= removed
                quantity -= removed
                if inv_item.quantity == 0:
                    self.slots[i] = None
                if quantity == 0:
                    return True
        return True

    # ==================== Move, swap, stack and sort ====================

    def move_item(self, from_slot: int, to_slot: int) -> bool:
        """Move an item to an empty slot, or merge it if the target holds the same stackable item."""
        if from_slot == to_slot:
            return False
        if not (self._is_valid_slot(from_slot) and self._is_valid_slot(to_slot)):
            return False

        source = self.slots[from_slot]
        target = self.slots[to_slot]
        if source is None:
            return False

        # target is empty -> plain move
        if target is None:
            source.slot_index = to_slot
            self.slots[to_slot] = source
            self.slots[from_slot] = None
            return True

        # target holds the same stackable item -> merge
        if self._can_stack(source, target):
            max_stack = getattr(target.item, "max_stack", 1)
            moved = min(max_stack - target.quantity, source.quantity)
            target.quantity += moved
            source.quantity -= moved
            if source.quantity == 0:
                self.slots[from_slot] = None
            return True

        return False  # slot holds a different item -> use swap_items

    def swap_items(self, slot_1: int, slot_2: int) -> bool:
        """Swap the contents of two slots (at least one must hold an item)."""
        if slot_1 == slot_2:
            return False
        if not (self._is_valid_slot(slot_1) and self._is_valid_slot(slot_2)):
            return False

        item_1 = self.slots[slot_1]
        item_2 = self.slots[slot_2]
        if item_1 is None and item_2 is None:
            return False

        if item_1 is not None:
            item_1.slot_index = slot_2
        if item_2 is not None:
            item_2.slot_index = slot_1

        self.slots[slot_1] = item_2
        self.slots[slot_2] = item_1
        return True

    @staticmethod
    def _can_stack(a, b) -> bool:
        return (
            a.item.item_id == b.item.item_id
            and getattr(a.item, "is_stackable", False)
            and b.quantity < getattr(b.item, "max_stack", 1)
        )

    def stack_all(self):
        """Merge all partial stacks of the same item (Stack Similar Items)."""
        for i in range(self.capacity):
            a = self.slots[i]
            if a is None or not getattr(a.item, "is_stackable", False):
                continue
            max_stack = getattr(a.item, "max_stack", 1)
            for j in range(i + 1, self.capacity):
                if a.quantity >= max_stack:
                    break
                b = self.slots[j]
                if b is not None and b.item.item_id == a.item.item_id:
                    moved = min(max_stack - a.quantity, b.quantity)
                    a.quantity += moved
                    b.quantity -= moved
                    if b.quantity == 0:
                        self.slots[j] = None

    def sort_items(self, by: str = "price", reverse: bool = False):
        """Sort items (price / weight / rarity / name) using Selection Sort."""
        occupied = self.items
        n = len(occupied)

        def get_sort_value(inv_item):
            if by == "rarity":
                rarity_str = str(getattr(inv_item.item, "rarity", "")).lower()
                return self.RARITY_ORDER.get(rarity_str, 0)
            value = getattr(inv_item.item, by, 0)
            return value.lower() if isinstance(value, str) else value

        for i in range(n):
            target_idx = i
            for j in range(i + 1, n):
                val_j = get_sort_value(occupied[j])
                val_target = get_sort_value(occupied[target_idx])
                if (val_j > val_target) if reverse else (val_j < val_target):
                    target_idx = j
            occupied[i], occupied[target_idx] = occupied[target_idx], occupied[i]

        for i in range(self.capacity):
            if i < n:
                occupied[i].slot_index = i
                self.slots[i] = occupied[i]
            else:
                self.slots[i] = None

    def expand_capacity(self, new_capacity: int) -> bool:
        """Increase the inventory capacity (shrinking is not allowed)."""
        if new_capacity <= self.capacity:
            return False
        self.slots.resize(new_capacity)
        return True

    # ==================== Extra helpers ====================

    def has_item(self, item_id: int, quantity: int = 1) -> bool:
        """Does the player have enough of this item? (for crafting and selling)"""
        return type(quantity) is int and quantity > 0 and self.get_item_quantity(item_id) >= quantity

    def can_add_item(self, item, quantity: int = 1) -> bool:
        """Check whether an add would succeed without modifying anything."""
        if type(quantity) is not int or quantity <= 0:
            return False
        is_stackable = getattr(item, "is_stackable", False)
        max_stack = getattr(item, "max_stack", 1) if is_stackable else 1
        space = self.available_slots * max_stack
        if is_stackable:
            for i in range(self.capacity):
                inv_item = self.slots[i]
                if inv_item is not None and inv_item.item.item_id == item.item_id:
                    space += max(0, max_stack - inv_item.quantity)
        return space >= quantity

    def clear(self):
        """Empty the whole inventory."""
        for i in range(self.capacity):
            self.slots[i] = None

    def __str__(self) -> str:
        return (
            f"Inventory({self.used_slots}/{self.capacity} slots, "
            f"weight={self.total_weight})"
        )
