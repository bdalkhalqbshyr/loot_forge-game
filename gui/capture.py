"""Capture sequential, settled desktop views for manual visual review."""

from pathlib import Path

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QDialog

from gui.scene import SceneView

from gui.window import MainWindow


def capture_pages(window, directory, app):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    pages = tuple(name for name, _, _ in MainWindow.PAGES)

    def visit(index):
        if index == len(pages):
            for name, attribute in (("Equipment", "scene"), ("Crafting", "forge")):
                scene = getattr(window.pages[name], attribute)
                print(f"{name} scene: {'3D' if scene.active_3d else '2D'}")
                for message in scene.messages:
                    print(message)
            QTimer.singleShot(650, capture_inspection)
            window.pages["Equipment"].inspect(window.game.item(101))
            return
        name = pages[index]
        window.navigate(name)
        page = window.pages[name]
        if name == "DSA Performance":
            page.run_benchmark()
        if name == "Crafting":
            page.traverse("bfs")
            QTimer.singleShot(405, lambda: page.forge.spark(window.reduced_motion))
        if name == "Quests" and page.entries.count() > 1:
            page.entries.setCurrentRow(1)
        QTimer.singleShot(730, lambda: save(index, name))

    def save(index, name):
        path = directory / f"{index + 1:02}-{name.lower().replace(' ', '-')}.png"
        if not window.grab().save(str(path)):
            print(f"Could not save {path}")
            app.exit(2)
            return
        print(path)
        if name == "Crafting" and window.pages[name].forge.active_3d:
            print(f"Forge sparks visible: {window.pages[name].forge.quick.rootObject().property('sparking')}")
        visit(index + 1)

    def capture_inspection():
        inspection = app.activeModalWidget()
        if not isinstance(inspection, QDialog):
            app.exit(2)
            return
        scene = inspection.findChild(SceneView)
        print(f"Item inspection scene: {'3D' if scene and scene.active_3d else '2D'}")
        path = directory / "09-item-inspection.png"
        succeeded = inspection.grab().save(str(path))
        print(path)
        inspection.accept()
        app.exit(0 if succeeded else 2)

    QTimer.singleShot(275, lambda: visit(0))
