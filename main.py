"""LootForge entry point."""

import argparse


def integration_smoke():
    """Exercise purchase, equipment, save, and reload in a temporary database."""
    from pathlib import Path
    from tempfile import TemporaryDirectory

    from systems.game_manager import GameManager

    with TemporaryDirectory() as directory:
        path = Path(directory) / "smoke.db"
        game = GameManager(path)
        gold = game.character.gold
        count = game.inventory.get_item_quantity(103)
        cost = game.buy_shop(103)
        game.add(101)
        sword = game.inventory.search_by_id(101)[0]
        game.equip(sword.slot_index, "Weapon")
        game.save()
        loaded = GameManager(path)
        assert loaded.character.gold == gold - cost
        assert loaded.inventory.get_item_quantity(103) == count + 1
        assert loaded.equipment.get("Weapon").item_id == 101
    print("LootForge buy, equip, save, and reload smoke passed.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true", help="Run the headless integration check.")
    parser.parse_args()
    integration_smoke()


if __name__ == "__main__":
    main()
