"""Crafting and recipe dependencies built on the shared inventory contract."""

from data_structures.graph import Graph
from data_structures.hash_table import HashTable
from data_structures.queue import Queue
from systems.errors import GameError


class CraftingSystem:
    """Index recipes by output and keep ingredient-to-product edges in a graph."""

    def __init__(self, recipes=()):
        self.recipes = HashTable()
        self.graph = Graph()
        self.craft_queue = Queue()
        for recipe in recipes:
            self.add_recipe(recipe)

    def add_recipe(self, recipe):
        """Replace a recipe only if the resulting graph has no cycle."""
        item_id = recipe.result_item.item_id
        if recipe.result_quantity < 1 or not recipe.materials:
            raise GameError("A recipe needs materials and a positive output quantity.")
        ids = {part.required_material.item_id for part in recipe.materials}
        if item_id in ids or len(ids) != len(recipe.materials) or any(
            part.required_quantity < 1 for part in recipe.materials
        ):
            raise GameError("Invalid recipe materials.")
        candidate = Graph()
        for known in (*self.all_recipes(), recipe):
            product = known.result_item.item_id
            if product == item_id and known is not recipe:
                continue
            for material in known.materials:
                candidate.add_edge(material.required_material.item_id, product, material.required_quantity)
        if candidate.has_cycle():
            raise GameError("This recipe creates a circular dependency.")
        self.graph = candidate
        self.recipes.insert(item_id, recipe)

    def all_recipes(self):
        return sorted(self.recipes.values(), key=lambda recipe: recipe.recipe_id)

    def get_recipe(self, item_id):
        return self.recipes.search(item_id)

    def _require_recipe(self, item_id, times=1):
        recipe = self.get_recipe(item_id)
        if recipe is None:
            raise GameError("No recipe is known for this item.")
        if type(times) is not int or times < 1:
            raise GameError("Enter a positive crafting quantity.")
        return recipe

    def missing_materials(self, item_id, inventory, times=1):
        recipe = self._require_recipe(item_id, times)
        missing = []
        for part in recipe.materials:
            material = part.required_material
            shortfall = part.required_quantity * times - inventory.get_item_quantity(material.item_id)
            if shortfall > 0:
                missing.append((material, shortfall))
        return tuple(missing)

    def can_craft(self, item_id, inventory, times=1):
        return not self.missing_materials(item_id, inventory, times)

    def craft(self, item_id, inventory, times=1):
        """Craft in O(materials × slots), preserving exact slots on failure."""
        recipe = self._require_recipe(item_id, times)
        missing = self.missing_materials(item_id, inventory, times)
        if missing:
            materials = ", ".join(f"{count} × {item.name}" for item, count in missing)
            raise GameError(f"Missing materials: {materials}.")
        before = inventory.snapshot()
        try:
            for part in recipe.materials:
                if not inventory.remove_item_by_id(part.required_material.item_id, part.required_quantity * times):
                    raise GameError("The required materials are unavailable.")
            produced = recipe.result_quantity * times
            if not inventory.add_item(recipe.result_item, produced):
                raise GameError("Your pack has no room for the crafted items.")
        except Exception:
            inventory.restore(before)
            raise
        return produced

    def enqueue_craft(self, item_id, times=1):
        self._require_recipe(item_id, times)
        self.craft_queue.enqueue((item_id, times))

    def process_next(self, inventory):
        if not self.craft_queue:
            return None
        item_id, times = self.craft_queue.peek()
        result = self.craft(item_id, inventory, times)
        self.craft_queue.dequeue()
        return result

    def crafting_order(self, item_id):
        self._require_recipe(item_id)
        needed = (item_id, *self.graph.ancestors(item_id))
        return tuple(item for item in self.graph.topological_sort(needed) if item in self.recipes)

    def raw_materials(self, item_id, quantity=1):
        """Aggregate shared intermediate demand before rounding batch sizes."""
        self._require_recipe(item_id, quantity)
        needed = (item_id, *self.graph.ancestors(item_id))
        demand = HashTable()
        demand.insert(item_id, quantity)
        raw = []
        for current in reversed(self.graph.topological_sort(needed)):
            count = demand.search(current)
            recipe = self.get_recipe(current)
            if recipe is None:
                raw.append((current, count))
                continue
            runs = (count + recipe.result_quantity - 1) // recipe.result_quantity
            for material in recipe.materials:
                key = material.required_material.item_id
                demand.insert(key, demand.search(key, 0) + runs * material.required_quantity)
        return tuple(raw)
