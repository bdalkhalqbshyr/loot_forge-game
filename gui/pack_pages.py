"""Inventory and equipment screens."""

from PySide6.QtWidgets import QGridLayout, QHBoxLayout, QLineEdit, QMessageBox

from gui.base_page import Detail, Page, quantity
from gui.components import (
    BarChart, InventoryGrid, button, card, combo, label, replace_combo, row, scroller,
)
from gui.scene import SceneView
from gui.theme import EMBER, GOLD, MINT, RARITY


class InventoryPage(Page):
    def __init__(self, window):
        super().__init__(window, "Inventory", "Drag between slots to move, merge or swap stacks.")
        content = QHBoxLayout()
        content.setSpacing(12)
        pack, pack_body = card("Pack")
        self.search = QLineEdit()
        self.search.setPlaceholderText("Search your pack")
        self.search.setAccessibleName("Search your pack")
        self.category = combo((("All types", None),))
        self.category.setAccessibleName("Item type filter")
        self.rarity = combo((("All rarities", None), *((key, key) for key in RARITY)))
        self.rarity.setAccessibleName("Rarity filter")
        pack_body.addLayout(row(self.search, self.category, self.rarity))
        self.grid = InventoryGrid()
        pack_body.addWidget(scroller(self.grid), 1)
        self.capacity = label("", "muted")
        self.sort = combo((("Name ↑", ("name", False)), ("Weight ↑", ("weight", False)),
                           ("Value ↓", ("price", True)), ("Rarity ↓", ("rarity", True))))
        self.sort.setAccessibleName("Pack sort order")
        pack_body.addLayout(row(self.capacity, None, self.sort, button("Sort", self.sort_items),
                                button("Stack", lambda: self.act(self.game.stack_pack, "Stacks combined."))))
        self.details = Detail("Selection")
        self.details.setMinimumWidth(290)
        self.equip = button("Equip", self.equip_item, primary=True)
        self.inspection = button("Inspect", lambda: self.inspect_slot(self.grid.selection))
        self.discard = button("Discard", self.discard_item)
        self.count = quantity("Discard quantity")
        self.details.body.addLayout(row(self.equip, self.inspection))
        self.details.body.addStretch()
        self.details.body.addLayout(row(label("Discard quantity", "muted"), self.count, self.discard))
        content.addWidget(pack, 7)
        content.addWidget(self.details, 3)
        self.layout.addLayout(content, 1)
        self.grid.selected.connect(self.update_details)
        self.grid.inspect.connect(self.inspect_slot)
        self.grid.moved.connect(lambda source, target: self.act(lambda: self.game.move(source, target), "Pack updated."))
        self.search.textChanged.connect(self.refresh)
        self.rarity.currentIndexChanged.connect(self.refresh)
        self.category.currentIndexChanged.connect(self.refresh)

        self.world_back = button("Back to map  ·  Esc", self.window.close_world_inventory)
        self.layout.addLayout(row(None, self.world_back))
        self.world_back.hide()

    def refresh(self):
        origin = self.window.inventory_return
        self.world_back.setVisible(origin is not None)
        self.world_back.setText(f"Back to {'map' if origin == 'World map' else 'Ashwild'}  ·  Esc")
        replace_combo(self.category, [("All types", None), *((kind, kind) for kind in self.game.item_types())])
        entries = self.game.pack_slots()
        filtered = self.game.pack(self.search.text(), self.category.currentData(), self.rarity.currentData())
        visible = {entry.slot_index for entry in filtered}
        tips = tuple(self.item_tooltip(entry.item) if entry else "Empty slot" for entry in entries)
        self.grid.set_slots(entries, visible, tips)
        count, capacity, weight = self.game.pack_summary()
        suffix = f"  ·  {len(filtered)} match" if len(filtered) != count else ""
        self.capacity.setText(f"{count}/{capacity} slots  ·  {weight:g} wt{suffix}")
        self.update_details(self.grid.selection)

    def update_details(self, index):
        entry = self.game.pack_slot(index)
        item = entry.item if entry else None
        self.details.show_item(self.game, item, entry.quantity if entry else None, "This slot is empty.")
        self.equip.setEnabled(bool(item and item.equipment_slot))
        self.inspection.setEnabled(bool(item))
        self.discard.setEnabled(bool(item))
        self.count.setEnabled(bool(item))
        self.count.setMaximum(entry.quantity if entry else 1)
        self.count.setValue(1)

    def inspect_slot(self, index):
        entry = self.game.pack_slot(index)
        if entry:
            self.inspect(entry.item)

    def sort_items(self):
        name, descending = self.sort.currentData()
        self.act(lambda: self.game.sort_pack(name, descending), "Pack sorted.")

    def equip_item(self):
        index = self.grid.selection
        self.act(lambda: self.game.equip(index), lambda item: f"{item.name} equipped.")

    def discard_item(self):
        index = self.grid.selection
        entry = self.game.pack_slot(index)
        if not entry:
            return
        amount = self.count.value()
        answer = QMessageBox.question(self, "Discard item",
                                      f"Discard {amount} × {entry.item.name}?",
                                      QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel,
                                      QMessageBox.StandardButton.Cancel)
        if answer == QMessageBox.StandardButton.Yes:
            self.act(lambda: self.game.remove(index, amount), "Item discarded.")


class EquipmentPage(Page):
    def __init__(self, window):
        super().__init__(window, "Equipment", "Select a slot to compare gear from your pack.")
        content = QHBoxLayout()
        content.setSpacing(12)
        hero, stage = card("Hero preview")
        self.scene = SceneView("hero", window.force_fallback)
        stage.addWidget(self.scene, 1)
        self.mode = label("", "muted")
        stage.addLayout(row(button("↶", lambda: self.scene.rotate(-15), tip="Turn hero left"),
                            button("↷", lambda: self.scene.rotate(15), tip="Turn hero right"),
                            None, self.mode))
        content.addWidget(hero, 5)
        loadout, slots = card("Loadout")
        self.slot = "Weapon"
        self.buttons = {}
        layout = QGridLayout()
        layout.setSpacing(7)
        for index, key in enumerate(self.game.equipment_slots()):
            control = button(key, lambda _checked=False, selected=key: self.select(selected))
            control.setCheckable(True)
            control.setProperty("nav", True)
            self.buttons[key] = control
            layout.addWidget(control, index // 2, index % 2)
        slots.addLayout(layout)
        self.details = label("", "muted", True)
        self.details.setMinimumHeight(36)
        slots.addWidget(self.details)
        self.candidates = combo()
        self.candidates.setAccessibleName("Compatible gear in pack")
        self.candidates.currentIndexChanged.connect(self.refresh_delta)
        slots.addWidget(self.candidates)
        self.delta = label("", "good", True)
        self.delta.setMinimumHeight(29)
        slots.addWidget(self.delta)
        self.equip_action = button("Equip / replace", self.equip, primary=True)
        self.unequip_action = button("Unequip", self.unequip)
        self.inspect_action = button("Inspect", self.inspect_selected)
        slots.addLayout(row(self.equip_action, self.unequip_action, self.inspect_action))
        self.chart = BarChart()
        slots.addWidget(self.chart, 1)
        content.addWidget(loadout, 5)
        self.layout.addLayout(content, 1)

    def refresh(self):
        gear = self.game.loadout()
        for key, control in self.buttons.items():
            item = gear.get(key)
            control.setText(f"{key}  ·  {item.name if item else 'Empty'}")
            control.setChecked(key == self.slot)
            control.setToolTip(self.item_tooltip(item) if item else f"{key} is empty.")
        self.scene.set_gear(gear.items())
        self.mode.setText("Drag model to rotate" if self.scene.active_3d else "2D preview")
        current = gear.get(self.slot)
        self.details.setText(f"{self.slot} equipped with {current.name}." if current else f"The {self.slot.lower()} slot is empty.")
        compatible = [(f"{entry.item.name} · pack slot {entry.slot_index + 1}", entry.slot_index)
                      for entry in self.game.pack() if entry.item.equipment_slot == self.slot]
        replace_combo(self.candidates, compatible or [("No compatible gear in pack", None)])
        self.candidates.setEnabled(bool(compatible))
        self.unequip_action.setEnabled(current is not None)
        stats = self.game.stats
        self.chart.set_rows((("Attack", stats.total_attack, EMBER, ""), ("Defense", stats.total_defense, MINT, ""),
                             ("Health", stats.total_health, GOLD, "")))
        self.refresh_delta()

    def select(self, slot):
        self.slot = slot
        self.refresh()

    def refresh_delta(self):
        from gui.components import delta_text
        slot = self.candidates.currentData()
        entry = self.game.pack_slot(slot)
        self.delta.setText(delta_text(self.game.compare(entry.item)[2]) if entry else "Select compatible equipment to preview its stats.")
        self.equip_action.setEnabled(entry is not None)
        self.inspect_action.setEnabled(entry is not None or self.game.loadout().get(self.slot) is not None)

    def inspect_selected(self):
        entry = self.game.pack_slot(self.candidates.currentData())
        self.inspect(entry.item if entry else self.game.loadout().get(self.slot))

    def equip(self):
        slot = self.candidates.currentData()
        self.act(lambda: self.game.equip(slot, self.slot), lambda item: f"{item.name} equipped.")

    def unequip(self):
        self.act(lambda: self.game.unequip(self.slot), lambda item: f"{item.name} returned to your pack.")
