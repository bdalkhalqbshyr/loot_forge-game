"""Original procedural item illustrations and the Ashen Forge mural."""

import random
from pathlib import Path

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import (
    QBrush, QColor, QImage, QLinearGradient, QPainter, QPainterPath, QPen, QPixmap, QPolygonF,
)
from PySide6.QtWidgets import QWidget

from gui.theme import EMBER, GOLD, MUTED, TEXT, font

ROOT = Path(__file__).resolve().parents[1]


def polygon(painter, points, fill, outline=None):
    painter.setPen(QPen(QColor(outline), 1.1) if outline else Qt.PenStyle.NoPen)
    painter.setBrush(QBrush(QColor(fill)))
    painter.drawPolygon(QPolygonF([QPointF(x, y) for x, y in points]))


def line(painter, points, color, width=1.5):
    painter.setPen(QPen(QColor(color), width, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawPolyline(QPolygonF([QPointF(x, y) for x, y in points]))


def ellipse(painter, rect, fill, stroke=None):
    painter.setPen(QPen(QColor(stroke), 1.2) if stroke else Qt.PenStyle.NoPen)
    painter.setBrush(QColor(fill))
    painter.drawEllipse(QRectF(*rect))


def item_image(kind):
    """Draw a scalable sprite on a transparent 96×96 bitmap."""
    image = QImage(96, 96, QImage.Format.Format_ARGB32_Premultiplied)
    image.fill(Qt.GlobalColor.transparent)
    p = QPainter(image)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.scale(1.5, 1.5)
    ellipse(p, (13, 51, 38, 5), "#511c1824")
    steel, edge, dark, brass, shine = "#92a9bb", "#c9d6d4", "#435268", "#c38a56", "#f1c989"
    if kind == "sword":
        polygon(p, [(21, 40), (42, 12), (53, 7), (51, 20), (29, 46)], steel, dark)
        polygon(p, [(25, 42), (49, 12), (53, 7), (51, 20), (29, 46)], edge)
        polygon(p, [(15, 54), (23, 41), (28, 44), (19, 58), (14, 59)], "#815044", dark)
        line(p, [(16, 36), (33, 49)], brass, 5)
        line(p, [(16, 34), (33, 47)], shine, 1.1)
    elif kind == "helm" or kind == "helmet":
        polygon(p, [(14, 43), (15, 25), (25, 13), (38, 11), (50, 21), (51, 39),
                    (42, 51), (34, 50), (32, 42), (22, 48)], dark, steel)
        polygon(p, [(17, 27), (27, 14), (36, 13), (46, 20), (49, 30), (34, 31), (27, 39), (15, 38)], steel)
        line(p, [(16, 36), (31, 33), (48, 33)], edge, 3)
        line(p, [(33, 13), (31, 29)], brass, 2)
    elif kind == "armor":
        polygon(p, [(13, 24), (25, 14), (39, 14), (52, 24), (47, 39), (44, 51),
                    (20, 51), (17, 39)], dark, steel)
        polygon(p, [(20, 21), (28, 19), (32, 24), (37, 19), (46, 22), (43, 37),
                    (31, 44), (21, 37)], steel, edge)
        line(p, [(17, 42), (31, 48), (46, 42)], brass, 2.8)
    elif kind == "shield":
        polygon(p, [(31, 9), (52, 18), (48, 39), (42, 49), (31, 56), (20, 49),
                    (14, 39), (11, 18)], brass, shine)
        polygon(p, [(31, 14), (47, 21), (44, 37), (39, 46), (31, 51), (23, 46),
                    (18, 37), (16, 21)], "#5f7385", dark)
        line(p, [(31, 15), (31, 50)], "#9e694e", 3)
        ellipse(p, (25, 25, 12, 12), edge, brass)
    elif kind in ("boots", "greaves"):
        polygon(p, [(19, 13), (34, 17), (31, 37), (21, 46), (14, 45), (14, 39)], dark, steel)
        polygon(p, [(36, 18), (48, 20), (46, 38), (53, 45), (51, 52), (32, 51), (34, 41)], steel, dark)
        line(p, [(37, 23), (46, 26), (37, 30), (45, 32)], brass, 2.6)
        line(p, [(32, 50), (50, 51)], edge, 2.1)
    elif kind == "ring":
        p.setPen(QPen(QColor(brass), 6))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawEllipse(QRectF(18, 23, 28, 27))
        p.setPen(QPen(QColor(shine), 2))
        p.drawEllipse(QRectF(17, 22, 29, 28))
        polygon(p, [(23, 21), (29, 11), (39, 12), (45, 20), (34, 31)], "#df693f", shine)
        polygon(p, [(29, 11), (39, 12), (34, 25)], "#ffd28b")
    elif kind == "potion":
        polygon(p, [(26, 16), (38, 16), (39, 30), (47, 39), (47, 47),
                    (40, 53), (24, 53), (16, 47), (17, 38), (25, 30)], "#526474", edge)
        polygon(p, [(21, 36), (42, 39), (45, 46), (39, 50), (25, 50), (20, 46)], "#bd515e")
        line(p, [(25, 13), (39, 13)], brass, 6)
        line(p, [(23, 36), (21, 42), (23, 46)], "#fca9a0", 2)
    elif kind == "herb":
        line(p, [(22, 52), (43, 18)], "#8d9b54", 3)
        for points, fill in (
            ([(30, 38), (15, 34), (11, 22), (27, 26)], "#83a371"),
            ([(32, 34), (44, 30), (52, 35), (39, 43)], "#61967b"),
            ([(38, 26), (31, 14), (33, 8), (44, 18)], "#a4b670"),
            ([(42, 21), (48, 13), (55, 13), (52, 22)], "#b6c587"),
        ):
            polygon(p, points, fill, "#c0cf98")
    elif kind == "crystal":
        polygon(p, [(15, 43), (20, 22), (28, 28), (31, 10), (42, 19),
                    (48, 37), (55, 42), (48, 50), (26, 52)], "#6c68a6", "#a894d6")
        polygon(p, [(31, 10), (42, 19), (39, 41), (29, 48), (29, 30)], "#b5abf2")
        polygon(p, [(31, 10), (33, 31), (29, 48), (24, 37), (29, 25)], "#70b4c6")
    elif kind == "ingot":
        polygon(p, [(12, 34), (17, 26), (41, 17), (49, 25), (53, 37), (27, 49)], dark, steel)
        polygon(p, [(17, 26), (41, 17), (49, 25), (25, 37)], edge)
        polygon(p, [(25, 37), (49, 25), (53, 37), (27, 49)], steel)
        line(p, [(26, 35), (42, 28)], "#ebded1", 1.5)
    elif kind == "coal":
        polygon(p, [(11, 41), (15, 26), (29, 17), (44, 20), (54, 36),
                    (43, 51), (25, 53)], "#56505f", "#a08281")
        polygon(p, [(15, 26), (29, 17), (43, 20), (39, 34), (25, 36)], "#746b79")
        polygon(p, [(25, 36), (39, 34), (54, 36), (43, 51), (25, 53)], "#403948")
        line(p, [(20, 31), (27, 28), (32, 21)], "#c2765b", 1.8)
        line(p, [(34, 41), (40, 37), (45, 39)], "#94655d", 1.6)
    elif kind == "wood":
        for x, y in ((30, 12), (24, 23), (15, 29)):
            polygon(p, [(x, y + 15), (x + 10, y + 20), (x + 30, y - 2),
                        (x + 18, y - 4)], "#886049", "#c69761")
            ellipse(p, (x - 2, y + 11, 14, 13), "#d9a86e", "#84563f")
            ellipse(p, (x + 1, y + 14, 8, 7), "#b9855a", "#8b5d45")
            line(p, [(x + 9, y + 13), (x + 23, y + 3)], "#593f39", 1.8)
    elif kind == "leather":
        polygon(p, [(13, 16), (26, 20), (43, 13), (47, 21), (56, 26), (48, 36),
                    (51, 48), (41, 53), (32, 45), (17, 51), (19, 40), (10, 33), (16, 26)],
                "#aa6e52", "#dda777")
        line(p, [(20, 24), (29, 27), (42, 21), (49, 26), (42, 35), (44, 43)], "#704735", 2)
        for x, y in ((21, 31), (25, 35), (31, 34), (36, 31), (41, 28)):
            ellipse(p, (x, y, 2, 2), "#e6b986")
    elif kind == "water":
        polygon(p, [(23, 17), (41, 17), (39, 26), (46, 36), (41, 49), (33, 55),
                    (23, 50), (17, 37), (25, 25)], "#557887", "#a4c4c8")
        polygon(p, [(20, 36), (31, 38), (42, 35), (44, 39), (39, 49), (32, 52), (25, 48)], "#639ab2")
        line(p, [(23, 16), (41, 16)], "#b78b57", 5)
        line(p, [(24, 32), (22, 37), (25, 44)], "#bce0db", 2)
    elif kind == "fiber":
        for wide in (0, 5, 10):
            line(p, [(14 + wide, 18), (23 + wide, 25), (30 + wide, 41), (46 + wide, 51)], "#c5ae79", 3)
            line(p, [(13 + wide, 46), (24 + wide, 37), (32 + wide, 22), (45 + wide, 14)], "#9f8d6a", 3)
        line(p, [(22, 35), (40, 33)], "#a96554", 6)
        line(p, [(22, 33), (40, 31)], "#e5ac75", 2)
    elif kind == "fish":
        polygon(p, [(13, 30), (5, 21), (7, 43), (15, 37), (25, 46), (44, 44), (57, 34),
                    (49, 24), (34, 20), (21, 24)], "#7699a5", "#bdcfc6")
        polygon(p, [(20, 26), (30, 13), (32, 22), (43, 25), (33, 34), (24, 37)], "#4f748a")
        line(p, [(36, 24), (39, 33), (36, 43)], "#536b81", 2.2)
        ellipse(p, (44, 28, 6, 6), "#211a27", "#dbc293")
        line(p, [(24, 34), (30, 36)], "#cccaaf", 1.5)
    elif kind == "food":
        ellipse(p, (11, 19, 42, 29), "#bc7545", "#efd5a4")
        ellipse(p, (13, 18, 39, 23), "#d49a60", shine)
        for x in (23, 32, 41):
            line(p, [(x - 3, 25), (x + 1, 34)], "#985c46", 2.5)
    else:
        polygon(p, [(12, 43), (14, 29), (21, 18), (41, 15), (52, 26),
                    (54, 40), (43, 50), (22, 50)], "#746571", "#ad9290")
        polygon(p, [(21, 18), (41, 15), (45, 25), (29, 33), (14, 29)], "#a797a0")
        polygon(p, [(29, 33), (45, 25), (54, 40), (43, 50), (30, 44)], "#514652")
        line(p, [(15, 36), (24, 34), (34, 41), (43, 40)], "#daa378", 2)
    p.end()
    return image


def generate_items():
    folder = ROOT / "gui/assets/items"
    folder.mkdir(parents=True, exist_ok=True)
    for kind in ("sword", "helmet", "armor", "greaves", "shield", "boots", "ring",
                 "potion", "food", "herb", "crystal", "ingot", "ore",
                 "coal", "wood", "leather", "water", "fiber", "fish"):
        if not item_image(kind).save(str(folder / f"{kind}.png")):
            raise OSError(f"Could not write the {kind} icon.")


def icon(item):
    if item is None:
        return QPixmap()
    if not hasattr(icon, "cache"):
        icon.cache = {}
    path = ROOT / item.image_path
    if path not in icon.cache:
        pixmap = QPixmap(str(path)) if path.is_file() else QPixmap()
        icon.cache[path] = pixmap if not pixmap.isNull() else QPixmap.fromImage(item_image(path.stem))
    return icon.cache[path]


def arch(painter, x, y, width, height, fill, edge, thickness=2):
    path = QPainterPath(QPointF(x, y + height))
    path.lineTo(x, y + height * .55)
    path.cubicTo(x + width * .02, y + height * .25, x + width * .25, y + height * .1, x + width * .5, y)
    path.cubicTo(x + width * .75, y + height * .1, x + width * .98, y + height * .25,
                 x + width, y + height * .55)
    path.lineTo(x + width, y + height)
    path.closeSubpath()
    painter.setBrush(QColor(fill))
    painter.setPen(QPen(QColor(edge), thickness))
    painter.drawPath(path)


class ForgeMural(QWidget):
    """Paint a gothic forge vista with an original anvil silhouette."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(232)
        self.setAccessibleName("The Ashen Forge")

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        area = QRectF(self.rect()).adjusted(.5, .5, -.5, -.5)
        clip = QPainterPath()
        clip.addRoundedRect(area, 12, 12)
        p.setClipPath(clip)
        gradient = QLinearGradient(0, 0, self.width(), self.height())
        gradient.setColorAt(0, QColor("#1b171f"))
        gradient.setColorAt(.65, QColor("#301e24"))
        gradient.setColorAt(1, QColor("#753826"))
        p.fillRect(area, gradient)
        p.save()
        p.translate(self.width() * .42, 0)
        p.scale(self.width() * .58 / 390, self.height() / 270)
        for x, top, width, color in ((-20, 10, 145, "#382729"), (90, -12, 174, "#452b2b"),
                                      (227, 15, 162, "#5d362d"), (330, -20, 160, "#533030")):
            arch(p, x, top, width, 242, color, "#765044", 4)
            arch(p, x + 10, top + 16, width - 20, 224, "#291d25", "#37262c", 2)
        arch(p, 137, 46, 156, 204, "#4e2826", "#825045", 6)
        arch(p, 153, 64, 123, 182, "#a75035", "#bd683e", 3)
        arch(p, 172, 89, 88, 159, "#d4814d", "#e69454", 2)
        arch(p, 194, 118, 42, 131, "#f7ad68", "#f2ab6c")
        for y in (189, 205, 222, 246):
            line(p, [(0, y), (390, y)], "#553136", 2)
        for i in range(11):
            x = i * 44 - 32
            line(p, [(214 + (x - 214) * .32, 196), (x, 270)], "#492d32")
        polygon(p, [(135, 250), (148, 220), (268, 220), (282, 251)], "#231b24", "#6b4540")
        polygon(p, [(152, 220), (154, 203), (176, 192), (178, 173), (128, 168), (106, 155),
                    (118, 151), (291, 151), (278, 165), (243, 171), (234, 193),
                    (254, 204), (260, 220)], "#24212b", "#ab7259")
        polygon(p, [(106, 155), (129, 144), (276, 144), (291, 151), (268, 158), (127, 160)],
                "#71616a", "#bc8770")
        line(p, [(139, 163), (260, 161)], "#c6896c", 2)
        rng = random.Random(49)
        for _ in range(38):
            x, y = rng.gauss(207, 72), rng.uniform(52, 237)
            size = rng.choice((1.4, 1.8, 2.5, 3.1))
            ellipse(p, (x, y, size, size), rng.choice(("#e89053", "#efab69", "#945340")))
        p.restore()
        fade = QLinearGradient(0, 0, self.width() * .71, 0)
        fade.setColorAt(0, QColor("#fc1b171f"))
        fade.setColorAt(.58, QColor("#ee1b171f"))
        fade.setColorAt(1, QColor("#001b171f"))
        p.fillRect(area, fade)
        p.setFont(font(15, True))
        p.setPen(QColor(EMBER))
        p.drawText(26, 43, "GUILD WORKSHOP")
        p.setFont(font(38, False, True))
        p.setPen(QColor(TEXT))
        p.drawText(24, 99, "The Ashen")
        p.drawText(24, 146, "Forge")
        p.setFont(font(14))
        p.setPen(QColor("#c6a99a"))
        p.drawText(26, 182, "The guild’s outfitter, exchange")
        p.drawText(26, 202, "and smithy beneath one roof.")
        p.setClipping(False)
        p.setPen(QPen(QColor("#704538"), 1))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawRoundedRect(area, 12, 12)
        p.end()
