"""Application shell, navigation and Qt shortcuts."""

import logging

from PySide6.QtCore import QSize, QSettings, QThreadPool, QTimer, Qt, Slot
from PySide6.QtGui import QCloseEvent, QIcon, QKeySequence, QShortcut
from PySide6.QtWidgets import QCheckBox, QFrame, QHBoxLayout, QMainWindow, QMessageBox, QStackedWidget, QVBoxLayout, QWidget

from gui.art import ROOT
from gui.atlas_page import AtlasPage
from gui.components import Meter, button, label, progress
from gui.guide_page import GuidePage
from gui.jobs import Job
from gui.journal_pages import DashboardPage, PerformancePage, QuestsPage, StatisticsPage
from gui.pack_pages import EquipmentPage, InventoryPage
from gui.theme import STYLES
from gui.trade_pages import CraftingPage, MarketPage
from gui.tavern_page import TavernPage
from gui.world_page import AshwildPage


class MainWindow(QMainWindow):
    PAGES = (
        ("Dashboard", "◆", DashboardPage), ("Ashwild", "⌖", AshwildPage),
        ("World map", "◇", AtlasPage),
        ("Inventory", "▦", InventoryPage),
        ("Equipment", "⚔", EquipmentPage), ("Market", "◈", MarketPage),
        ("Crafting", "✦", CraftingPage), ("Quests", "⚑", QuestsPage),
        ("Statistics", "▥", StatisticsPage), ("DSA Performance", "⌁", PerformancePage),
        ("Tavern", "♣", TavernPage), ("Guild Guide", "?", GuidePage),
    )

    def __init__(self, game, force_fallback=False, preferences=None):
        super().__init__()
        self.game, self.force_fallback = game, force_fallback
        self.jobs = QThreadPool(self)
        self.job = None
        self.busy = False
        self.close_after_save = False
        self.inventory_return = None
        self.settings = preferences if preferences is not None else QSettings("LootForge", "LootForge")
        self.reduced_motion = self.settings.value("reduced_motion", False, type=bool)
        self.setWindowTitle("LootForge")
        self.setWindowIcon(QIcon(str(ROOT / "gui/assets/items/ingot.png")))
        self.setMinimumSize(QSize(1090, 680))
        self.resize(1280, 720)
        self.setStyleSheet(STYLES)
        shell = QWidget()
        shell.setObjectName("shell")
        self.setCentralWidget(shell)
        layout = QHBoxLayout(shell)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        self.nav = {}
        layout.addWidget(self._sidebar())
        work = QWidget()
        body = QVBoxLayout(work)
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(0)
        body.addWidget(self._header())
        self.stage = QStackedWidget()
        self.stage.setContentsMargins(20, 15, 20, 14)
        self.pages = {}
        for name, _, page in self.PAGES:
            screen = page(self)
            self.pages[name] = screen
            self.stage.addWidget(screen)
        body.addWidget(self.stage, 1)
        self.toast = label("Ready", "muted", True)
        self.toast.setContentsMargins(22, 0, 22, 6)
        self.toast.setMinimumHeight(23)
        self.toast.setAccessibleName("Action feedback")
        body.addWidget(self.toast)
        self.toast_timer = QTimer(self, singleShot=True, interval=4800)
        self.toast_timer.timeout.connect(lambda: self.feedback("Ready", permanent=True))
        layout.addWidget(work, 1)
        self.shortcuts = [
            QShortcut(QKeySequence("Ctrl+Z"), self, activated=self.undo),
            QShortcut(QKeySequence("Ctrl+Y"), self, activated=self.redo),
            QShortcut(QKeySequence("Ctrl+S"), self, activated=self.save),
        ]
        atlas = self.pages["World map"]
        inventory = self.pages["Inventory"]
        self.shortcuts.extend(
            QShortcut(QKeySequence(key), page, activated=action, context=Qt.ShortcutContext.WidgetWithChildrenShortcut)
            for key, page, action in (
                ("M", atlas, self.toggle_map), ("Escape", atlas, self.toggle_map),
                ("I", atlas, self.toggle_world_inventory), ("Escape", inventory, self.close_world_inventory),
            )
        )
        first_launch = not self.settings.value("guide/introduced", False, type=bool)
        self.navigate("Guild Guide" if first_launch else "Dashboard")
        if first_launch:
            self.settings.setValue("guide/introduced", True)
            self.settings.sync()

    def _sidebar(self):
        panel = QFrame()
        panel.setObjectName("rail")
        panel.setFixedWidth(205)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(14, 16, 14, 14)
        layout.setSpacing(6)
        brand = label("◈  LootForge", "title")
        brand.setContentsMargins(4, 0, 0, 2)
        layout.addWidget(brand)
        caption = label("ASHEN FORGE GUILD", "accent")
        caption.setContentsMargins(7, 0, 0, 13)
        layout.addWidget(caption)
        for name, symbol, _ in self.PAGES:
            entry = button(f"{symbol}   {name}", lambda _=False, page=name: self.navigate(page))
            entry.setProperty("nav", True)
            entry.setCheckable(True)
            entry.setAccessibleName(name)
            self.nav[name] = entry
            layout.addWidget(entry)
        layout.addStretch(1)
        self.motion = QCheckBox("Reduce motion")
        self.motion.setChecked(self.reduced_motion)
        self.motion.setToolTip("Skip counter and traversal animations. Forge sparks display briefly in place.")
        self.motion.toggled.connect(self.set_motion)
        self.motion.setContentsMargins(4, 0, 0, 0)
        layout.addWidget(self.motion)
        self.save_button = button("Save progress", self.save, primary=True, tip="Save progress (Ctrl+S)")
        layout.addWidget(self.save_button)
        layout.addWidget(button("Reload save", self.reload, tip="Load from the current save file."))
        return panel

    def _header(self):
        panel = QFrame()
        panel.setObjectName("header")
        panel.setMinimumHeight(66)
        layout = QHBoxLayout(panel)
        layout.setContentsMargins(20, 8, 20, 8)
        layout.setSpacing(12)
        self.hero_name = label("", "title")
        layout.addWidget(self.hero_name)
        self.level = label("", "accent")
        layout.addWidget(self.level)
        layout.addStretch(1)
        self.gold = label("", "big")
        self.gold_meter = Meter(self, lambda value: self.gold.setText(f"{value:,} gold"))
        layout.addWidget(self.gold)
        xp_panel = QWidget()
        xp_panel.setFixedWidth(130)
        xp_layout = QVBoxLayout(xp_panel)
        xp_layout.setContentsMargins(3, 0, 3, 0)
        xp_layout.setSpacing(4)
        self.xp = label("", "micro")
        xp_layout.addWidget(self.xp)
        self.xp_bar = progress()
        self.xp_meter = Meter(self, self._render_xp)
        xp_layout.addWidget(self.xp_bar)
        layout.addWidget(xp_panel)
        self.undo_button = button("↶", self.undo, tip="Undo last action (Ctrl+Z)")
        self.undo_button.setAccessibleName("Undo")
        self.redo_button = button("↷", self.redo, tip="Redo last action (Ctrl+Y)")
        self.redo_button.setAccessibleName("Redo")
        layout.addWidget(self.undo_button)
        layout.addWidget(self.redo_button)
        return panel

    def _render_xp(self, value):
        self.xp.setText(f"{value} / {self.game.character.xp_target} XP")
        self.xp_bar.setValue(value)

    def toggle_map(self):
        if self.current_page == "World map":
            self.navigate("Ashwild")
        else:
            self.navigate("World map")

    def toggle_world_inventory(self):
        if self.current_page in ("World map", "Ashwild"):
            self.inventory_return = self.current_page
            self.navigate("Inventory")

    def close_world_inventory(self):
        if self.current_page == "Inventory" and self.inventory_return:
            self.navigate(self.inventory_return)

    def navigate(self, name):
        if name != "Inventory":
            self.inventory_return = None
        self.current_page = name
        self.stage.setCurrentWidget(self.pages[name])
        for key, widget in self.nav.items():
            widget.setChecked(key == name)
        self.refresh()
        if name == "World map":
            self.pages[name].entries.setFocus(Qt.FocusReason.OtherFocusReason)

    def refresh_header(self):
        hero = self.game.character
        self.hero_name.setText(hero.name)
        self.level.setText(f"Level {hero.level}")
        self.gold_meter.update(hero.gold, self.reduced_motion)
        self.xp_bar.setMaximum(hero.xp_target)
        self.xp_meter.update(hero.experience, self.reduced_motion)
        self.undo_button.setEnabled(self.game.can_undo)
        self.redo_button.setEnabled(self.game.can_redo)
        self.save_button.setText("Save changes  •" if self.game.dirty else "Save progress")

    def refresh(self):
        self.refresh_header()
        self.pages[self.current_page].refresh()

    def feedback(self, text, error=False, permanent=False):
        self.toast.setText(text)
        self.toast.setProperty("role", "error" if error else "muted" if permanent else "good")
        self.toast.style().unpolish(self.toast)
        self.toast.style().polish(self.toast)
        if not permanent:
            self.toast_timer.start()

    def perform(self, action, message):
        if self.busy:
            self.feedback("A save operation is in progress.", permanent=True)
            return None
        try:
            result = action()
        except (OSError, ValueError) as error:
            logging.getLogger(__name__).info("Action failed: %s", error)
            self.feedback(str(error), error=True)
            return None
        self.refresh()
        self.feedback(message(result) if callable(message) else message)
        return result

    def set_motion(self, checked):
        self.reduced_motion = checked
        self.settings.setValue("reduced_motion", checked)
        self.refresh()

    def undo(self):
        if self.game.can_undo:
            self.perform(self.game.undo, lambda action: f"Undid {action.lower()}.")

    def redo(self):
        if self.game.can_redo:
            self.perform(self.game.redo, lambda action: f"Redid {action.lower()}.")

    def _start_io(self, operation, pending, completed):
        if self.busy:
            return
        self.busy = True
        self.completed_message = completed
        self.centralWidget().setEnabled(False)
        self.feedback(pending, permanent=True)
        self.job = Job(operation)
        self.job.signals.complete.connect(self._io_complete)
        self.job.signals.failed.connect(self._io_failed)
        self.jobs.start(self.job)

    @Slot(object)
    def _io_complete(self, _):
        self.busy = False
        self.centralWidget().setEnabled(True)
        self.refresh()
        self.feedback(self.completed_message)
        if self.close_after_save:
            self.close_after_save = False
            self.close()

    @Slot(str)
    def _io_failed(self, message):
        self.busy = self.close_after_save = False
        self.centralWidget().setEnabled(True)
        self.feedback(message, error=True)

    def save(self):
        self._start_io(self.game.save, "Saving progress…", "Progress saved.")

    def reload(self):
        if self.busy:
            return
        if self.game.dirty:
            result = QMessageBox.question(self, "Reload progress", "Discard unsaved changes and reload your last save?",
                                          QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel,
                                          QMessageBox.StandardButton.Cancel)
            if result != QMessageBox.StandardButton.Yes:
                return
        self._start_io(self.game.reload, "Loading save…", "Save reloaded.")

    def closeEvent(self, event: QCloseEvent):
        if self.busy:
            event.ignore()
            return
        if not self.game.dirty:
            event.accept()
            return
        answer = QMessageBox.question(self, "Leave LootForge", "Save your current progress before closing?",
                                      QMessageBox.StandardButton.Save | QMessageBox.StandardButton.Discard
                                      | QMessageBox.StandardButton.Cancel, QMessageBox.StandardButton.Save)
        if answer == QMessageBox.StandardButton.Save:
            self.close_after_save = True
            self.save()
        elif answer == QMessageBox.StandardButton.Discard:
            event.accept()
            return
        event.ignore()
