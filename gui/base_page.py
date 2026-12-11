"""Shared desktop page layout and interaction helpers."""

from PySide6.QtWidgets import QDialog, QSpinBox, QVBoxLayout, QWidget

from gui.components import button, card, delta_text, label, row
from gui.scene import SceneView


class Page(QWidget):
    def __init__(self, window, title, summary):
        super().__init__()
        self.window, self.game = window, window.game
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(11)
        self.layout.addWidget(label(title, "heading"))
        self.layout.addWidget(label(summary, "muted", True), 0)

    def act(self, action, message):
        return self.window.perform(action, message)

    def inspect(self, item):
        if not item:
            return
        dialog = QDialog(self)
        dialog.setWindowTitle(item.name)
        dialog.setMinimumSize(490, 390)
        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(17, 17, 17, 17)
        layout.addWidget(label(item.name, "heading"))
        layout.addWidget(label(f"{item.rarity} {item.item_type}  ·  {item.weight} wt  ·  {item.price} gold", "accent"))
        scene = SceneView("item", self.window.force_fallback)
        scene.set_item(item)
        layout.addWidget(scene, 1)
        layout.addWidget(label(item.description, "muted", True))
        if item.equipment_slot:
            layout.addWidget(label(delta_text(self.game.compare(item)[2]), "good", True))
        layout.addLayout(row(button("↶", lambda: scene.rotate(-20), tip="Turn left"),
                             button("↷", lambda: scene.rotate(20), tip="Turn right"),
                             None, button("Close", dialog.accept, primary=True)))
        dialog.exec()

    def item_tooltip(self, item):
        from gui.components import item_tip
        delta = self.game.compare(item)[2] if item.equipment_slot else None
        return item_tip(item, delta)


def quantity(name="Quantity", maximum=99):
    spin = QSpinBox()
    spin.setRange(1, maximum)
    spin.setAccessibleName(name)
    spin.setToolTip(name)
    spin.setFixedWidth(92)
    return spin


class Detail(QWidget):
    def __init__(self, title):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        panel, self.body = card(title)
        layout.addWidget(panel)
        self.name = label("", "title", True)
        self.meta = label("", "accent", True)
        self.description = label("", "muted", True)
        self.comparison = label("", "good", True)
        for widget in (self.name, self.meta, self.description, self.comparison):
            self.body.addWidget(widget)

    def show_item(self, game, item, count=None, empty="Select an item to view its details."):
        self.name.setText(item.name if item else "No selection")
        if item:
            quantity_text = f"  ·  ×{count}" if count is not None else ""
            self.meta.setText(f"{item.rarity} {item.item_type}{quantity_text}  ·  {item.weight} wt")
            self.description.setText(item.description)
            if item.equipment_slot:
                old, _, delta = game.compare(item)
                name = old.name if old is not None else f"an empty {item.equipment_slot.lower()} slot"
                self.comparison.setText(f"Versus {name}\n{delta_text(delta)}")
            else:
                self.comparison.clear()
        else:
            self.meta.clear()
            self.description.setText(empty)
            self.comparison.clear()
