"""Capture settled desktop views for visual review."""

from pathlib import Path

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QDialog

from gui.scene import SceneView
from gui.window import MainWindow


def capture_pages(window, directory, app):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    pages = [(name, name.lower().replace(" ", "-")) for name, _, _ in MainWindow.PAGES if name not in ("Tavern", "Ashwild", "World map")]
    pages[-1:-1] = (("Tavern", "tavern-mimic"), ("Tavern", "tavern-goblin"))

    pages.extend((("Ashwild", "ashwild"), ("World map", "world-map")))

    def visit(index):
        if index == len(pages):
            for name, attribute in (("Equipment", "scene"), ("Crafting", "forge"), ("Ashwild", "viewport")):
                scene = getattr(window.pages[name], attribute)
                print(f"{name} scene: {'3D' if scene.active_3d else '2D'}")
                for message in scene.messages:
                    print(message)
            QTimer.singleShot(650, capture_inspection)
            window.pages["Equipment"].inspect(window.game.item(101))
            return
        name, slug = pages[index]
        window.navigate(name)
        page = window.pages[name]
        if name == "DSA Performance":
            page.run_benchmark()
        if name == "Crafting":
            page.traverse("bfs")
            QTimer.singleShot(405, lambda: page.forge.spark(window.reduced_motion))
        if name == "Quests":
            page.filter.setCurrentIndex(page.filter.findData("field"))
        if name == "Ashwild" and window.game.active_quest() is None:
            try:
                window.game.accept_quest(7)
                window.game.quest_pin(7)
            except ValueError:
                pass
            page.refresh()
        if slug == "tavern-mimic":
            page.select(0)
            page.match.start()
            page.match.choose(2)
        if slug == "tavern-goblin":
            page.select(1)
            page.shift.practice.setChecked(True)
            page.shift.start()
        QTimer.singleShot(1450 if name == "Ashwild" else 730, lambda: save(index, name, slug))

    def save(index, name, slug):
        path = directory / f"{index + 1:02}-{slug}.png"
        if not window.grab().save(str(path)):
            print(f"Could not save {path}")
            app.exit(2)
            return
        print(path)
        if name == "Crafting" and window.pages[name].forge.active_3d:
            print(f"Forge sparks visible: {window.pages[name].forge.quick.rootObject().property('sparking')}")
        if name == "Equipment":
            page = window.pages[name]
            loadout = tuple((slot, window.game.item(item_id)) for slot, item_id in (
                ("Head", 1017), ("Chest", 1019), ("Legs", 1032), ("Weapon", 1015),
                ("Shield", 1021), ("Boots", 1033), ("Accessory", 1031),
            ))
            page.scene.set_gear(loadout)
            QTimer.singleShot(400, lambda: save_armored(page, index + 1))
        else:
            visit(index + 1)

    def save_armored(page, index):
        path = directory / "equipment-armored-detail.png"
        if not page.scene.grab().save(str(path)):
            app.exit(2)
            return
        print(path)
        page.refresh()
        visit(index)

    def capture_inspection():
        inspection = app.activeModalWidget()
        if not isinstance(inspection, QDialog):
            app.exit(2)
            return
        scene = inspection.findChild(SceneView)
        print(f"Item inspection scene: {'3D' if scene and scene.active_3d else '2D'}")
        path = directory / f"{len(pages) + 1:02}-item-inspection.png"
        succeeded = inspection.grab().save(str(path))
        print(path)
        inspection.accept()
        app.exit(0 if succeeded else 2)

    QTimer.singleShot(275, lambda: visit(0))
