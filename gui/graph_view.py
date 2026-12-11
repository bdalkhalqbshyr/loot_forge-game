"""Interactive QGraphicsView for recipe and quest dependencies."""

from PySide6.QtCore import QPointF, QRectF, Qt, QTimer
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QGraphicsItem, QGraphicsRectItem, QGraphicsScene, QGraphicsSimpleTextItem, QGraphicsView

from gui.art import icon
from gui.theme import EMBER, GOLD, LINE, MUTED, TEXT, font, rarity_color


class DependencyView(QGraphicsView):
    def __init__(self, name):
        super().__init__()
        self.setScene(QGraphicsScene(self))
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setAccessibleName(name)
        self.setToolTip("Scroll to zoom. Drag the background to pan. Select a node for its details.")
        self.setMinimumHeight(155)
        self.nodes = {}
        self.steps = ()
        self.timer = QTimer(self, interval=300)
        self.timer.timeout.connect(self._step)

    def wheelEvent(self, event):
        if event.angleDelta().y():
            factor = 1.15 if event.angleDelta().y() > 0 else 1 / 1.15
            scale = self.transform().m11() * factor
            if .24 < scale < 3.5:
                self.scale(factor, factor)
            event.accept()

    def fit(self):
        bounds = self.scene().sceneRect()
        if not bounds.isEmpty():
            self.fitInView(bounds, Qt.AspectRatioMode.KeepAspectRatio)

    def resizeEvent(self, event):
        initial = event.oldSize().width() <= 0
        super().resizeEvent(event)
        if initial:
            self.fit()

    def configure(self, entries, edges, levels):
        """Draw labeled lanes and leave enough padding for zooming and panning."""
        scene = self.scene()
        self.timer.stop()
        self.steps = ()
        scene.clear()
        self.nodes = {}
        lanes = {}
        for key, title, item, tip in entries:
            lanes.setdefault(levels.get(key, 0), []).append((key, title, item, tip))
        positions = {}
        for level, entries_at_level in lanes.items():
            for index, (key, title, item, tip) in enumerate(entries_at_level):
                x, y = level * 168, (index - (len(entries_at_level) - 1) / 2) * 54
                positions[key] = QRectF(x, y, 141, 40)
                color = rarity_color(item) if item else QColor(GOLD)
                node = QGraphicsRectItem(positions[key])
                node.setPen(QPen(color.darker(135), 1.3))
                node.setBrush(QColor("#2a2228"))
                node.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable)
                node.setToolTip(tip or title)
                node.setZValue(1)
                scene.addItem(node)
                self.nodes[key] = (node, color)
                offset = 9
                if item:
                    sprite = scene.addPixmap(icon(item).scaled(30, 30, Qt.AspectRatioMode.KeepAspectRatio))
                    sprite.setParentItem(node)
                    sprite.setPos(x + 4, y + 5)
                    offset = 34
                name = QGraphicsSimpleTextItem(node)
                name.setFont(font(12, True))
                from PySide6.QtGui import QFontMetrics
                name.setText(QFontMetrics(name.font()).elidedText(title, Qt.TextElideMode.ElideRight, 130 - offset))
                name.setBrush(QColor(TEXT))
                name.setPos(x + offset, y + 10)
        for source, target, quantity in edges:
            if source not in positions or target not in positions:
                continue
            a, b = positions[source], positions[target]
            left_to_right = a.left() < b.left()
            start = QPointF(a.right() if left_to_right else a.left(), a.center().y())
            end = QPointF(b.left() if left_to_right else b.right(), b.center().y())
            middle = (start.x() + end.x()) / 2
            path = QPainterPath(start)
            path.cubicTo(QPointF(middle, start.y()), QPointF(middle, end.y()), end)
            scene.addPath(path, QPen(QColor("#8b5b4e"), 2))
            direction = 1 if left_to_right else -1
            tip = QPainterPath(QPointF(end.x() - 6 * direction, end.y() - 4))
            tip.lineTo(end)
            tip.lineTo(end.x() - 6 * direction, end.y() + 4)
            scene.addPath(tip, QPen(QColor(EMBER), 1.4))
            if quantity is not None:
                factor = scene.addSimpleText(f"×{quantity}", font(10, True))
                factor.setBrush(QColor(GOLD))
                factor.setPos(middle - 7, (start.y() + end.y()) / 2 - 17)
        scene.setSceneRect(scene.itemsBoundingRect().adjusted(-20, -21, 20, 21))
        self.fit()

    def animate(self, order, reduced=False):
        self.timer.stop()
        for node, color in self.nodes.values():
            node.setBrush(QColor("#2a2228"))
            node.setPen(QPen(color.darker(135), 1.3))
        self.steps = iter(order)
        if reduced:
            for key in self.steps:
                self._highlight(key)
        else:
            self._step()
            self.timer.start()

    def _highlight(self, key):
        if key in self.nodes:
            node, _ = self.nodes[key]
            node.setBrush(QColor("#58372b"))
            node.setPen(QPen(QColor(EMBER), 2))

    def _step(self):
        key = next(self.steps, None)
        if key is None:
            self.timer.stop()
        else:
            self._highlight(key)
