from core.inventory.inventory_item import InventoryItem


class CharacterEquipment:

    def __init__(
        self,
        equipment_id,
        inventory_item,
        slot_id,
        slot_name,
        allowed_type,
    ):
        self.equipment_id = equipment_id
        self.inventory_item = inventory_item
        self.slot_id = slot_id
        self.slot_name = slot_name
        self._allowed_type = allowed_type

    @property
    def allowed_type(self):
        return self._allowed_type