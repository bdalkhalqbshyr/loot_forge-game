"""LootForge entry point."""

import argparse


def integration_smoke():
    """Exercise the integrated equipment catalog, inventory and crafting path."""
    from core.items.item import Item
    from core.recipes.recipe import Recipe
    from core.recipes.recipe_material import RecipeMaterial
    from systems.crafting_system import CraftingSystem
    from systems.inventory_system import InventorySystem
    from systems.item_service import ItemManager

    ore = Item(1, "Ore", 10, 2, True, 20, "Material", "Common", None)
    ingot = Item(2, "Ingot", 30, 2, True, 20, "Material", "Uncommon", None)
    catalog = ItemManager((ore, ingot))
    pack = InventorySystem(1)
    pack.add_item(catalog.search_by_id(1), 2)
    smithy = CraftingSystem((Recipe(1, ingot, 1, 0, [RecipeMaterial(1, ore, 2)]),))
    assert smithy.craft(2, pack) == 1 and pack.get_item_quantity(2) == 1
    print("LootForge integration smoke passed.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true", help="Run the headless integration check.")
    parser.parse_args()
    integration_smoke()


if __name__ == "__main__":
    main()
