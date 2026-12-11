"""Qt smoke tests through rendered widgets and signals."""

import os
from time import sleep

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtCore import QMimeData, QSettings, Qt, QTimer
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QDialog

from gui.window import MainWindow
from systems.game_manager import GameManager


@pytest.fixture(scope="module")
def app():
    return QApplication.instance() or QApplication([])


@pytest.fixture
def window(tmp_path, app):
    game = GameManager(tmp_path / "gui.db")
    settings = QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat)
    screen = MainWindow(game, force_fallback=True, preferences=settings)
    screen.show()
    app.processEvents()
    yield screen
    # The fixture's temporary save is discarded without prompting.
    screen.game.reload()
    screen.close()
    app.processEvents()


def settle(condition, tries=100):
    for _ in range(tries):
        if condition():
            return
        QApplication.processEvents()
        sleep(0.02)
    assert condition()


def test_all_pages_have_room_at_1280_by_720(window, app):
    for name, nav in window.nav.items():
        QTest.mouseClick(nav, Qt.MouseButton.LeftButton)
        app.processEvents()
        assert window.current_page == name
        assert window.width() == 1280 and window.height() == 720
        page = window.pages[name]
        assert page.width() >= page.minimumSizeHint().width(), name
        assert page.height() >= page.minimumSizeHint().height(), name
        assert nav.isChecked()
    performance = window.pages["DSA Performance"]
    QTest.mouseClick(performance.run, Qt.MouseButton.LeftButton)
    settle(lambda: performance.run.isEnabled())
    assert len(performance.chart.rows) == 5
    assert performance.summary.text() == "260 value  ·  20 wt"


def test_buy_equip_undo_redo_save_and_reload(window, app):
    QTest.mouseClick(window.nav["Market"], Qt.MouseButton.LeftButton)
    market = window.pages["Market"]
    market.filter.setText("Iron Sword")
    starting_gold = window.game.character.gold
    QTest.mouseClick(market.primary, Qt.MouseButton.LeftButton)
    assert window.game.character.gold == starting_gold - 100
    QTest.mouseClick(window.nav["Inventory"], Qt.MouseButton.LeftButton)
    pack = window.pages["Inventory"]
    sword = next(entry for entry in window.game.pack() if entry.item.item_id == 101)
    QTest.mouseClick(pack.grid, Qt.MouseButton.LeftButton, pos=pack.grid.rect_for(sword.slot_index).center().toPoint())
    QTest.mouseClick(pack.equip, Qt.MouseButton.LeftButton)
    assert window.game.loadout()["Weapon"].item_id == 101
    QTest.keyClick(window, Qt.Key.Key_Z, Qt.KeyboardModifier.ControlModifier)
    assert window.game.loadout()["Weapon"].item_id == 1013
    QTest.keyClick(window, Qt.Key.Key_Y, Qt.KeyboardModifier.ControlModifier)
    assert window.game.loadout()["Weapon"].item_id == 101
    QTest.keyClick(window, Qt.Key.Key_S, Qt.KeyboardModifier.ControlModifier)
    settle(lambda: not window.game.dirty and not window.busy)
    window.reload()
    settle(lambda: not window.busy)
    assert not window.game.can_undo
    assert "reloaded" in window.toast.text()
    assert GameManager(window.game._store.path).loadout()["Weapon"].item_id == 101


def test_crafting_graph_and_fallback_inspection(window, app):
    window.navigate("Crafting")
    page = window.pages["Crafting"]
    window.motion.setChecked(True)
    page.traverse("dfs")
    assert page.path.text().startswith("DFS")
    before = window.game.inventory.get_item_quantity(1012)
    QTest.mouseClick(page.craft_button, Qt.MouseButton.LeftButton)
    assert window.game.inventory.get_item_quantity(1012) == before + 1
    assert not page.forge.active_3d
    assert page.forge.fallback.sparks
    window.navigate("Inventory")
    pack = window.pages["Inventory"]
    dialogs = []

    def check_dialog():
        active = QApplication.activeModalWidget()
        if isinstance(active, QDialog):
            dialogs.append(active.windowTitle())
            active.accept()

    QTimer.singleShot(30, check_dialog)
    pack.inspect(window.game.item(101))
    assert dialogs == ["Iron Sword"]


def test_pack_drag_payload_moves_stack_and_can_undo(window):
    window.navigate("Inventory")
    grid = window.pages["Inventory"].grid
    source, target = 0, 14
    stack = window.game.pack_slot(source)
    QTest.keyClick(grid, Qt.Key.Key_Right)
    assert grid.selection == 1

    class Drop:
        accepted = False

        def position(self):
            return grid.rect_for(target).center()

        def source(self):
            return grid

        def mimeData(self):
            data = QMimeData()
            data.setData(grid.MIME, b"0")
            return data

        def acceptProposedAction(self):
            self.accepted = True

    event = Drop()
    grid.dropEvent(event)
    assert event.accepted and window.game.pack_slot(source) is None
    assert window.game.pack_slot(target).item is stack.item
    window.undo()
    assert window.game.pack_slot(source).item is stack.item
