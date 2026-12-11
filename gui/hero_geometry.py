"""Expose the authored mesh to Qt Quick 3D with smooth vertex normals."""

from array import array
from functools import lru_cache

from PySide6.QtCore import Property, Signal
from PySide6.QtGui import QVector3D
from PySide6.QtQml import qmlRegisterType
from PySide6.QtQuick3D import QQuick3DGeometry

from gui.hero_mesh import HERO_PARTS, cross, difference, normalized

PARTS = {part.name: part for part in HERO_PARTS}
REGISTERED = False


@lru_cache(maxsize=len(PARTS))
def render_data(name):
    part = PARTS[name]
    normals = [[0.0, 0.0, 0.0] for _ in part.vertices]
    for a, b, c in part.faces:
        normal = cross(difference(part.vertices[b], part.vertices[a]), difference(part.vertices[c], part.vertices[a]))
        for index in (a, b, c):
            for axis in range(3):
                normals[index][axis] += normal[axis]
    data = array("f")
    for point, normal in zip(part.vertices, normals):
        data.extend((*point, *normalized(normal)))
    indices = array("I", (index for face in part.faces for index in face))
    low = tuple(min(point[axis] for point in part.vertices) for axis in range(3))
    high = tuple(max(point[axis] for point in part.vertices) for axis in range(3))
    return data.tobytes(), indices.tobytes(), low, high


class RowanMesh(QQuick3DGeometry):
    meshChanged = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._mesh = ""

    @Property(str, notify=meshChanged)
    def meshName(self):
        return self._mesh

    @meshName.setter
    def meshName(self, name):
        if name == self._mesh or name not in PARTS:
            return
        self._mesh = name
        vertices, indices, low, high = render_data(name)
        self.clear()
        self.setPrimitiveType(QQuick3DGeometry.PrimitiveType.Triangles)
        self.setVertexData(vertices)
        self.setIndexData(indices)
        self.setStride(24)
        attribute = QQuick3DGeometry.Attribute
        self.addAttribute(attribute.Semantic.PositionSemantic, 0, attribute.ComponentType.F32Type)
        self.addAttribute(attribute.Semantic.NormalSemantic, 12, attribute.ComponentType.F32Type)
        self.addAttribute(attribute.Semantic.IndexSemantic, 0, attribute.ComponentType.U32Type)
        self.setBounds(QVector3D(*low), QVector3D(*high))
        self.meshChanged.emit()
        self.update()


def register():
    global REGISTERED
    if not REGISTERED:
        qmlRegisterType(RowanMesh, "LootForge", 1, 0, "RowanMesh")
        REGISTERED = True


def descriptions():
    """Pass lightweight, immutable model descriptors to the QML repeater."""
    return [{"mesh": part.name, "color": part.color, "metal": part.metal, "slot": part.slot,
             "absent": part.absent, "variant": part.variant} for part in HERO_PARTS]
