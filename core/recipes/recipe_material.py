from core.items.item import Item


class RecipeMaterial:

    def __init__(
        self,
        material_id: int,
        required_material: Item,
        required_quantity: int,
    ):
        self._material_id = material_id
        self._required_material = required_material
        self._required_quantity = required_quantity

    @property
    def material_id(self) -> int:
        return self._material_id

    @property
    def required_material(self) -> Item:
        return self._required_material

    @property
    def required_quantity(self) -> int:
        return self._required_quantity