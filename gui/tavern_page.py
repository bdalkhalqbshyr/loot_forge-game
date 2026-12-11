"""Playable tavern boards rendered with Qt's event loop and original art."""

from PySide6.QtCore import QEasingCurve, QRectF, Qt, QTimer, QVariantAnimation
from PySide6.QtGui import QColor, QKeySequence, QLinearGradient, QPainter, QPen, QPixmap, QShortcut
from PySide6.QtWidgets import (
    QCheckBox, QGridLayout, QHBoxLayout, QPushButton, QSizePolicy, QStackedWidget, QWidget,
)

from gui.art import ROOT, ellipse, line, polygon
from gui.base_page import Page
from gui.components import button, card, label, progress, row
from gui.theme import EMBER, GOLD, MINT, MUTED, font


class GameTile(QPushButton):
    """Paint distinct hidden, revealed, matched and arcade tile states."""

    sprites = {}

    def __init__(self, position, kind):
        super().__init__()
        self.position, self.kind = position, kind
        self.face, self.status = None, "empty"
        self.setMinimumSize(100, 69)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def set_face(self, face, status, enabled):
        self.face, self.status = face, status
        word = face.name if face else {
            "hidden": "face-down card", "empty": "barrel", "foreman": "foreman",
            "hit": "hit", "miss": "miss", "scold": "foreman penalty",
        }.get(status, "goblin")
        self.setAccessibleName(f"{self.position + 1}, {word}" + (", paired" if status == "paired" else ""))
        self.setEnabled(enabled)
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = QRectF(self.rect()).adjusted(1, 1, -1, -1)
        face = self.face
        tint = face.color if face else "#8d675d" if self.kind == "match" else "#766056"
        if self.status in ("paired", "hit"):
            tint = MINT
        if self.status in ("foreman", "scold", "miss"):
            tint = "#f0a294"
        if self.status in ("green", "plum", "moss"):
            tint = "#a8d399"

        fill = QLinearGradient(rect.topLeft(), rect.bottomRight())
        fill.setColorAt(0, QColor("#3f2a31" if self.underMouse() and self.isEnabled() else "#2d2228"))
        fill.setColorAt(1, QColor("#211b22"))
        p.setBrush(fill if not self.isDown() else QColor("#523432"))
        outline = QColor(EMBER) if self.hasFocus() and self.isEnabled() else QColor(tint).darker(140)
        p.setPen(QPen(outline, 1.3))
        p.drawRoundedRect(rect, 8, 8)
        p.setFont(font(11, True))
        p.setPen(QColor(MUTED))
        p.drawText(QRectF(8, 4, 25, 17), str(self.position + 1))
        if face:
            if face.icon not in self.sprites:
                self.sprites[face.icon] = QPixmap(str(ROOT / "gui/assets/items" / f"{face.icon}.png"))
            sprite = self.sprites[face.icon]
            dimension = min(54, self.height() - 27)
            p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
            p.drawPixmap(
                QRectF((self.width() - dimension) / 2, (self.height() - dimension - 19) / 2,
                       dimension, dimension),
                sprite, QRectF(sprite.rect()),
            )
            p.setFont(font(12, True))
            p.setPen(QColor(tint))
            available = max(1, self.width() - 8)
            text = p.fontMetrics().elidedText(face.name, Qt.TextElideMode.ElideRight, available)
            p.drawText(QRectF(4, self.height() - 24, available, 19), Qt.AlignmentFlag.AlignCenter, text)
            if self.status == "paired":
                p.drawText(QRectF(self.width() - 24, 4, 17, 17), "✓")
        else:
            p.save()
            dimension = min(64, self.height() - 12)
            p.translate((self.width() - dimension) / 2, (self.height() - dimension) / 2)
            p.scale(dimension / 64, dimension / 64)
            if self.kind == "match":
                self._chest(p)
            else:
                self._goblin(p)
            p.restore()
        p.end()

    @staticmethod
    def _chest(p):
        polygon(p, [(9, 29), (15, 19), (50, 19), (55, 29), (52, 47), (11, 47)], "#754c46", "#c58f65")
        polygon(p, [(12, 31), (51, 31), (54, 37), (49, 46), (13, 46)], "#2a1d25", "#a97555")
        line(p, [(12, 28), (53, 28)], "#e0ac68", 2)
        for x in (17, 25, 39, 47):
            polygon(p, [(x - 3, 33), (x + 3, 33), (x, 39)], "#ead5ac")
        ellipse(p, (25, 17, 15, 12), "#a76d4e", "#e8b569")
        ellipse(p, (30, 19, 5, 8), "#2e242d")

    def _goblin(self, p):
        role = self.status
        if role == "empty":
            ellipse(p, (9, 44, 46, 8), "#201a21")
            polygon(p, [(17, 24), (47, 24), (44, 47), (20, 47)], "#604348", "#966950")
            ellipse(p, (17, 20, 30, 9), "#835f52", "#aa7a5b")
            for y in (30, 39):
                line(p, [(19, y), (45, y)], "#ae7b58", 2)
            return
        if role in ("miss", "hit", "scold"):
            p.setPen(QColor(GOLD if role == "hit" else "#e89582"))
            p.setFont(font(36, True, True))
            p.drawText(QRectF(0, 0, 64, 62), Qt.AlignmentFlag.AlignCenter,
                       {"hit": "✦", "miss": "×", "scold": "!"}[role])
            return
        if role == "foreman":
            ellipse(p, (16, 16, 34, 36), "#b78069", "#e2b085")
            polygon(p, [(14, 27), (19, 14), (29, 10), (43, 13), (51, 27)], "#898393", "#e0c586")
            polygon(p, [(19, 39), (47, 38), (40, 56), (25, 55)], "#d7c2a5", "#847380")
            line(p, [(22, 33), (28, 34)], "#38242a", 3)
            line(p, [(37, 34), (44, 32)], "#38242a", 3)
            line(p, [(28, 45), (36, 43)], "#693e3b", 2)
            return
        face, shadow = {
            "green": ("#a0b26e", "#64774b"), "plum": ("#b590ae", "#785f7f"), "moss": ("#8db798", "#557b70"),
        }[role]
        polygon(p, [(8, 20), (22, 24), (41, 23), (57, 17), (50, 37), (39, 45), (24, 45), (15, 37)],
                shadow, face)
        ellipse(p, (16, 13, 32, 36), face, shadow)
        polygon(p, [(14, 17), (32, 6), (50, 20), (43, 25), (19, 25)], "#74534c", "#c79064")
        line(p, [(21, 28), (27, 30)], "#36242c", 3)
        line(p, [(39, 29), (44, 27)], "#36242c", 3)
        ellipse(p, (27, 32, 10, 9), shadow)
        line(p, [(23, 40), (29, 45), (38, 44), (43, 39)], "#36242c", 2.7)
        polygon(p, [(25, 42), (29, 42), (28, 48)], "#f0dbaf")
        polygon(p, [(37, 42), (41, 40), (38, 47)], "#f0dbaf")


class GameBoard(QWidget):
    def __init__(self, window, title, instructions, kind, total, columns):
        super().__init__()
        self.window, self.game = window, window.game
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)
        play, play_body = card()
        self.banner = label(title, "title")
        self.metrics = label("", "accent")
        play_body.addLayout(row(self.banner, None, self.metrics))
        grid = QGridLayout()
        grid.setSpacing(8)
        self.tiles = tuple(GameTile(index, kind) for index in range(total))
        self.shortcuts = []
        for index, tile in enumerate(self.tiles):
            grid.addWidget(tile, index // columns, index % columns)
            tile.clicked.connect(lambda _, cell=index: self.choose(cell))
            if kind == "shift":
                self.shortcuts.append(QShortcut(
                    QKeySequence(str(index + 1)), self, lambda cell=index: self.choose(cell),
                    context=Qt.ShortcutContext.WidgetWithChildrenShortcut,
                ))
        play_body.addLayout(grid, 1)
        self.progress = progress()
        play_body.addWidget(self.progress)
        layout.addWidget(play, 7)
        info, self.info = card("How to play")
        info.setMinimumWidth(258)
        self.info.addWidget(label(instructions, "muted", True))
        self.best = label("", "big", True)
        self.info.addWidget(self.best)
        self.feedback = label("", "accent", True)
        self.feedback.setMinimumHeight(44)
        self.feedback.setAccessibleName("Round feedback")
        self.info.addWidget(self.feedback)
        self.info.addStretch(1)
        layout.addWidget(info, 3)

    def record(self, key, score, highest):
        old = self.window.settings.value(key, 0, type=int)
        improved = score > old if highest else old == 0 or score < old
        if improved:
            self.window.settings.setValue(key, score)
            return True
        return False


class MatchBoard(GameBoard):
    RECORD = "tavern/mimic_best"

    def __init__(self, window):
        super().__init__(
            window, "Mimic Match",
            "Reveal two cards at a time. Matching pairs stay face up. Clear the chest in as few turns as you can.",
            "match", 12, 4,
        )
        self.cover_timer = QTimer(self, singleShot=True, interval=900)
        self.cover_timer.timeout.connect(self.cover)
        self.start_button = button("Start round", self.start, primary=True)
        self.info.addWidget(self.start_button)
        self.refresh()

    def refresh(self):
        self.render(self.game.match_view())

    def start(self):
        self.cover_timer.stop()
        self.render(self.game.match_start())
        self.tiles[0].setFocus()

    def choose(self, index):
        view = self.game.match_flip(index)
        self.render(view)
        if view.mismatch and not self.cover_timer.isActive():
            self.cover_timer.start()

    def cover(self):
        self.render(self.game.match_cover())

    def render(self, view):
        best = view.finished and self.record(self.RECORD, view.turns, highest=False)
        record = self.window.settings.value(self.RECORD, 0, type=int)
        self.best.setText(f"Best · {record} turns" if record else "Best · —")
        self.metrics.setText(f"{view.pairs}/{view.total_pairs} pairs  ·  {view.turns} turns")
        self.start_button.setText("New round" if view.started else "Start round")
        self.feedback.setText(view.message + (" New personal best!" if best else ""))
        self.progress.setRange(0, view.total_pairs)
        self.progress.setValue(view.pairs)
        for tile, (face, state) in zip(self.tiles, view.cards):
            tile.set_face(face, state, view.started and not view.mismatch and state == "hidden")


class ShiftBoard(GameBoard):
    RECORD = "tavern/goblin_best"
    PRACTICE_RECORD = "tavern/goblin_practice_best"

    def __init__(self, window):
        super().__init__(
            window, "Goblin Shift",
            "Strike the goblin before it ducks. Leave the bearded foreman alone. Use keys 1–9 or click a tile. "
            "Practice mode lets you advance each wave yourself.",
            "shift", 9, 3,
        )
        self.wave_timer = QTimer(self, singleShot=True)
        self.wave_timer.timeout.connect(self.advance)
        self.clock = QVariantAnimation(self)
        self.clock.valueChanged.connect(self.progress.setValue)
        self.clock.setEasingCurve(QEasingCurve.Type.Linear)
        self.practice = QCheckBox("Untimed practice")
        self.practice.toggled.connect(self.change_practice)
        self.info.addWidget(self.practice)
        self.next_button = button("Next wave", self.advance)
        self.info.addWidget(self.next_button)
        self.stop_button = button("End shift", self.stop)
        self.info.addWidget(self.stop_button)
        self.start_button = button("Start shift", self.start, primary=True)
        self.info.addWidget(self.start_button)
        self.refresh()

    def change_practice(self):
        self.refresh()

    def refresh(self):
        self.render(self.game.shift_view())

    def showEvent(self, event):
        super().showEvent(event)
        view = self.game.shift_view()
        if view.state == "playing":
            self.start_button.setFocus()
        if not self.wave_timer.isActive():
            self.schedule(view)

    def hideEvent(self, event):
        self.wave_timer.stop()
        self.clock.stop()
        super().hideEvent(event)

    def schedule(self, view):
        self.wave_timer.stop()
        self.clock.stop()
        if view.state != "playing" or view.practice or not self.isVisible():
            return
        duration = min(300, view.delay_ms) if view.resolved else view.delay_ms
        self.wave_timer.start(duration)
        if not self.window.reduced_motion:
            self.progress.setRange(0, 1000)
            self.clock.setDuration(duration)
            self.clock.setStartValue(1000)
            self.clock.setEndValue(0)
            self.clock.start()

    def start(self):
        view = self.game.shift_start(self.practice.isChecked())
        self.render(view)
        self.schedule(view)
        self.start_button.setFocus()

    def stop(self):
        view = self.game.shift_stop()
        self.schedule(view)
        self.render(view)

    def advance(self):
        view = self.game.shift_next_wave()
        self.render(view)
        self.schedule(view)

    def choose(self, index):
        view = self.game.shift_view()
        if view.state == "playing" and not view.resolved:
            view = self.game.shift_strike(index)
            self.render(view)
            self.schedule(view)
            self.start_button.setFocus()

    def render(self, view):
        if self.window.reduced_motion and self.clock.state() == QVariantAnimation.State.Running:
            self.clock.stop()
        practice = view.practice if view.state == "playing" else self.practice.isChecked()
        key = self.PRACTICE_RECORD if practice else self.RECORD
        personal_best = view.state == "finished" and practice == view.practice and self.record(key, view.score, highest=True)
        best = self.window.settings.value(key, 0, type=int)
        self.best.setText(f"{'Practice best' if practice else 'Best'} · {best} pts")
        self.metrics.setText(f"Wave {view.wave}/{view.total_waves}  ·  {view.score} pts  ·  Streak {view.streak}")
        self.feedback.setText(view.message + (" New personal best!" if personal_best else ""))
        self.practice.setEnabled(view.state != "playing")
        self.stop_button.setVisible(view.state == "playing")
        self.next_button.setVisible(view.state == "playing" and view.practice)
        self.next_button.setText("Finish shift" if view.wave == view.total_waves else "Next wave")
        self.start_button.setText("Restart shift" if view.state == "playing" else "Play again" if view.state == "finished" else "Start shift")
        if view.practice or self.window.reduced_motion or view.state != "playing":
            self.progress.setRange(0, view.total_waves)
            self.progress.setValue(view.wave)
        for tile, target in zip(self.tiles, view.tiles):
            tile.set_face(None, target, view.state == "playing" and not view.resolved)


class TavernPage(Page):
    def __init__(self, window):
        super().__init__(window, "The Soot & Spoon", "Take a break at the guild tavern. The pantry has other plans.")
        self.tabs = []
        self.boards = QStackedWidget()
        self.match = MatchBoard(window)
        self.shift = ShiftBoard(window)
        for index, (title, board) in enumerate((("Mimic Match", self.match), ("Goblin Shift", self.shift))):
            control = button(title, lambda _, index=index: self.select(index))
            control.setCheckable(True)
            control.setProperty("nav", True)
            self.tabs.append(control)
            self.boards.addWidget(board)
        self.layout.addLayout(row(*self.tabs, None))
        self.layout.addWidget(self.boards, 1)
        self.select(0)

    def select(self, index):
        self.boards.setCurrentIndex(index)
        for tab_index, tab in enumerate(self.tabs):
            tab.setChecked(tab_index == index)
        self.refresh()

    def refresh(self):
        self.boards.currentWidget().refresh()
