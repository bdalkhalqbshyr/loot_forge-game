"""Batch one terrain geometry per chunk and update moving creatures by row."""

from array import array
from math import degrees

from PySide6.QtCore import QAbstractListModel, QModelIndex, Qt
from PySide6.QtGui import QVector3D
from PySide6.QtQuick3D import QQuick3DGeometry

from systems.world_terrain import CHUNK, Block, biome, sample


from gui.world_colors import BLOCK_COLORS

ORE_SPOTS = {Block.IRON: (213, 157, 111), Block.COAL: (44, 44, 56), Block.CRYSTAL: (200, 158, 244)}

COORD_SCALE = 100


def quad(vertices, triangles, points, color):
    offset = len(vertices) // 7
    for point in points:
        vertices.extend((*point, *color))
    triangles.extend((offset, offset + 1, offset + 2, offset, offset + 2, offset + 3))


def linear(channel):
    """Convert an sRGB paint value for Qt Quick's linear lighting pipeline."""
    return channel / 12.92 if channel <= .04045 else ((channel + .055) / 1.055) ** 2.4


def face_color(x, y, z, block, side, shade):
    color = BLOCK_COLORS[block]
    if block == Block.MEADOW:
        if side != 2:
            color = (120, 99, 61)
        elif biome(x, z) == "Glassroot Woods":
            color = (74, 136, 93)
    elif block == Block.WOOD and side in (2, 3):
        color = (189, 145, 96)
    variation = .89 + sample(x + y * 2, z, 829) * .20
    return (*[linear(min(1, channel / 255 * shade * variation)) for channel in color], 1)


def terrain_geometry(chunk, visible_faces):
    """Build an indexed colored mesh with only exposed faces."""
    vertices, indices = array("f"), array("I")
    for x, y, z, block, side, corners, shade in visible_faces:
        if block == Block.BLOOM:
            if side != 2:
                continue
            petals = face_color(x, y, z, block, side, 1)
            stalk = (linear(.31), linear(.46), linear(.22), 1)
            for diagonal in (0, 1):
                direction = -1 if diagonal else 1

                def bloom_rect(left, right, bottom, top, color):
                    plane = ((left, bottom), (right, bottom), (right, top), (left, top))
                    points = [((x + .5 + u) * 100, (y + v) * 100, (z + .5 + u * direction) * 100)
                              for u, v in plane]
                    quad(vertices, indices, points, color)

                bloom_rect(-.025, .025, 0, .33, stalk)
                bloom_rect(-.15, .15, .26, .42, petals)
                bloom_rect(-.075, .075, .20, .49, petals)
            continue
        points = [
            ((x + a) * 100, (y + (.84 if b and block == Block.WATER else b)) * 100, (z + c) * 100)
            for a, b, c in corners
        ]
        color = face_color(x, y, z, block, side, shade)
        quad(vertices, indices, points, color)
        if block == Block.MEADOW and side not in (2, 3):
            p, q, r, s = points
            p, q = tuple(low * .18 + high * .82 for low, high in zip(p, s)), tuple(low * .18 + high * .82 for low, high in zip(q, r))
            def raise_out(dot):
                return tuple(value + (0.12 if side in (0, 4) else -0.12)
                             if axis == (0 if side < 2 else 2) else value for axis, value in enumerate(dot))
            quad(vertices, indices, [raise_out(dot) for dot in (p, q, r, s)], face_color(x, y, z, block, 2, shade))
        if block == Block.WINDOW and side not in (2, 3):
            p, q, _, s = points
            du = tuple(b - a for a, b in zip(p, q))
            dv = tuple(b - a for a, b in zip(p, s))
            depth = tuple((.5 if side in (0, 4) else -.5) if axis == side // 2 else 0 for axis in range(3))
            for left, low, right, high in ((0, .44, 1, .55), (.44, 0, .55, 1), (0, .03, 1, .10),
                                           (0, .91, 1, .98), (.03, 0, .10, 1), (.90, 0, .97, 1)):
                strip = [tuple(p[k] + du[k] * u + dv[k] * v + depth[k] for k in range(3))
                         for u, v in ((left, low), (right, low), (right, high), (left, high))]
                quad(vertices, indices, strip, face_color(x, y, z, Block.TIMBER, side, shade))
        if block in ORE_SPOTS:
            p, q, _, s = points
            d1 = tuple(b - a for a, b in zip(p, q))
            d2 = tuple(b - a for a, b in zip(p, s))
            normal = tuple((.3 if side in (0, 2, 4) else -.3) if axis == side // 2 else 0 for axis in range(3))
            for left, low in ((.26, .47), (.57, .24), (.62, .68)):
                speck = [tuple(p[k] + d1[k] * u + d2[k] * v + normal[k] for k in range(3))
                         for u, v in ((left, low), (left + .11, low), (left + .11, low + .13), (left, low + .13))]
                quad(vertices, indices, speck, (*[linear(channel / 255 * shade) for channel in ORE_SPOTS[block]], 1))
    geometry = QQuick3DGeometry()
    geometry.setPrimitiveType(QQuick3DGeometry.PrimitiveType.Triangles)
    geometry.setVertexData(vertices.tobytes())
    geometry.setIndexData(indices.tobytes())
    geometry.setStride(28)
    attribute = QQuick3DGeometry.Attribute
    geometry.addAttribute(attribute.Semantic.PositionSemantic, 0, attribute.ComponentType.F32Type)
    geometry.addAttribute(attribute.Semantic.ColorSemantic, 12, attribute.ComponentType.F32Type)
    geometry.addAttribute(attribute.Semantic.IndexSemantic, 0, attribute.ComponentType.U32Type)
    x, z = (coordinate * CHUNK * COORD_SCALE for coordinate in chunk)
    geometry.setBounds(QVector3D(x, 0, z), QVector3D(x + CHUNK * 100, 3700, z + CHUNK * 100))
    geometry.update()
    return geometry


ROLE = Qt.ItemDataRole.UserRole + 1


class SceneRows(QAbstractListModel):
    def __init__(self, role, parent=None):
        super().__init__(parent)
        self.role = role
        self.rows = []

    def roleNames(self):
        return {ROLE: self.role}

    def rowCount(self, parent=QModelIndex()):
        return 0 if parent.isValid() else len(self.rows)

    def data(self, index, role=ROLE):
        return self.rows[index.row()][1] if role == ROLE and index.isValid() else None


class Chunks(SceneRows):
    def __init__(self, parent=None):
        super().__init__(b"meshData", parent)
        self.keys = set()

    def put(self, key, mesh):
        if key in self.keys:
            index = next(i for i, row in enumerate(self.rows) if row[0] == key)
            old = self.rows[index][1]
            self.rows[index] = (key, mesh)
            self.dataChanged.emit(self.index(index), self.index(index), [ROLE])
            old.deleteLater()
            return
        index = len(self.rows)
        self.beginInsertRows(QModelIndex(), index, index)
        self.rows.append((key, mesh))
        self.keys.add(key)
        self.endInsertRows()

    def keep(self, wanted):
        for index in range(len(self.rows) - 1, -1, -1):
            key, mesh = self.rows[index]
            if key not in wanted:
                self.beginRemoveRows(QModelIndex(), index, index)
                self.rows.pop(index)
                self.keys.remove(key)
                self.endRemoveRows()
                mesh.deleteLater()


class Creatures(SceneRows):
    def __init__(self, parent=None):
        super().__init__(b"actor", parent)

    def show(self, foes):
        rows = [(foe.key, {
            "kind": foe.kind, "x": foe.pose[0] * 100, "y": foe.pose[1] * 100, "z": foe.pose[2] * 100,
            "yaw": -degrees(foe.pose[3]) + 180, "stagger": foe.stagger, "windup": foe.winding_up,
        }) for foe in foes]
        if [key for key, _ in rows] != [key for key, _ in self.rows]:
            self.beginResetModel()
            self.rows = rows
            self.endResetModel()
        elif rows != self.rows:
            self.rows = rows
            self.dataChanged.emit(self.index(0), self.index(len(rows) - 1), [ROLE])


class Residents(SceneRows):
    def __init__(self, parent=None):
        super().__init__(b"person", parent)

    def show(self, villagers):
        rows = [(person.key, {
            "name": person.name, "key": person.key, "x": person.pose[0] * 100, "y": person.pose[1] * 100,
            "z": person.pose[2] * 100, "yaw": -degrees(person.pose[3]) + 180,
            "coat": person.coat, "skin": person.skin, "hair": person.hair, "stride": person.stride,
        }) for person in villagers]
        if [key for key, _ in rows] != [key for key, _ in self.rows]:
            self.beginResetModel()
            self.rows = rows
            self.endResetModel()
        elif rows != self.rows:
            self.rows = rows
            self.dataChanged.emit(self.index(0), self.index(len(rows) - 1), [ROLE])
