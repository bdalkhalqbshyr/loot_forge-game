"""Embed Qt Quick 3D, with original painted fallback views."""

from pathlib import Path

from PySide6.QtCore import QMetaObject, QPointF, QRectF, QTimer, QUrl, Qt
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QStackedLayout, QWidget

from gui.art import arch, ellipse, icon, line, polygon
from gui.theme import EMBER, GOLD, MUTED, font, rarity_color


class SceneFallback(QWidget):
    def __init__(self, mode):
        super().__init__()
        self.mode = mode
        self.gear = {}
        self.item = None
        self.sparks = False
        self.angle = 0
        self.setAccessibleName(f"{mode.title()} illustration")

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.fillRect(self.rect(), QColor("#211923"))
        ratio = min(self.width() / 270, self.height() / 195)
        p.translate(self.width() / 2, self.height() / 2)
        p.scale(ratio, ratio)
        arch(p, -83, -82, 166, 145, "#2e222c", "#5c3c3f")
        arch(p, -54, -60, 108, 126, "#39272e", "#624345")
        ellipse(p, (-84, 53, 168, 29), "#140f18", "#6c4944")
        ellipse(p, (-70, 54, 140, 18), "#32242e", "#9c654c")
        p.translate(self.angle, 0)
        if self.mode == "item" and self.item:
            image = icon(self.item)
            p.drawPixmap(QRectF(-59, -70, 118, 118), image, QRectF(image.rect()))
        elif self.mode == "hero":
            polygon(p, [(-24, -38), (27, -37), (43, 62), (-41, 62)], "#694050", "#965346")
            polygon(p, [(-26, -36), (26, -36), (35, -16), (20, 20), (-20, 20), (-35, -16)],
                    "#687b87" if "Chest" in self.gear else "#514152", "#be9169")
            ellipse(p, (-16, -69, 32, 33), "#6a8091" if "Head" in self.gear else "#bf7f6c", "#c69a79")
            line(p, [(-10, -53), (10, -53)], "#2c2531", 3)
            for sign in (-1, 1):
                line(p, [(sign * 28, -24), (sign * 40, 5)], "#92706a", 10)
                line(p, [(sign * 13, 20), (sign * 16, 56)], "#87919c" if "Legs" in self.gear else "#4e4456", 13)
                line(p, [(sign * 11, 58), (sign * 23, 58)], "#b9825d" if "Boots" in self.gear else "#4e3640", 9)
            if "Weapon" in self.gear:
                line(p, [(43, 23), (59, -52)], rarity_color(self.gear["Weapon"]).name(), 4)
                line(p, [(35, 4), (57, 9)], GOLD, 4)
            if "Shield" in self.gear:
                ellipse(p, (-62, -24, 39, 52), "#8f745f", "#e2ae70")
            if "Accessory" in self.gear:
                ellipse(p, (4, -32, 11, 11), EMBER, GOLD)
        else:
            polygon(p, [(-59, 59), (-50, 42), (49, 42), (57, 59)], "#302432", "#875b53")
            polygon(p, [(-40, 42), (-30, 26), (-18, 24), (-14, 3), (-62, -7), (-86, -23),
                        (84, -23), (67, -8), (22, 2), (17, 24), (38, 39), (38, 42)],
                    "#555161", "#a97a67")
            line(p, [(-24, -26), (20, -26)], "#f78b51", 5)
            if self.sparks:
                for x, y in ((-32, -57), (-15, -52), (17, -63), (4, -45), (35, -59), (53, -47)):
                    line(p, [(x, y), (x + 4, y - 7)], GOLD, 2)
        p.end()


class SceneView(QWidget):
    """A 3D stage with keyboard rotation and a selectable 2D mode."""

    def __init__(self, mode, force_fallback=False):
        super().__init__()
        self.mode = mode
        self.setMinimumHeight(125)
        self.stack = QStackedLayout(self)
        self.fallback = SceneFallback(mode)
        self.stack.addWidget(self.fallback)
        self.quick = None
        self.messages = []
        if not force_fallback:
            self._create_quick()
        self.setToolTip("Drag to rotate the 3D scene. Use the arrow buttons for small turns.")

    def _create_quick(self):
        try:
            from PySide6.QtQuickWidgets import QQuickWidget
        except ImportError as error:
            self.messages.append(str(error))
            return
        self.quick = QQuickWidget()
        self.quick.setClearColor(QColor("#201920"))
        self.quick.setResizeMode(QQuickWidget.ResizeMode.SizeRootObjectToView)
        self.quick.statusChanged.connect(self._status)
        self.quick.sceneGraphError.connect(self._error)
        self.stack.addWidget(self.quick)
        url = QUrl.fromLocalFile(str(Path(__file__).with_name("qml") / "ForgeScene.qml"))
        self.quick.setSource(url)
        self._status(self.quick.status())

    @property
    def active_3d(self):
        return self.quick is not None and self.stack.currentWidget() is self.quick

    def _status(self, status):
        if status.name == "Ready" and self.quick.rootObject() is not None:
            self.quick.rootObject().setProperty("mode", self.mode)
            self.stack.setCurrentWidget(self.quick)
        elif status.name == "Error":
            self._error(None, "\n".join(entry.toString() for entry in self.quick.errors()))

    def _error(self, _, message):
        self.messages.append(message)
        self.stack.setCurrentWidget(self.fallback)

    def set_properties(self, **properties):
        if self.active_3d:
            root = self.quick.rootObject()
            for key, value in properties.items():
                root.setProperty(key, value)

    def set_gear(self, gear):
        self.fallback.gear = dict(gear)
        self.fallback.update()
        properties = {f"has{marker}": slot in self.fallback.gear for slot, marker in (
            ("Head", "Helmet"), ("Chest", "Armor"), ("Legs", "Greaves"), ("Weapon", "Weapon"),
            ("Shield", "Shield"), ("Boots", "Boots"), ("Accessory", "Accessory"),
        )}
        for slot, key in (("Weapon", "weaponColor"), ("Chest", "armorColor"), ("Shield", "shieldColor")):
            if slot in self.fallback.gear:
                properties[key] = rarity_color(self.fallback.gear[slot])
        self.set_properties(**properties)

    def set_item(self, item):
        self.fallback.item = item
        self.fallback.update()
        self.set_properties(itemKind=Path(item.image_path).stem, itemColor=rarity_color(item))

    def rotate(self, change):
        if self.active_3d:
            root = self.quick.rootObject()
            root.setProperty("yaw", root.property("yaw") + change)
        else:
            self.fallback.angle = max(-16, min(16, self.fallback.angle + change / 2))
            self.fallback.update()

    def spark(self, reduced):
        self.set_properties(reducedMotion=reduced)
        if self.active_3d:
            QMetaObject.invokeMethod(self.quick.rootObject(), "spark")
        else:
            self.fallback.sparks = True
            self.fallback.update()
            QTimer.singleShot(500, self._fade)

    def _fade(self):
        self.fallback.sparks = False
        self.fallback.update()
