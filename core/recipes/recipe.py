from core.inventory.inventory import Inventory
from core.items.item import Item
from core.recipes.recipe_material import RecipeMaterial


class Recipe:

    def __init__(
        self,
        recipe_id: int,
        result_item: Item,
        result_quantity: int,
        crafting_time: float,
        materials: list[RecipeMaterial] | None = None,
    ):
        self._recipe_id = recipe_id
        self._result_item = result_item
        self._result_quantity = result_quantity
        self._crafting_time = crafting_time
        self._materials: tuple[RecipeMaterial, ...] = (
            tuple(materials) if materials else ()
        )

    @property
    def recipe_id(self) -> int:
        return self._recipe_id

    @property
    def result_item(self) -> Item:
        return self._result_item

    @property
    def result_quantity(self) -> int:
        return self._result_quantity

    @property
    def crafting_time(self) -> float:
        return self._crafting_time

    @property
    def materials(self) -> tuple[RecipeMaterial, ...]:
        return self._materials

   