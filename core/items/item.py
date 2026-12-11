from core.items.item_status import ItemStatus


class Item:

    def __init__(
        self,
        item_id,
        name,
        price,
        weight,
        is_stackable,
        max_stack,
        item_type,
        rarity,
        status,
        equipment_slot=None,
        description="",
        image_path="",
    ):
        self.item_id = item_id
        self.name = name
        self.price = price
        self.weight = weight
        self.is_stackable = is_stackable
        self.max_stack = max_stack
        self.item_type = item_type
        self.rarity = rarity
        self.status = status
        self.equipment_slot = equipment_slot
        self.description = description
        self.image_path = image_path
