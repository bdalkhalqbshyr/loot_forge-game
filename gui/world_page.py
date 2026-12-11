"""Ashwild desktop page, first-person input, and renderer-independent HUD."""

from dataclasses import replace as with_changes
from math import atan2, cos, degrees, floor, hypot, pi, sin
from pathlib import Path

from PySide6.QtCore import QElapsedTimer, QEvent, QPointF, QRectF, Qt, QTimer, QUrl
from PySide6.QtGui import QColor, QCursor, QPainter, QPen, QPolygonF, QVector3D
from PySide6.QtWidgets import QMessageBox, QSizePolicy, QWidget

from gui.art import icon
from gui.base_page import Page
from gui.components import button, row
from gui.theme import EMBER, GOLD, MUTED, TEXT, font
from gui.village_dialogue import VillagerDialog
from gui.world_colors import BLOCK_COLORS
from systems.errors import GameError
from systems.wildlands_system import Input
from systems.world_terrain import Block, chunk_at


KEY = Qt.Key
MOVEMENT = (KEY.Key_W, KEY.Key_A, KEY.Key_S, KEY.Key_D, KEY.Key_Space, KEY.Key_Shift, KEY.Key_Q,
            KEY.Key_Left, KEY.Key_Right, KEY.Key_Up, KEY.Key_Down)


class WorldViewport(QWidget):
    def __init__(self, page, fallback):
        super().__init__()
        self.page, self.game = page, page.game
        self.keys = set()
        self.captured = False
        self.system_cursor = False
        self.quick = None
        self.chunks = self.creatures = self.residents = None
        self.messages = []
        self.world_id = None
        self.map_key = None
        self.tiles = ()
        self.pending = set()
        self.primary_held = False
        self.primary_time = 0.
        self.beacon_render = None
        self.bob_phase = self.bob_amount = 0.
        self.last_pos = None
        self.fallback = SoftwareWorld(self)
        self.hud = ExpeditionHUD(self)
        self.setMinimumHeight(340)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setAccessibleName("Ashwild play area")
        self._prepare_input(self.fallback)
        if not fallback:
            self._load_3d()

    def _prepare_input(self, widget):
        widget.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        widget.setMouseTracking(True)
        widget.installEventFilter(self)

    def _load_3d(self):
        try:
            from PySide6.QtQuickWidgets import QQuickWidget
            from gui.voxel_mesh import Chunks, Creatures, Residents
        except ImportError as error:
            self.messages.append(str(error))
            return
        self.chunks = Chunks(self)
        self.creatures = Creatures(self)
        self.residents = Residents(self)
        self.quick = QQuickWidget(self)
        self.quick.setClearColor(QColor("#9ac9d0"))
        self.quick.setResizeMode(QQuickWidget.ResizeMode.SizeRootObjectToView)
        self.quick.rootContext().setContextProperty("voxelChunks", self.chunks)
        self.quick.rootContext().setContextProperty("worldCreatures", self.creatures)
        self.quick.rootContext().setContextProperty("worldResidents", self.residents)
        self.quick.statusChanged.connect(self._status)
        self.quick.sceneGraphError.connect(self._error)
        self._prepare_input(self.quick)
        self.quick.setSource(QUrl.fromLocalFile(str(Path(__file__).with_name("qml") / "Ashwild.qml")))
        self._status(self.quick.status())

    @property
    def active_3d(self):
        return self.quick is not None and self.quick.rootObject() is not None and not self.quick.isHidden()

    def _status(self, status):
        if status.name == "Ready":
            self.fallback.hide()
            self.quick.show()
            self.hud.raise_()
        elif status.name == "Error":
            self._error(None, "\n".join(error.toString() for error in self.quick.errors()))

    def _error(self, _, message):
        self.messages.append(message)
        self.free_mouse()
        self.quick.hide()
        self.fallback.show()
        self.hud.raise_()

    def resizeEvent(self, event):
        self.fallback.setGeometry(self.rect())
        self.hud.setGeometry(self.rect())
        if self.quick is not None:
            self.quick.setGeometry(self.rect())
        super().resizeEvent(event)

    def focus_play(self):
        canvas = self.quick if self.active_3d else self.fallback
        canvas.setFocus(Qt.FocusReason.OtherFocusReason)

    def free_mouse(self):
        self.keys.clear()
        self.primary_held = False
        if self.captured:
            canvas = self.quick if self.active_3d else self.fallback
            if QWidget.mouseGrabber() is canvas:
                canvas.releaseMouse()
            canvas.unsetCursor()
        self.captured = self.system_cursor = False
        self.hud.update()

    def _capture(self, widget):
        from PySide6.QtWidgets import QApplication
        self.captured = True
        self.system_cursor = QApplication.platformName() not in ("offscreen", "minimal")
        if self.system_cursor:
            widget.grabMouse()
            widget.setCursor(Qt.CursorShape.BlankCursor)
            QCursor.setPos(widget.mapToGlobal(widget.rect().center()))

    def eventFilter(self, obj, event):
        kind = event.type()
        if kind == QEvent.Type.KeyPress:
            key = event.key()
            if key == KEY.Key_Escape:
                self.free_mouse()
                return True
            if key in MOVEMENT:
                self.keys.add(key)
                return True
            if event.isAutoRepeat():
                return super().eventFilter(obj, event)
            if key in (KEY.Key_1, KEY.Key_2, KEY.Key_3):
                self.game.world_select(key - KEY.Key_1)
                self.page.render()
                return True
            if key == KEY.Key_M:
                self.page.window.toggle_map()
                return True
            if key == KEY.Key_I:
                self.page.window.toggle_world_inventory()
                return True
            if key == KEY.Key_T:
                self.page.talk()
                return True
            if key == KEY.Key_J:
                self.page.window.navigate("Quests")
                return True
            if key == KEY.Key_V:
                forward, across = self.direction_keys()
                self.page.command(lambda: self.game.world_dodge(forward, across))
                return True
            action = {KEY.Key_G: self.game.world_light, KEY.Key_F: self.game.world_strike, KEY.Key_E: self.game.world_mine,
                      KEY.Key_R: self.game.world_drink, KEY.Key_B: self.game.world_place}.get(key)
            if action:
                self.page.command(action)
                return True
        elif kind == QEvent.Type.KeyRelease and event.key() in MOVEMENT:
            if not event.isAutoRepeat():
                self.keys.discard(event.key())
            return True
        elif kind == QEvent.Type.MouseButtonPress:
            self.focus_play()
            if event.button() == Qt.MouseButton.LeftButton:
                if not self.captured and self.active_3d:
                    self._capture(obj)
                else:
                    self.primary_held = True
                    self.primary_time = .49
                    self.page.command(self.game.world_primary)
                return True
            if event.button() == Qt.MouseButton.RightButton:
                self.page.command(self.game.world_place)
                return True
        elif kind == QEvent.Type.MouseButtonRelease and event.button() == Qt.MouseButton.LeftButton:
            self.primary_held = False
            return True
        elif kind == QEvent.Type.MouseMove and self.captured:
            center = obj.rect().center()
            delta = event.position() - QPointF(center)
            if delta.manhattanLength() > 1:
                self.game.world_look(delta.x() * .0034, -delta.y() * .0034)
                if self.system_cursor:
                    QCursor.setPos(obj.mapToGlobal(center))
                self.page.render()
            return True
        elif kind == QEvent.Type.Wheel and event.angleDelta().y():
            chosen = self.game.world_view().selected - (1 if event.angleDelta().y() > 0 else -1)
            self.game.world_select(chosen % 3)
            self.page.render()
            return True
        elif kind in (QEvent.Type.FocusOut, QEvent.Type.WindowDeactivate):
            self.free_mouse()
        return super().eventFilter(obj, event)

    def direction_keys(self):
        held = self.keys
        return int(KEY.Key_W in held) - int(KEY.Key_S in held), int(KEY.Key_D in held) - int(KEY.Key_A in held)

    def repeat_primary(self, dt):
        if self.primary_held:
            self.primary_time -= dt
            if self.primary_time <= 0:
                self.primary_time = .49
                self.page.command(self.game.world_primary)

    def inputs(self, dt):
        if self.system_cursor:
            # Some native Qt surfaces coalesce mouse moves while a widget owns the cursor.
            center = self.quick.mapToGlobal(self.quick.rect().center())
            delta = QCursor.pos() - center
            if delta.manhattanLength() > 1:
                self.game.world_look(delta.x() * .0034, -delta.y() * .0034)
                QCursor.setPos(center)
        held = self.keys
        yaw = (int(KEY.Key_Right in held) - int(KEY.Key_Left in held)) * dt * 2.1
        pitch = (int(KEY.Key_Up in held) - int(KEY.Key_Down in held)) * dt * 1.5
        if yaw or pitch:
            self.game.world_look(yaw, pitch)
        forward, across = self.direction_keys()
        return Input(forward, across, KEY.Key_Shift in held, KEY.Key_Space in held, KEY.Key_Q in held)

    def _stream(self, x, z, changed, replace):
        from gui.voxel_mesh import terrain_geometry
        center_x, center_z = chunk_at(x, z)
        wanted = {(i, j) for i in range(center_x - 2, center_x + 3) for j in range(center_z - 2, center_z + 3)}
        self.chunks.keep(set() if replace else wanted)
        self.pending.intersection_update(wanted)
        self.pending.update(wanted - self.chunks.keys)
        self.pending.update(changed & wanted)
        ordered = sorted(self.pending, key=lambda chunk: (
            abs(chunk[0] - center_x) + abs(chunk[1] - center_z),
            chunk[1], chunk[0],
        ))
        for chunk in ordered[:1]:
            self.chunks.put(chunk, terrain_geometry(chunk, self.game.world_faces(chunk)))
            self.pending.discard(chunk)

    def draw_view(self, data, materials, weapon):
        x, y, z, yaw, pitch = data.pose
        identity, changed, version = self.game.world_render_changes()
        replace = identity != self.world_id
        self.world_id = identity
        cache_key = identity, floor(x), floor(z), version
        if self.map_key != cache_key:
            self.map_key = cache_key
            self.tiles = self.game.world_map(floor(x), floor(z), 9)
        if self.active_3d:
            self._stream(x, z, changed, replace)
            root = self.quick.rootObject()
            walked = hypot(x - self.last_pos[0], z - self.last_pos[1]) if self.last_pos else 0.
            self.last_pos = (x, z)
            self.bob_phase = (self.bob_phase + min(walked, .55) * 6.) % (2 * pi)
            amount = min(1, walked * 13)
            self.bob_amount += (amount - self.bob_amount) * .29
            bounce = 0. if self.page.window.reduced_motion else self.bob_amount * sin(self.bob_phase)
            root.setProperty("player", QVector3D(x * 100, (y + 1.57) * 100 + bounce * 2.4, z * 100))
            root.setProperty("sway", bounce)
            root.setProperty("combo", data.combo)
            root.setProperty("sidestep", data.dodging and not self.page.window.reduced_motion)
            if data.beacons != self.beacon_render:
                self.beacon_render = data.beacons
                root.setProperty("beaconSignals", [
                    {"x": x * 100 + 50, "y": (y + 1) * 100, "z": z * 100 + 50, "lit": lit}
                    for x, y, z, lit in data.beacons])
            root.setProperty("heading", degrees(yaw))
            root.setProperty("pitch", degrees(pitch))
            root.setProperty("daylight", data.daylight)
            root.setProperty("peaceful", data.peaceful)
            root.setProperty("swing", data.swing)
            root.setProperty("guard", data.guard)
            root.setProperty("carrying", weapon is not None)
            root.setProperty("bladeColor", QColor("#a77e58" if weapon and "wooden" in weapon.name.casefold() else "#aaa9a6"))
            root.setProperty("showTarget", data.selected_block is not None and not data.target and not data.nearby_resident)
            if data.selected_block is not None:
                root.setProperty("target", QVector3D(*((coordinate + .5) * 100 for coordinate in data.selected_block)))
            self.creatures.show(data.foes)
            visible = data.residents
            if self.page.conversation is not None:
                key = self.page.conversation.profile.key
                visible = tuple(
                    with_changes(person, pose=(*person.pose[:3], atan2(x - person.pose[0], person.pose[2] - z)),
                                 stride=0.) if person.key == key else person for person in visible
                )
            self.residents.show(visible)
        else:
            self.fallback.frame = data
            self.fallback.update()
        self.hud.frame = data
        self.hud.materials = materials
        self.hud.update()


class SoftwareWorld(QWidget):
    """The same live expedition viewed from above when 3D cannot initialize."""

    def __init__(self, viewport):
        super().__init__(viewport)
        self.viewport = viewport
        self.frame = None

    def paintEvent(self, event):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor("#172b31"))
        if self.frame is None:
            return
        x, _, z, yaw, _ = self.frame.pose
        size = min(self.width() / 19, self.height() / 15.4)
        cx, cy = self.width() / 2, self.height() / 2
        def at(unit_x, unit_z):
            return QPointF(cx + (unit_x - x) * size, cy + (unit_z - z) * size)
        for xx, zz, height, _, block in self.viewport.tiles:
            pos = at(xx, zz)
            color = QColor(*BLOCK_COLORS[block])
            if block != Block.WATER:
                color = color.darker(110 - height * 2)
            p.fillRect(QRectF(pos.x(), pos.y(), size - .9, size - .9), color)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        if (target := self.frame.selected_block) and not self.frame.target:
            top = at(target[0], target[2])
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.setPen(QPen(QColor(GOLD), 2))
            p.drawRect(QRectF(top.x(), top.y(), size - 1, size - 1))
        for xx, _, zz, lit in self.frame.beacons:
            point = at(xx + .5, zz + .5)
            p.setBrush(QColor("#ffca5e" if lit else "#826758"))
            p.setPen(QPen(QColor("#684c47"), 1))
            p.drawEllipse(point, 6, 6)
        for foe in self.frame.foes:
            pos = at(foe.pose[0], foe.pose[2])
            fill = "#d96653" if foe.winding_up else {"moss": "#a8c96d", "cinder": "#d58b6c", "warden": "#9cacc4", "bellkeeper": "#c98ca4"}[foe.kind]
            p.setBrush(QColor(fill))
            p.setPen(QPen(QColor("#2e2834"), 2))
            p.drawRoundedRect(QRectF(pos.x() - 9, pos.y() - 9, 18, 18), 4, 4)
        for person in self.frame.residents:
            pos = at(person.pose[0], person.pose[2])
            p.setBrush(QColor(person.coat))
            p.setPen(QPen(QColor("#f0d6a2"), 1.5))
            p.drawEllipse(pos, 7, 7)
        p.setPen(QPen(QColor("#ffdf98"), 2))
        p.drawLine(QPointF(cx, cy), at(x + sin(yaw) * 3, z - cos(yaw) * 3))
        heading = QPointF(sin(yaw), -cos(yaw))
        side = QPointF(-heading.y(), heading.x())
        center = QPointF(cx, cy)
        p.setBrush(QColor("#ffe8ad"))
        p.drawPolygon(QPolygonF([center + heading * 14, center - heading * 8 + side * 7, center - heading * 8 - side * 7]))
        p.end()


class ExpeditionHUD(QWidget):
    def __init__(self, viewport):
        super().__init__(viewport)
        self.viewport = viewport
        self.frame = None
        self.materials = ()
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

    @staticmethod
    def _plate(p, rect):
        p.setPen(QPen(QColor("#8d725f"), .8))
        p.setBrush(QColor(27, 24, 29, 228))
        p.drawRoundedRect(rect, 8, 8)

    @staticmethod
    def _text(p, x, y, text, color, size, bold=False):
        p.setFont(font(size, bold))
        p.setPen(QColor(color))
        p.drawText(QPointF(x, y), text)

    @staticmethod
    def _bar(p, x, y, width, height, progress, color):
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor("#42343c"))
        p.drawRoundedRect(QRectF(x, y, width, height), 3, 3)
        if progress > 0:
            p.setBrush(QColor(color))
            p.drawRoundedRect(QRectF(x, y, width * min(1, progress), height), 3, 3)

    def _minimap(self, p, panel, frame):
        span = (panel.width() - 16) / 19
        x, _, z, yaw, _ = frame.pose
        corner_x, corner_z = floor(x) - 9, floor(z) - 9
        for xx, zz, _, _, block in self.viewport.tiles:
            position = QRectF(panel.x() + 8 + (xx - corner_x) * span, panel.y() + 24 + (zz - corner_z) * span, span + .1, span + .1)
            p.fillRect(position, QColor(*BLOCK_COLORS[block]))
        for _, xx, zz, visited in frame.markers:
            dx, dz = xx - corner_x, zz - corner_z
            if 0 <= dx < 19 and 0 <= dz < 19:
                p.fillRect(QRectF(panel.x() + 8 + dx * span, panel.y() + 24 + dz * span, span, span), QColor(MUTED if visited else GOLD))
        for _, xx, zz, color, _ in frame.villages:
            dx, dz = xx - corner_x, zz - corner_z
            if 0 <= dx < 19 and 0 <= dz < 19:
                size = span * 1.3
                p.fillRect(QRectF(panel.x() + 8 + dx * span, panel.y() + 24 + dz * span, size, size), QColor(color))
        for npc in frame.residents:
            dx, dz = npc.pose[0] - corner_x, npc.pose[2] - corner_z
            if 0 <= dx < 19 and 0 <= dz < 19:
                p.fillRect(QRectF(panel.x() + 8 + dx * span, panel.y() + 24 + dz * span, 3, 3), QColor("#ffe1a6"))
        for xx, _, zz, lit in frame.beacons:
            dx, dz = xx - corner_x, zz - corner_z
            if lit and 0 <= dx < 19 and 0 <= dz < 19:
                p.fillRect(QRectF(panel.x() + 8 + dx * span, panel.y() + 24 + dz * span, span, span), QColor("#ffce7f"))
        for foe in frame.foes:
            dx, dz = foe.pose[0] - corner_x, foe.pose[2] - corner_z
            if 0 <= dx < 19 and 0 <= dz < 19:
                p.fillRect(QRectF(panel.x() + 8 + dx * span, panel.y() + 24 + dz * span, 3.5, 3.5), QColor("#f08071"))
        dx, dz = x - corner_x, z - corner_z
        cx, cy = panel.x() + 8 + dx * span, panel.y() + 24 + dz * span
        p.setPen(QPen(QColor("#fff2ce"), 1.8))
        p.drawLine(QPointF(cx, cy), QPointF(cx + sin(yaw) * 8, cy - cos(yaw) * 8))

    def paintEvent(self, event):
        if self.frame is None:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        frame = self.frame
        x, _, z, yaw, _ = frame.pose
        w, h = self.width(), self.height()
        if frame.hurt > 0:
            p.setPen(QPen(QColor(242, 100, 84, int(frame.hurt * 420)), 9))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawRect(QRectF(4, 4, w - 8, h - 8))
        locator = QRectF(13, 13, 241, 76)
        self._plate(p, locator)
        self._text(p, 26, 35, frame.zone, TEXT, 18, True)
        self._text(p, 26, 54, f"{floor(x):+d}, {floor(z):+d}   ·   {frame.explored}/{len(frame.markers)} landmarks", GOLD, 12)
        unfound = [entry for entry in frame.markers if not entry[3]]
        closest_villages = [(name, xx, zz, discovered) for name, xx, zz, _, discovered in frame.villages if not discovered]
        if closest_villages and frame.quest is None and frame.explored == 0:
            unfound = [min(closest_villages, key=lambda entry: hypot(x - entry[1], z - entry[2]))]
        if frame.quest and frame.quest.location:
            xx, zz = frame.quest.location
            goal = next((entry[0] for entry in frame.markers if entry[1:3] == (xx, zz)), "Objective")
            unfound = [(goal, xx, zz, False)]
        if unfound:
            name, xx, zz, _ = unfound[0] if frame.explored == 0 else min(
                unfound, key=lambda entry: hypot(x - entry[1], z - entry[2])
            )
            distance = round(hypot(x - xx, z - zz))
            angle = (atan2(xx - x, z - zz) - yaw + pi) % (2 * pi) - pi
            turn = "↑" if abs(angle) < .43 else "←" if -.43 > angle > -2.6 else "→" if .43 < angle < 2.6 else "↓"
            self._text(p, 26, 73, f"{turn}  {name} · {distance} m", MUTED, 12)
        else:
            self._text(p, 26, 73, "All guild landmarks discovered", GOLD, 12)
        if frame.quest:
            task = frame.quest
            banner = QRectF(13, 98, 242, 76)
            self._plate(p, banner)
            self._text(p, 25, 116, "TRACKED QUEST", GOLD, 10, True)
            self._text(p, 25, 136, task.title, TEXT, 13, True)
            p.setFont(font(11))
            p.setPen(QColor("#b5d1a3" if task.ready else MUTED))
            p.drawText(banner.adjusted(12, 43, -9, -4), Qt.TextFlag.TextWordWrap,
                       f"{task.objective}  {task.progress}".strip())
        elif w > 660:
            self._text(p, 24, 111, "J · Quest journal", TEXT, 12, True)
        map_panel = QRectF(w - 143, 13, 130, 146)
        self._plate(p, map_panel)
        self._text(p, w - 133, 30, "NORTH MAP", GOLD, 10, True)
        self._minimap(p, map_panel, frame)

        center_x, center_y = w / 2, h / 2
        if self.viewport.active_3d:
            p.setPen(QPen(QColor("#223138"), 4))
            for width, color in ((4, QColor("#223138")), (1.7, QColor("#9ae4d0" if frame.parry else "#ffd186" if frame.target else "#fff1cb"))):
                p.setPen(QPen(color, width))
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    p.drawLine(QPointF(center_x + dx * 4, center_y + dy * 4),
                               QPointF(center_x + dx * 10, center_y + dy * 10))
        if frame.target:
            name, hp, maximum, windup, stagger = frame.target
            plate = QRectF(center_x - 100, center_y - 79, 200, 48)
            self._plate(p, plate)
            warning = "  ·  PARRY NOW" if 0 < windup <= .20 else "  ·  WIND-UP" if windup else "  ·  OPEN" if stagger else ""
            self._text(p, plate.x() + 12, plate.y() + 19, name + warning, GOLD, 13, True)
            self._bar(p, plate.x() + 12, plate.y() + 30, 176, 6, hp / maximum, "#e27762")
        elif frame.aim_name and not frame.nearby_resident:
            self._plate(p, QRectF(center_x - 54, center_y + 21, 108, 26))
            p.setFont(font(12, True))
            p.setPen(QColor(TEXT))
            p.drawText(QRectF(center_x - 52, center_y + 22, 104, 23), Qt.AlignmentFlag.AlignCenter, frame.aim_name)

        prompt = frame.nearby_resident or frame.interaction
        if prompt:
            interaction = QRectF(center_x - 120, center_y + 54, 240, 30)
            self._plate(p, interaction)
            p.setPen(QColor(GOLD))
            p.setFont(font(12, True))
            p.drawText(interaction, Qt.AlignmentFlag.AlignCenter, prompt)
        vitals = QRectF(13, h - 81, 215, 68)
        self._plate(p, vitals)
        self._text(p, 24, h - 60, f"Health {frame.health}/{frame.max_health}", "#ffd1b0", 12, True)
        self._bar(p, 24, h - 54, 192, 7, frame.health / frame.max_health, "#e18165")
        self._text(p, 24, h - 32, f"{'Parry window' if frame.parry else 'Guarding' if frame.guard else 'Stamina'} {int(frame.stamina)}", GOLD, 11)
        self._bar(p, 24, h - 26, 192, 5, frame.stamina / 100, "#d6b775")
        if frame.combo:
            self._text(p, w - 142, h - 100, "FINISHER" if frame.combo == 3 else f"COMBO ×{frame.combo}", GOLD, 14, True)
        size = 90
        start = center_x - size * len(self.materials) / 2
        for index, (item, count) in enumerate(self.materials):
            left = start + index * size
            slot = QRectF(left + 3, h - 62, size - 6, 49)
            self._plate(p, slot)
            if index == frame.selected:
                p.setPen(QPen(QColor(EMBER), 2))
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.drawRoundedRect(slot, 8, 8)
            sprite = icon(item)
            p.drawPixmap(QRectF(left + 19, h - 57, 34, 34), sprite, QRectF(sprite.rect()))
            self._text(p, left + 10, h - 44, str(index + 1), MUTED, 11, True)
            self._text(p, left + 57, h - 31, str(count), GOLD, 13, True)
            self._text(p, left + 10, h - 20, item.name, MUTED, 9)
        text_width = min(365, w - 255)
        message = QRectF(13, h - 132, text_width, 40)
        self._plate(p, message)
        p.setFont(font(12, True))
        p.setPen(QColor(TEXT))
        p.drawText(message.adjusted(10, 3, -10, -3), Qt.TextFlag.TextWordWrap | Qt.AlignmentFlag.AlignVCenter, frame.message)
        hint = "Esc releases mouse" if self.viewport.captured else "Click to look around" if self.viewport.active_3d else "Arrow keys aim"
        p.setFont(font(11))
        p.setPen(QColor(TEXT))
        p.drawText(QRectF(w - 192, h - 47, 177, 25), Qt.AlignmentFlag.AlignRight, hint)
        p.end()


class AshwildPage(Page):
    def __init__(self, window):
        super().__init__(window, "The Ashwild", "Explore, mine, build, and fight beyond the guild's ember gate.")
        self.conversation = None
        self.viewport = WorldViewport(self, window.force_fallback)
        self.layout.addWidget(self.viewport, 1)
        self.talk_button = button("Talk", self.talk, tip="Talk to a nearby resident (T).")
        self.layout.addLayout(row(
            self.talk_button,
            button("Controls", self.help, tip="Read movement, building, and combat controls."),
            button("Map  ·  M", window.toggle_map, tip="Open the Ashwild world map."),
            button("Journal", lambda: window.navigate("Quests"), tip="Open the quest journal (J)."),
            button("Rest", lambda: self.command(self.game.world_rest), tip="Recover health at camp or in a village."),
            None,
            button("Recall to camp", lambda: self.command(self.game.world_recall), tip="Return to the guild's safe camp."),
        ))
        self.timer = QTimer(self, interval=33)
        self.timer.timeout.connect(self.step)
        self.clock = QElapsedTimer()
        self.frames = 0

    def showEvent(self, event):
        super().showEvent(event)
        self.clock.start()
        self.timer.start()
        QTimer.singleShot(0, self._focus_if_visible)

    def _focus_if_visible(self):
        if self.isVisible():
            self.viewport.focus_play()

    def hideEvent(self, event):
        self.timer.stop()
        self.viewport.free_mouse()
        super().hideEvent(event)

    def step(self):
        elapsed = self.clock.restart() / 1000
        focused = self.focusWidget()
        if self.conversation is None and not self.window.busy and self.window.isActiveWindow() and focused and self.viewport.isAncestorOf(focused):
            self.game.world_tick(elapsed, self.viewport.inputs(elapsed))
            self.viewport.repeat_primary(elapsed)
        self.render()
        self.frames += 1
        if self.frames % 10 == 0 and not self.window.busy:
            self.window.refresh_header()

    def render(self):
        view = self.game.world_view()
        self.viewport.draw_view(view, self.game.world_materials(), self.game.loadout().get("Weapon"))
        self.talk_button.setEnabled(bool(view.nearby_resident) and self.conversation is None)

    def refresh(self):
        self.render()

    def command(self, action):
        if self.window.busy:
            return
        try:
            action()
        except GameError as error:
            self.game.world_note(str(error))
        self.render()
        self.window.refresh_header()
        self.viewport.focus_play()

    def talk(self):
        if self.conversation is not None or self.window.busy:
            return
        self.viewport.free_mouse()
        try:
            profile = self.game.world_talk()
        except GameError as error:
            self.game.world_note(str(error))
            self.render()
            return
        self.conversation = VillagerDialog(self, profile)
        self.conversation.finished.connect(self._after_conversation)
        self.conversation.open()
        self.render()

    def _after_conversation(self, _):
        self.conversation = None
        self.render()
        QTimer.singleShot(0, self._focus_if_visible)

    def help(self):
        self.viewport.free_mouse()
        QMessageBox.information(self, "Ashwild controls",
                                "WASD · Move   Shift · Sprint   Space · Jump\n"
                                "Click and move the mouse to look, or use arrow keys. Esc releases the mouse.\n\n"
                                "Left click · Strike or mine   F · Strike   E · Mine\n"
                                "Right click or B · Build   1–3 or mouse wheel · Select block\n"
                                "Hold Q to guard. Tap Q just before a hit to parry. V dodges. R drinks a potion.\n"
                                "T talks to a nearby resident and opens their shop or commissions.\n"
                                "M opens the world map. I opens the inventory. Esc returns.\n"
                                "Chain three hits for a finisher. G lights nearby beacons. J opens quests.\n\n"
                                "Equip a weapon and shield before leaving camp. Gold and XP come from discoveries "
                                "and defeated creatures. Ctrl+S saves your position and builds.")
        self.viewport.focus_play()
