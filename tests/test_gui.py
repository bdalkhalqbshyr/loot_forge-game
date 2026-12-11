"""Qt smoke tests through rendered widgets and signals."""

import os
from time import sleep

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtCore import QMimeData, QSettings, Qt, QTimer
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QDialog, QPushButton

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


def test_first_launch_guide_navigation_and_return(window, tmp_path, app):
    assert window.current_page == "Guild Guide"
    guide = window.pages["Guild Guide"]
    QTest.mouseClick(guide.next, Qt.MouseButton.LeftButton)
    assert guide.index == 1 and guide.counter.text() == "Lesson 2 of 7"
    QTest.mouseClick(guide.topics[-1], Qt.MouseButton.LeftButton)
    QTest.mouseClick(guide.next, Qt.MouseButton.LeftButton)
    assert window.current_page == "Dashboard"
    QTest.mouseClick(window.nav["Guild Guide"], Qt.MouseButton.LeftButton)
    assert window.current_page == "Guild Guide"
    preferences = QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat)
    reopened = MainWindow(window.game, force_fallback=True, preferences=preferences)
    assert reopened.current_page == "Dashboard"
    reopened.close()
    app.processEvents()


def test_mimic_match_can_finish_from_the_tavern_ui(window):
    window.navigate("Tavern")
    page = window.pages["Tavern"]
    match = page.match
    QTest.mouseClick(match.start_button, Qt.MouseButton.LeftButton)
    deck = window.game._match.deck  # Inspect the shuffled deck to drive a deterministic UI win.
    for trinket in set(deck):
        for index, card in enumerate(deck):
            if card == trinket:
                QTest.mouseClick(match.tiles[index], Qt.MouseButton.LeftButton)
    assert window.game.match_view().finished
    assert match.best.text() == "Best · 6 turns"
    assert window.settings.value(match.RECORD, 0, type=int) == 6
    assert not window.game.dirty


def test_goblin_shift_keyboard_and_full_practice_round(window, app):
    window.navigate("Tavern")
    page = window.pages["Tavern"]
    QTest.mouseClick(page.tabs[1], Qt.MouseButton.LeftButton)
    shift = page.shift
    QTest.mouseClick(shift.practice, Qt.MouseButton.LeftButton)
    QTest.mouseClick(shift.start_button, Qt.MouseButton.LeftButton)
    state = window.game.shift_view()
    assert state.practice and not shift.wave_timer.isActive()
    for index in range(state.total_waves):
        target = next(position for position, kind in enumerate(state.tiles) if kind in ("green", "moss", "plum"))
        if index == 0:
            app.processEvents()
            QTest.keyClick(shift.start_button, Qt.Key.Key_1 + target)
        else:
            QTest.mouseClick(shift.tiles[target], Qt.MouseButton.LeftButton)
        assert window.game.shift_view().hits == index + 1
        QTest.mouseClick(shift.next_button, Qt.MouseButton.LeftButton)
        state = window.game.shift_view()
    assert state.state == "finished" and state.score == 80
    assert window.settings.value(shift.PRACTICE_RECORD, 0, type=int) == 80
    assert not window.game.dirty


def test_goblin_timed_round_advances_and_pauses_off_page(window, app):
    window.navigate("Tavern")
    page = window.pages["Tavern"]
    page.select(1)
    shift = page.shift
    QTest.mouseClick(shift.start_button, Qt.MouseButton.LeftButton)
    settle(lambda: window.game.shift_view().wave == 2)
    window.navigate("Inventory")
    app.processEvents()
    assert not shift.wave_timer.isActive()
    window.navigate("Tavern")
    app.processEvents()
    assert shift.wave_timer.isActive() and window.game.shift_view().wave == 2
    QTest.mouseClick(shift.stop_button, Qt.MouseButton.LeftButton)
    assert window.game.shift_view().state == "ready"
    assert shift.practice.isEnabled() and not shift.wave_timer.isActive()


def test_ashwild_controls_work_on_the_2d_view(window, app):
    window.navigate("Ashwild")
    page = window.pages["Ashwild"]
    view = page.viewport
    assert not view.active_3d
    app.processEvents()
    before = window.game.world_view().pose
    QTest.keyPress(view.fallback, Qt.Key.Key_W)
    settle(lambda: window.game.world_view().pose[2] < before[2] - .5)
    QTest.keyRelease(view.fallback, Qt.Key.Key_W)
    QTest.keyClick(view.fallback, Qt.Key.Key_2)
    assert window.game.world_view().selected == 1
    window.navigate("Inventory")
    assert not page.timer.isActive()


def test_field_journal_tracks_in_ashwild_and_j_returns_to_the_journal(window, app):
    window.navigate("Quests")
    journal = window.pages["Quests"]
    journal.filter.setCurrentIndex(journal.filter.findData("field"))
    assert journal.entries.key == 7
    QTest.mouseClick(journal.accept, Qt.MouseButton.LeftButton)
    assert journal.pin.isEnabled() and not journal.claim.isEnabled()
    QTest.mouseClick(journal.pin, Qt.MouseButton.LeftButton)
    assert journal.pin.text() == "Unpin"
    QTest.mouseClick(journal.expedition, Qt.MouseButton.LeftButton)
    app.processEvents()
    page = window.pages["Ashwild"]
    assert page.viewport.hud.frame.quest.title == "Beyond the Ember Gate"
    QTest.keyClick(page.viewport.fallback, Qt.Key.Key_J)
    assert window.current_page == "Quests"


def test_village_dialogue_has_topics_trade_and_quest_actions(window, app):
    game = window.game
    world = game._world
    world.x, world.y, world.z = -15.9, 5., 5.5
    window.navigate("Ashwild")
    page = window.pages["Ashwild"]
    QTest.keyClick(page.viewport.fallback, Qt.Key.Key_T)
    dialog = page.conversation
    assert dialog is not None and dialog.profile.key == "mara"
    topic = next(control for control in dialog.findChildren(QPushButton) if control.text() == "Where should I start?")
    QTest.mouseClick(topic, Qt.MouseButton.LeftButton)
    assert "Moonwater Ford" in dialog.reply.text()
    QTest.mouseClick(dialog.tabs[1], Qt.MouseButton.LeftButton)
    assert dialog.trade_button.isEnabled()
    old_gold = game.character.gold
    QTest.mouseClick(dialog.trade_button, Qt.MouseButton.LeftButton)
    assert game.character.gold == old_gold - 23
    QTest.mouseClick(dialog.tabs[2], Qt.MouseButton.LeftButton)
    QTest.mouseClick(dialog.accept_quest, Qt.MouseButton.LeftButton)
    QTest.mouseClick(dialog.pin, Qt.MouseButton.LeftButton)
    assert game.quests.status(17) == "InProgress"
    dialog.accept()
    app.processEvents()
    assert page.conversation is None and page.viewport.hud.frame.quest.title == "The Letter at Moonwater"


def test_atlas_keyboard_inventory_markers_and_travel(window, app):
    window.navigate("Ashwild")
    page = window.pages["Ashwild"]
    QTest.keyClick(page.viewport.fallback, Qt.Key.Key_M)
    assert window.current_page == "World map"
    atlas = window.pages["World map"]
    assert not atlas.action.isEnabled()
    QTest.keyClick(atlas.entries, Qt.Key.Key_I)
    assert window.current_page == "Inventory"
    pack = window.pages["Inventory"]
    assert pack.world_back.isVisible()
    QTest.keyClick(pack.search, Qt.Key.Key_Escape)
    assert window.current_page == "World map"

    window.game._world.remember("site:copperwick")
    atlas.refresh()
    app.processEvents()
    point, marker = atlas.canvas.hits["copperwick"]
    assert marker.discovered
    QTest.mouseClick(atlas.canvas, Qt.MouseButton.LeftButton, pos=point.toPoint())
    assert atlas.entries.key == "copperwick" and atlas.action.isEnabled()
    QTest.mouseClick(atlas.action, Qt.MouseButton.LeftButton)
    assert window.current_page == "Ashwild"
    assert window.game.world_view().zone == "Copperwick"
