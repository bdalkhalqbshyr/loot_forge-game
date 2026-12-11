"""Reusable Qt controls, selected states, charts and the drag-and-drop pack."""

from html import escape

from PySide6.QtCore import QByteArray, QEasingCurve, QMimeData, QRectF, Qt, QVariantAnimation, Signal
from PySide6.QtGui import QColor, QDrag, QIcon, QPainter, QPen
from PySide6.QtWidgets import (
    QApplication, QComboBox, QFrame, QHBoxLayout, QLabel, QListWidget, QListWidgetItem, QProgressBar,
    QPushButton, QScrollArea, QSizePolicy, QToolTip, QVBoxLayout, QWidget,
)

from gui.art import icon
from gui.theme import EMBER, GOLD, LINE, MINT, MUTED, TEXT, font, rarity_color


def label(text="", role="", wrap=False):
    widget = QLabel(text)
    widget.setTextFormat(Qt.TextFormat.PlainText)
    widget.setProperty("role", role)
    widget.setWordWrap(wrap)
    return widget


def button(text, callback=None, primary=False, tip=None):
    widget = QPushButton(text)
    widget.setCursor(Qt.CursorShape.PointingHandCursor)
    if primary:
        widget.setProperty("primary", True)
    if callback:
        widget.clicked.connect(callback)
    if tip:
        widget.setToolTip(tip)
    return widget


def combo(items=()):
    widget = QComboBox()
    for text, key in items:
        widget.addItem(text, key)
    return widget


def replace_combo(widget, items, preferred=None):
    if preferred is None:
        preferred = widget.currentData()
    previous = widget.blockSignals(True)
    widget.clear()
    for text, key in items:
        widget.addItem(text, key)
    index = widget.findData(preferred)
    widget.setCurrentIndex(index if index >= 0 else 0)
    widget.blockSignals(previous)


def row(*widgets, gap=8):
    layout = QHBoxLayout()
    layout.setSpacing(gap)
    for widget in widgets:
        if widget is None:
            layout.addStretch()
        else:
            layout.addWidget(widget)
    return layout


def card(title=None):
    frame = QFrame()
    frame.setObjectName("card")
    layout = QVBoxLayout(frame)
    layout.setContentsMargins(15, 13, 15, 13)
    layout.setSpacing(9)
    if title:
        layout.addWidget(label(title, "title"))
    return frame, layout


def clear(layout):
    while layout.count():
        entry = layout.takeAt(0)
        if entry.widget():
            entry.widget().deleteLater()


def scroller(child):
    area = QScrollArea()
    area.setWidgetResizable(True)
    area.setWidget(child)
    area.viewport().setStyleSheet("background: #1b191d;")
    area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    return area


def progress():
    bar = QProgressBar()
    bar.setTextVisible(False)
    return bar


def delta_text(delta):
    return "  ·  ".join(f"{title} {value:+g}" for title, value in (
        ("ATK", delta.total_attack), ("DEF", delta.total_defense), ("HP", delta.total_health),
        ("SPD", delta.speed), ("CRIT", delta.critical_chance),
    ) if value) or "No change to your stats"


def item_tip(item, compare=None):
    text = f"<b>{escape(item.name)}</b><br>{escape(item.rarity)} {escape(item.item_type)}"
    if item.description:
        text += f"<br><br>{escape(item.description)}"
    text += f"<br><br>{item.weight} weight · {item.price} gold"
    if compare is not None:
        text += f"<br>{escape(delta_text(compare))}"
    return text


class ItemList(QListWidget):
    """List rows keyed by domain ID so refresh can preserve selection."""

    def __init__(self, accessible_name):
        super().__init__()
        self.setAccessibleName(accessible_name)
        self.setIconSize(icon_size())
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setTextElideMode(Qt.TextElideMode.ElideRight)

    @property
    def key(self):
        entry = self.currentItem()
        return entry.data(Qt.ItemDataRole.UserRole) if entry is not None else None

    def populate(self, entries, empty):
        preferred = self.key
        previous = self.blockSignals(True)
        self.clear()
        for key, text, item, tip in entries:
            entry = QListWidgetItem(text)
            entry.setData(Qt.ItemDataRole.UserRole, key)
            if item:
                entry.setIcon(QIcon(icon(item)))
                entry.setForeground(rarity_color(item))
            entry.setToolTip(tip or text)
            self.addItem(entry)
            if key == preferred:
                self.setCurrentItem(entry)
        if not self.count():
            entry = QListWidgetItem(empty)
            entry.setFlags(Qt.ItemFlag.NoItemFlags)
            entry.setForeground(QColor(MUTED))
            self.addItem(entry)
        elif self.currentRow() < 0:
            self.setCurrentRow(0)
        self.blockSignals(previous)


def icon_size():
    from PySide6.QtCore import QSize
    return QSize(34, 34)


class Meter:
    """Animate a stat integer or a progress-bar value using Qt's event loop."""

    def __init__(self, owner, render):
        self.animation = QVariantAnimation(owner)
        self.animation.setDuration(260)
        self.animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.animation.valueChanged.connect(self._render)
        self.value = None
        self.render = render

    def _render(self, value):
        self.value = round(value)
        self.render(self.value)

    def update(self, value, reduced):
        if self.animation.state() == QVariantAnimation.State.Running and self.animation.endValue() == value and not reduced:
            return
        self.animation.stop()
        if self.value is None or value == self.value or reduced:
            self._render(value)
        else:
            self.animation.setStartValue(self.value)
            self.animation.setEndValue(value)
            self.animation.start()


class InventoryGrid(QWidget):
    """Paint inventory slots and emit user intent for selection or movement."""

    selected = Signal(int)
    moved = Signal(int, int)
    inspect = Signal(int)
    MIME = "application/x-lootforge-slot"

    def __init__(self):
        super().__init__()
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setAcceptDrops(True)
        self.setAccessibleName("Inventory grid. Use arrow keys to select a slot.")
        self.slots = ()
        self.visible_slots = set()
        self.columns = 5
        self.selection = 0
        self.hover = self.drag_target = -1
        self.start = None
        self.tooltips = ()

    def set_slots(self, slots, visible_slots, tooltips):
        self.slots = slots
        self.visible_slots, self.tooltips = visible_slots, tooltips
        rows = (len(slots) + self.columns - 1) // self.columns
        self.setMinimumHeight(max(230, rows * 64))
        self.update()

    def rect_for(self, slot):
        width = self.width() / self.columns
        return QRectF(slot % self.columns * width + 4, slot // self.columns * 64 + 4, width - 8, 56)

    def slot_at(self, point):
        col, row_index = int(point.x() // (self.width() / self.columns)), int(point.y() // 64)
        index = row_index * self.columns + col
        if 0 <= col < self.columns and 0 <= index < len(self.slots) and self.rect_for(index).contains(point):
            return index
        return -1

    def select(self, index):
        if 0 <= index < len(self.slots):
            self.selection = index
            self.selected.emit(index)
            self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        for index, slot in enumerate(self.slots):
            box = self.rect_for(index)
            active = index in (self.selection, self.drag_target)
            if slot and index not in self.visible_slots:
                p.setOpacity(.26)
            color = rarity_color(slot.item) if slot else QColor(LINE)
            fill = QColor("#302425" if active else "#242025" if index == self.hover else "#171519")
            if slot:
                glow = QColor(color)
                glow.setAlpha(25 if not active else 53)
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(glow)
                p.drawRoundedRect(box.adjusted(-2, -2, 2, 2), 8, 8)
            p.setPen(QPen(QColor(EMBER) if active else color.darker(170) if slot else color, 1.25))
            p.setBrush(fill)
            p.drawRoundedRect(box, 7, 7)
            if slot:
                image = icon(slot.item)
                p.drawPixmap(QRectF(box.left() + 6, box.top() + 10, 34, 34), image, QRectF(image.rect()))
                p.setFont(font(11, True))
                p.setPen(color)
                p.drawText(QRectF(box.left() + 42, box.top() + 5, box.width() - 46, 28),
                           Qt.TextFlag.TextWordWrap, slot.item.name)
                p.setFont(font(11))
                p.setPen(QColor(MUTED))
                p.drawText(QRectF(box.left() + 42, box.top() + 35, box.width() - 46, 16), f"×{slot.quantity}")
            else:
                p.setFont(font(10))
                p.setPen(QColor("#81716d"))
                p.drawText(box, Qt.AlignmentFlag.AlignCenter, f"{index + 1:02}")
            p.setOpacity(1)
        p.end()

    def mousePressEvent(self, event):
        index = self.slot_at(event.position())
        if index >= 0 and event.button() == Qt.MouseButton.LeftButton:
            self.start = event.position()
            self.select(index)

    def mouseReleaseEvent(self, event):
        self.start = None

    def mouseDoubleClickEvent(self, event):
        index = self.slot_at(event.position())
        if index >= 0:
            self.inspect.emit(index)

    def mouseMoveEvent(self, event):
        index = self.slot_at(event.position())
        if index != self.hover:
            self.hover = index
            self.setToolTip(self.tooltips[index] if index >= 0 else "")
            QToolTip.hideText()
            self.update()
        if self.start is None or not event.buttons() & Qt.MouseButton.LeftButton:
            return
        if (event.position() - self.start).manhattanLength() < QApplication.startDragDistance():
            return
        source = self.slot_at(self.start)
        self.start = None
        if source < 0 or self.slots[source] is None or source not in self.visible_slots:
            return
        mime = QMimeData()
        mime.setData(self.MIME, QByteArray(str(source).encode()))
        drag = QDrag(self)
        drag.setMimeData(mime)
        drag.setPixmap(icon(self.slots[source].item).scaled(44, 44, Qt.AspectRatioMode.KeepAspectRatio))
        drag.exec(Qt.DropAction.MoveAction)

    def leaveEvent(self, event):
        self.hover = -1
        self.update()

    def dragEnterEvent(self, event):
        if event.source() is self and event.mimeData().hasFormat(self.MIME):
            event.acceptProposedAction()

    def dragMoveEvent(self, event):
        self.drag_target = self.slot_at(event.position())
        if self.drag_target >= 0:
            event.acceptProposedAction()
        self.update()

    def dragLeaveEvent(self, event):
        self.drag_target = -1
        self.update()

    def dropEvent(self, event):
        target = self.slot_at(event.position())
        self.drag_target = -1
        if event.source() is self and target >= 0:
            source = int(bytes(event.mimeData().data(self.MIME)))
            if source != target:
                self.select(target)
                self.moved.emit(source, target)
                event.acceptProposedAction()
        self.update()

    def keyPressEvent(self, event):
        movement = {Qt.Key.Key_Left: -1, Qt.Key.Key_Right: 1,
                    Qt.Key.Key_Up: -self.columns, Qt.Key.Key_Down: self.columns}
        if event.key() in movement:
            self.select(self.selection + movement[event.key()])
        elif event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter, Qt.Key.Key_Space):
            self.inspect.emit(self.selection)
        else:
            super().keyPressEvent(event)


class BarChart(QWidget):
    """Draw labeled values and a shared horizontal scale."""

    def __init__(self, empty="No data to chart"):
        super().__init__()
        self.rows = ()
        self.empty = empty
        self.setMinimumHeight(124)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    def set_rows(self, rows):
        self.rows = tuple(rows)
        self.setAccessibleName("; ".join(f"{title} {value:g} {unit}" for title, value, _, unit in self.rows))
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setFont(font(13))
        if not self.rows:
            p.setPen(QColor(MUTED))
            p.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, self.empty)
        else:
            maximum = max(1e-9, *(value for _, value, _, _ in self.rows))
            name_width = min(122, self.width() * .34)
            length = max(1, self.width() - name_width - 68)
            band = min(42, (self.height() - 8) / len(self.rows))
            for index, (title, value, color, unit) in enumerate(self.rows):
                y = 4 + band * index
                flags = Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
                p.setPen(QColor(MUTED))
                p.drawText(QRectF(2, y, name_width - 6, band), flags, title)
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(QColor("#392d32"))
                p.drawRoundedRect(QRectF(name_width, y + band * .32, length, band * .36), 4, 4)
                p.setBrush(QColor(color))
                p.drawRoundedRect(QRectF(name_width, y + band * .32, length * value / maximum, band * .36), 4, 4)
                p.setPen(QColor(TEXT))
                text = f"{value:.2f}" if unit == " ms" else f"{value:g}"
                p.drawText(QRectF(name_width + length + 9, y, 62, band), flags, text + unit)
        p.end()
