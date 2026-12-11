from core.inventory.inventory_item import InventoryItem


class Inventory:

    def __init__(self, capacity):
        self._capacity = capacity
        self._items = []

    @property
    def capacity(self):
        return self._capacity

    @property
    def items(self):
        return self._items

    @property
    def used_slots(self):
        return len(self._items)

    @property
    def available_slots(self):
        return self._capacity - self.used_slots