"""Interactive painted atlas and a directory for villages, residents, and quests."""

from functools import lru_cache
from math import ceil, cos, floor, hypot, log10, sin

from PySide6.QtCore import QEvent, QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QColor, QImage, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import QHBoxLayout, QToolTip, QWidget

from gui.base_page import Page
from gui.components import ItemList, button, card, combo, label, row
from gui.theme import GOLD, MINT, font

INK = "#201e24"
COLORS = {"village": MINT, "resident": "#8fcadd", "quest": GOLD, "landmark": "#d4a987"}
REGION = QRectF(-45, -90, 99, 122)
TILE = 48
SAMPLE = 2
TERRAIN = {
    "Water": (54, 77, 81), "Copper Barrens": (125, 99, 71),
    "Glassroot Woods": (72, 95, 75), "Ember Meadow": (100, 113, 78),
}


class MapCanvas(QWidget):
    """Draw the same world coordinates at every zoom and cache sampled terrain tiles."""

    picked = Signal(object)

    def __init__(self, game):
        super().__init__()
        self.setAccessibleName("Ashwild map. Use the directory for keyboard access to markers.")
        self.setMinimumSize(420, 350)
        self.setMouseTracking(True)
        self.game = game
        self.frame = None
        self.zoom = 1.
        self.center = REGION.center()
        self.layers = {"village", "resident", "quest", "landmark"}
        self.selected = None
        self.hits = {}
        self.start = self.last = None
        self.dragged = False
        self.setCursor(Qt.CursorShape.OpenHandCursor)
        self._tile = lru_cache(maxsize=90)(self._make_tile)

    @property
    def scale(self):
        return max(1., min((self.width() - 68) / REGION.width(), (self.height() - 26) / REGION.height())) * self.zoom

    def project(self, x, z):
        return QPointF(self.width() / 2 + (x - self.center.x()) * self.scale,
                       self.height() / 2 + (z - self.center.y()) * self.scale)

    def unproject(self, point):
        return self.center + (point - QPointF(self.width() / 2, self.height() / 2)) / self.scale

    def fit(self):
        self.center, self.zoom = REGION.center(), 1.
        self.update()

    def focus_location(self, position):
        if position is not None:
            self.center = QPointF(*position)
            self.zoom = max(self.zoom, 2.35)
            self.update()

    def zoom_by(self, factor, point=None):
        point = point if point is not None else QPointF(self.rect().center())
        cursor = self.unproject(point)
        self.zoom = max(.65, min(5.4, self.zoom * factor))
        self.center += cursor - self.unproject(point)
        self.update()

    def _make_tile(self, x, z):
        cells = TILE // SAMPLE
        image = QImage(cells, cells, QImage.Format.Format_RGB32)
        for col, row, height, ground in self.game.atlas_terrain(x, z, cells, SAMPLE):
            r, g, b = TERRAIN[ground]
            tone = (height - 4) * 6 + ((col * 13 + row * 19 + x * 7 + z) % 7 - 3)
            image.setPixelColor(col, row, QColor(r + tone, g + tone, b + tone))
        return image

    def _draw_terrain(self, painter):
        origin = self.unproject(QPointF())
        end = self.unproject(QPointF(self.width(), self.height()))
        for tz in range(floor(origin.y() / TILE), ceil(end.y() / TILE)):
            for tx in range(floor(origin.x() / TILE), ceil(end.x() / TILE)):
                x, z = tx * TILE, tz * TILE
                point = self.project(x, z)
                painter.drawImage(QRectF(point.x(), point.y(), TILE * self.scale + .5, TILE * self.scale + .5),
                                  self._tile(x, z))
        painter.fillRect(self.rect(), QColor(25, 22, 24, 68))
        pen = QPen(QColor(228, 202, 158, 48), 1, Qt.PenStyle.DotLine)
        painter.setPen(pen)
        for x in range(floor(origin.x() / 12) * 12, ceil(end.x()), 12):
            painter.drawLine(self.project(x, origin.y()), self.project(x, end.y()))
        for z in range(floor(origin.y() / 12) * 12, ceil(end.y()), 12):
            painter.drawLine(self.project(origin.x(), z), self.project(end.x(), z))
        for color, width, style in (("#473b34", 3.8, Qt.PenStyle.SolidLine),
                                    ("#c2a27c", 1.25, Qt.PenStyle.DashLine)):
            painter.setPen(QPen(QColor(color), width, style))
            for ax, az, bx, bz in self.frame.routes:
                painter.drawLine(self.project(ax + .5, az + .5), self.project(bx + .5, bz + .5))

    @staticmethod
    def _symbol(painter, point, marker, radius):
        x, y = point.x(), point.y()
        if marker.kind == "village":
            painter.drawPolygon(QPolygonF([QPointF(x - radius, y - 1), QPointF(x, y - radius),
                                           QPointF(x + radius, y - 1), QPointF(x + radius * .76, y + radius),
                                           QPointF(x - radius * .76, y + radius)]))
        elif marker.kind == "quest":
            painter.drawPolygon(QPolygonF([QPointF(x, y - radius), QPointF(x + radius, y),
                                           QPointF(x, y + radius), QPointF(x - radius, y)]))
        elif marker.kind == "resident":
            painter.drawEllipse(point, radius * .8, radius * .8)
        else:
            painter.drawRect(QRectF(x - radius * .69, y - radius * .69, radius * 1.38, radius * 1.38))

    def _draw_markers(self, painter):
        markers = [marker for marker in self.frame.markers if marker.position is not None
                   and marker.kind in self.layers]
        labels = []
        occupied = []
        self.hits = {}
        for marker in markers:
            near = self.project(*marker.position)
            if not self.rect().adjusted(-36, -36, 36, 36).contains(near.toPoint()):
                continue
            point = near
            # Keep close markers clickable and connect displaced pins to their true location.
            if any(hypot(point.x() - other.x(), point.y() - other.y()) < 16 for other in occupied):
                for radius in (17, 24, 31, 41):
                    free = next((near + QPointF(radius * cos(n * .7854), radius * sin(n * .7854))
                                 for n in range(8)
                                 if all(hypot(near.x() + radius * cos(n * .7854) - other.x(),
                                              near.y() + radius * sin(n * .7854) - other.y()) >= 16
                                        for other in occupied)), None)
                    if free is not None:
                        point = free
                        break
            occupied.append(point)
            self.hits[marker.key] = point, marker
            color = COLORS[marker.kind] if marker.discovered else "#b9a894" if marker.kind == "village" else "#aa9680"
            if point != near:
                painter.setPen(QPen(QColor(color), .8))
                painter.drawLine(near, point)
            if marker.key == self.selected:
                painter.setPen(QPen(QColor("#ffdf9c"), 1.6))
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.drawEllipse(point, 12, 12)
            painter.setPen(QPen(QColor(color), 1.5))
            painter.setBrush(QColor(INK))
            if marker.discovered or marker.kind in ("resident", "quest"):
                painter.setBrush(QColor(color))
                painter.setPen(QPen(QColor(INK), 1.3))
            radius = 8 if marker.kind in ("village", "quest") else 5.5
            self._symbol(painter, point, marker, radius)
            if marker.kind == "village" or marker.key == self.selected or marker.kind == "landmark":
                labels.append((marker, point, color))
        bounds = []
        labels.sort(key=lambda entry: (entry[0].key != self.selected, entry[0].kind != "village"))
        for marker, point, color in labels:
            chosen = marker.key == self.selected
            painter.setFont(font(12 if marker.kind == "village" or chosen else 10, True))
            width = painter.fontMetrics().horizontalAdvance(marker.name) + 12
            options = (QRectF(point.x() + 13, point.y() - 10, width, 20),
                       QRectF(point.x() - width - 13, point.y() - 10, width, 20),
                       QRectF(point.x() - width / 2, point.y() + 13, width, 20),
                       QRectF(point.x() - width / 2, point.y() - 33, width, 20),
                       QRectF(point.x() + 12, point.y() - 33, width, 20),
                       QRectF(point.x() - width - 12, point.y() - 33, width, 20),
                       QRectF(point.x() - width / 2, point.y() + 26, width, 20))
            area = QRectF(self.rect()).adjusted(5, 5, -5, -5)
            box = next((rect for rect in options if area.contains(rect)
                        and all(not old.intersects(rect.adjusted(-2, -1, 2, 1)) for old in bounds)
                        and all(not rect.adjusted(-4, -4, 4, 4).contains(pin) for pin in occupied)), None)
            if box is None:
                continue
            bounds.append(box)
            if (point - box.center()).manhattanLength() > width / 2 + 19:
                painter.setPen(QPen(QColor(color), .7))
                painter.drawLine(point, QPointF(max(box.left(), min(point.x(), box.right())),
                                               max(box.top(), min(point.y(), box.bottom()))))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(27, 24, 28, 223))
            painter.drawRoundedRect(box, 4, 4)
            painter.setPen(QColor(color))
            painter.drawText(box, Qt.AlignmentFlag.AlignCenter, marker.name)

    def _draw_player(self, painter):
        x, _, z, yaw, _ = self.frame.player
        point = self.project(x, z)
        head = QPointF(sin(yaw), -cos(yaw))
        side = QPointF(-head.y(), head.x())
        painter.setPen(QPen(QColor(INK), 2))
        painter.setBrush(QColor("#fff0d3"))
        painter.drawPolygon(QPolygonF([point + head * 11, point - head * 6 + side * 7,
                                       point - head * 3, point - head * 6 - side * 7]))

    def _draw_compass(self, painter):
        painter.setBrush(QColor(29, 25, 29, 231))
        painter.setPen(QPen(QColor("#ad8f73"), 1))
        point = QPointF(self.width() - 29, 37)
        painter.drawEllipse(point, 17, 17)
        painter.setFont(font(10, True))
        painter.setPen(QColor(GOLD))
        painter.drawText(QRectF(point.x() - 10, point.y() - 17, 20, 16), Qt.AlignmentFlag.AlignCenter, "N")
        painter.drawLine(point + QPointF(0, -1), point + QPointF(0, 10))
        painter.drawLine(point + QPointF(-4, 3), point + QPointF(4, 3))
        metres = 10 ** floor(log10(max(1, 63 / self.scale)))
        span = metres * self.scale
        painter.setPen(QPen(QColor(INK), 4))
        painter.drawLine(QPointF(16, self.height() - 16), QPointF(16 + span, self.height() - 16))
        painter.setPen(QPen(QColor("#f1d5a9"), 1.5))
        painter.drawLine(QPointF(16, self.height() - 16), QPointF(16 + span, self.height() - 16))
        painter.setFont(font(10, True))
        painter.drawText(QPointF(16, self.height() - 23), f"{metres} m")

    def paintEvent(self, _):
        if self.frame is None:
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        self._draw_terrain(painter)
        self._draw_markers(painter)
        self._draw_player(painter)
        self._draw_compass(painter)
        painter.end()

    def _marker_at(self, point):
        nearest = min(self.hits.values(), default=None,
                      key=lambda entry: hypot(point.x() - entry[0].x(), point.y() - entry[0].y()))
        if nearest and hypot(point.x() - nearest[0].x(), point.y() - nearest[0].y()) <= 11:
            return nearest[1]
        return None

    def event(self, event):
        if event.type() == QEvent.Type.ToolTip:
            marker = self._marker_at(event.pos())
            if marker:
                QToolTip.showText(event.globalPos(), f"{marker.name}\n{marker.status}\n{marker.detail}", self)
            else:
                QToolTip.hideText()
            return True
        return super().event(event)

    def wheelEvent(self, event):
        self.zoom_by(1.22 if event.angleDelta().y() > 0 else 1 / 1.22, event.position())

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.start = self.last = event.position()
            self.dragged = False

    def mouseMoveEvent(self, event):
        if self.start is not None:
            if (event.position() - self.start).manhattanLength() > 5:
                self.dragged = True
            if self.dragged:
                self.setCursor(Qt.CursorShape.ClosedHandCursor)
                self.center -= (event.position() - self.last) / self.scale
                self.update()
            else:
                return
            self.last = event.position()
        else:
            self.setCursor(Qt.CursorShape.PointingHandCursor if self._marker_at(event.position())
                           else Qt.CursorShape.OpenHandCursor)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            if not self.dragged and (marker := self._marker_at(event.position())):
                self.picked.emit(marker)
            self.start = self.last = None
            self.setCursor(Qt.CursorShape.OpenHandCursor)


class AtlasPage(Page):
    def __init__(self, window):
        super().__init__(window, "Ashwild map", "Select a marker to find a resident, track a quest, or travel to a village.")
        layout = QHBoxLayout()
        layout.setSpacing(12)
        map_card, map_body = card()
        self.canvas = MapCanvas(self.game)
        map_body.addLayout(row(label("Regional atlas", "title"), None,
                               button("Center on me", self.center_player), button("Fit", self.canvas.fit),
                               button("−", lambda: self.canvas.zoom_by(1 / 1.22), tip="Zoom out"),
                               button("+", lambda: self.canvas.zoom_by(1.22), tip="Zoom in")))
        map_body.addWidget(self.canvas, 1)
        self.layer_buttons = []
        for name, key in (("Villages", "village"), ("Residents", "resident"), ("Quests", "quest"), ("Landmarks", "landmark")):
            control = button(name, lambda checked, kind=key: self.toggle_layer(kind, checked),
                             tip=f"Show or hide {name.lower()} on the map")
            control.setCheckable(True)
            control.setChecked(True)
            control.setStyleSheet(f"QPushButton:checked {{ color: {COLORS[key]}; border-color: {COLORS[key]}; }}")
            self.layer_buttons.append(control)
        map_body.addLayout(row(*self.layer_buttons, None))
        layout.addWidget(map_card, 7)
        directory, details = card("Directory")
        directory.setMinimumWidth(296)
        self.category = combo((("Villages", "village"), ("Residents", "resident"),
                               ("Active quests", "quest"), ("Landmarks", "landmark")))
        self.category.setAccessibleName("Map directory category")
        details.addWidget(self.category)
        self.entries = ItemList("Map locations")
        self.entries.setMinimumHeight(122)
        details.addWidget(self.entries, 1)
        self.title = label("", "title", True)
        self.status = label("", "accent", True)
        self.detail = label("", "muted", True)
        for control in (self.title, self.status, self.detail):
            details.addWidget(control)
        self.action = button("Fast travel", self.act_on_marker, primary=True)
        details.addWidget(self.action)
        layout.addWidget(directory, 3)
        self.layout.addLayout(layout, 1)
        self.layout.addLayout(row(button("Back to Ashwild  ·  M", window.toggle_map), None,
                                  label("Drag to pan · Scroll to zoom", "micro"), None,
                                  button("Inventory  ·  I", window.toggle_world_inventory)))
        self.markers = {}
        self.category.currentIndexChanged.connect(self.populate)
        self.entries.currentItemChanged.connect(self.select_entry)
        self.canvas.picked.connect(self.pick_marker)

    def refresh(self):
        self.frame = self.game.world_atlas()
        self.markers = {marker.key: marker for marker in self.frame.markers}
        self.canvas.frame = self.frame
        self.populate()

    def center_player(self):
        x, _, z, *_ = self.frame.player
        self.canvas.focus_location((x, z))

    def populate(self, *_):
        kind = self.category.currentData()
        entries = []
        for marker in self.markers.values():
            if marker.kind == kind:
                name = (f"{marker.name}  ·  {marker.status}" if kind == "village" else marker.name)
                entries.append((marker.key, name, None, f"{marker.name}\n{marker.status}\n{marker.detail}"))
        self.entries.populate(entries, "No active quests. Accept a quest to see it here." if kind == "quest" else "No locations.")
        self.select_entry()

    def select_entry(self, *_):
        marker = self.markers.get(self.entries.key)
        self.canvas.selected = marker.key if marker else None
        self.canvas.update()
        self.title.setText(marker.name if marker else "No selection")
        self.status.setText(marker.status if marker else "")
        self.detail.setText(marker.detail if marker else "Select a category or choose a marker on the map.")
        if marker and marker.kind == "village":
            current = marker.key == self.frame.current_village
            self.action.setText("You are here" if current else "Fast travel" if marker.discovered else "Discover to unlock")
            self.action.setEnabled(marker.discovered and not current and not self.frame.threatened)
            if self.frame.threatened and marker.discovered and not current:
                self.detail.setText("Deal with nearby enemies before fast traveling.")
        else:
            self.action.setText("Center on marker")
            self.action.setEnabled(marker is not None and marker.position is not None)

    def pick_marker(self, marker):
        self.category.setCurrentIndex(self.category.findData(marker.kind))
        for index in range(self.entries.count()):
            entry = self.entries.item(index)
            if entry.data(Qt.ItemDataRole.UserRole) == marker.key:
                self.entries.setCurrentItem(entry)
                self.entries.scrollToItem(entry)
                return

    def toggle_layer(self, kind, visible):
        if visible:
            self.canvas.layers.add(kind)
        else:
            self.canvas.layers.discard(kind)
        self.canvas.update()

    def act_on_marker(self):
        marker = self.markers.get(self.entries.key)
        if marker is None:
            return
        if marker.kind == "village":
            arrived = self.act(lambda: self.game.world_fast_travel(marker.key), lambda name: f"Arrived in {name}.")
            if arrived:
                self.window.navigate("Ashwild")
        else:
            self.canvas.focus_location(marker.position)
