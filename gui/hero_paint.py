"""Light and project the same authored hero geometry in the software fallback."""

from functools import lru_cache
from math import cos, radians, sin

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QColor, QImage, QPainter, QPolygonF

from gui.hero_mesh import HERO_PARTS, cross, difference, normalized


@lru_cache(maxsize=12)
def painted_hero(yaw, worn, palette):
    """Render a small, cached portrait while keeping the widget's paint event cheap."""
    image = QImage(430, 430, QImage.Format.Format_ARGB32_Premultiplied)
    image.fill(Qt.GlobalColor.transparent)
    angle = radians(yaw)
    horizontal, depth = cos(angle), sin(angle)
    tilt, tilt_depth = cos(.12), sin(.12)
    colors = dict(palette)
    lighting = normalized((-.45, .54, .72))
    faces = []
    for part in HERO_PARTS:
        if part.slot and (part.slot in worn) == part.absent:
            continue
        color = QColor(colors.get(part.variant, part.color))
        transformed = []
        for x, y, z in part.vertices:
            x_new = x * horizontal + z * depth
            z_new = z * horizontal - x * depth
            transformed.append((x_new, y * tilt - z_new * tilt_depth, y * tilt_depth + z_new * tilt))
        for a, b, c in part.faces:
            points = (transformed[a], transformed[b], transformed[c])
            normal = cross(difference(points[1], points[0]), difference(points[2], points[0]))
            if normal[2] <= 0:
                continue
            strength = max(0, sum(n * light for n, light in zip(normalized(normal), lighting)))
            lit = color.lighter(int(84 + strength * (65 + part.metal * 24)))
            faces.append((sum(point[2] for point in points), points, lit))
    faces.sort(key=lambda entry: entry[0])
    painter = QPainter(image)
    painter.setPen(Qt.PenStyle.NoPen)
    for _, points, color in faces:
        projected = QPolygonF([QPointF(213 + x * 2.09, 316 - y * 2.09) for x, y, _ in points])
        painter.setBrush(color)
        painter.drawPolygon(projected)
    painter.end()
    return image
