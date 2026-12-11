from core.items.item import Item


class InventoryItem:

    def __init__(self, inventory_item_id, item, slot_index, quantity):

        self.inventory_item_id = inventory_item_id
        self.item = item
        self.slot_index = slot_index
        self.quantity = quantity