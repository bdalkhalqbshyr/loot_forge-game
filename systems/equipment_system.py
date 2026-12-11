"""Equip and compare gear using exact slot compatibility."""

from core.character.character_state import CharacterState
from core.items.item_status import ItemStatus
from data_structures.hash_table import HashTable
from systems.errors import GameError


class EquipmentSystem:
    """Keep at most one item per equipment slot, with no shared pack records."""

    def __init__(self, slots, equipment=()):
        self.slots = tuple(slots)
        self.restore(equipment)

    def restore(self, equipment):
        self._items = HashTable()
        for slot, item in equipment:
            if slot not in self.slots or item.equipment_slot != slot:
                raise GameError(f"{item.name} does not fit the {slot} slot.")
            self._items.insert(slot, item)

    def snapshot(self):
        return tuple((slot, self._items.search(slot)) for slot in self.slots if slot in self._items)

    def get(self, slot):
        return self._items.search(slot)

    def totals(self, character, replacement=None, slot=None):
        """Calculate all totals in O(equipment slots)."""
        additions = [
            item.status or ItemStatus(0, 0, 0)
            for key in self.slots
            if (item := replacement if key == slot else self.get(key)) is not None
        ]
        return CharacterState(
            character.base_health + sum(status.health_bonus for status in additions),
            character.base_attack + sum(status.attack_bonus for status in additions),
            character.base_defense + sum(status.defense_bonus for status in additions),
            round(character.base_speed + sum(status.speed_bonus for status in additions), 2),
            round(min(100, character.base_critical_chance
                      + sum(status.critical_chance_bonus for status in additions)), 2),
        )

    def preview(self, character, item, slot=None):
        slot = self._check(item, slot)
        current = self.totals(character)
        projected = self.totals(character, item, slot)
        return self.get(slot), projected, projected.delta(current)

    def _check(self, item, slot=None):
        slot = item.equipment_slot if slot is None else slot
        if slot is None or slot not in self.slots or item.equipment_slot != slot:
            raise GameError(f"{item.name} cannot be equipped in that slot.")
        return slot

    def equip(self, inventory, pack_slot, slot=None):
        entry = inventory.get_slot(pack_slot)
        if entry is None:
            raise GameError("Select a piece of gear in your pack.")
        slot = self._check(entry.item, slot)
        previous = self.get(slot)
        before = inventory.snapshot()
        if not inventory.remove_item(pack_slot):
            raise GameError("This gear could not be moved.")
        if previous is not None and not inventory.add_item(previous):
            inventory.restore(before)
            raise GameError("Your pack has no room for the replaced gear.")
        self._items.insert(slot, entry.item)
        return entry.item

    def unequip(self, inventory, slot):
        item = self.get(slot)
        if item is None:
            raise GameError("This equipment slot is empty.")
        if not inventory.add_item(item):
            raise GameError("Your pack has no room for this gear.")
        self._items.delete(slot)
        return item
