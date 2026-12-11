"""LootForge desktop entry point."""

import argparse
import sqlite3
from pathlib import Path


def integration_smoke():
    """Exercise purchase, equipment, save and reload in a temporary database."""
    from tempfile import TemporaryDirectory

    from systems.game_manager import GameManager

    with TemporaryDirectory() as directory:
        path = Path(directory) / "smoke.db"
        game = GameManager(path)
        gold = game.character.gold
        remaining = next(offer.quantity for offer in game.shop_offers() if offer.item.item_id == 101)
        cost = game.buy_shop(101)
        sword = next(entry for entry in game.pack() if entry.item.item_id == 101)
        game.equip(sword.slot_index, "Weapon")
        game.save()
        loaded = GameManager(path)
        assert loaded.character.gold == gold - cost
        assert loaded.loadout()["Weapon"].item_id == 101
        assert next(offer.quantity for offer in loaded.shop_offers() if offer.item.item_id == 101) == remaining - 1
    print("LootForge buy, equip, save, and reload smoke passed.")


def main():
    from systems.game_manager import DEFAULT_SAVE

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true", help="Run the headless integration check.")
    parser.add_argument("--database", type=Path, help="Open or create a save at this path.")
    parser.add_argument("--2d", action="store_true", dest="fallback", help="Use painted previews with no 3D renderer.")
    parser.add_argument("--screenshots", type=Path, help="Capture the desktop pages and exit.")
    args = parser.parse_args()
    if args.smoke:
        integration_smoke()
        return 0

    from tempfile import TemporaryDirectory

    from PySide6.QtCore import QSettings
    from PySide6.QtWidgets import QApplication, QMessageBox

    from gui.window import MainWindow
    from systems.game_manager import GameManager

    app = QApplication([])
    app.setApplicationName("LootForge")
    app.setOrganizationName("LootForge")
    staged = TemporaryDirectory() if args.screenshots else None
    try:
        path = args.database or (Path(staged.name) / "capture.db" if staged else DEFAULT_SAVE)
        try:
            game = GameManager(path)
            preferences = QSettings(str(Path(staged.name) / "settings.ini"), QSettings.Format.IniFormat) if staged else None
            window = MainWindow(game, args.fallback, preferences)
        except (OSError, ValueError, sqlite3.Error) as error:
            if args.screenshots:
                print(f"LootForge could not start. {error}")
                return 1
            QMessageBox.critical(None, "LootForge could not start", str(error))
            return 1
        window.show()
        if args.screenshots:
            from gui.capture import capture_pages
            capture_pages(window, args.screenshots, app)
        return app.exec()
    finally:
        if staged:
            staged.cleanup()


if __name__ == "__main__":
    raise SystemExit(main())
