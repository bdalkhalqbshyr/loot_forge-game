"""Original parametric meshes for Rowan and each equipment layer.

The mesh is authored in world coordinates. A ring is y, center x and z, then
its horizontal radii. Connecting rings gives smooth tapers and curved armor.
Both the Qt Quick 3D stage and the painted fallback use this geometry.
"""

from dataclasses import dataclass
from math import cos, pi, sin, sqrt


@dataclass(frozen=True)
class Part:
    name: str
    vertices: tuple
    faces: tuple
    color: str
    slot: str = ""
    absent: bool = False
    metal: float = 0
    variant: str = ""


def difference(a, b):
    return tuple(a[i] - b[i] for i in range(3))


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def normalized(v):
    length = sqrt(sum(value * value for value in v)) or 1
    return tuple(value / length for value in v)


def loft(rings, sides=18):
    """Connect elliptical cross-sections with closed, outward-facing triangles."""
    vertices = [
        (x + sin(2 * pi * side / sides) * width, y, z + cos(2 * pi * side / sides) * depth)
        for y, x, z, width, depth in rings
        for side in range(sides)
    ]
    faces = []
    for level in range(len(rings) - 1):
        for side in range(sides):
            neighbor = (side + 1) % sides
            a, b = level * sides + side, level * sides + neighbor
            faces.extend(((a, b, b + sides), (a, b + sides, a + sides)))
    bottom = len(vertices)
    top = bottom + 1
    for y, x, z, _, _ in (rings[0], rings[-1]):
        vertices.append((x, y, z))
    offset = (len(rings) - 1) * sides
    for side in range(sides):
        neighbor = (side + 1) % sides
        faces.extend(((bottom, neighbor, side), (top, offset + side, offset + neighbor)))
    return vertices, faces


def ellipsoid(x, y, z, width, height, depth, sides=12, levels=8):
    """Build an elliptical volume from latitude rings."""
    return loft([
        (y + sin(latitude) * height, x, z, max(.01, width * cos(latitude)), max(.01, depth * cos(latitude)))
        for latitude in (pi * (step / levels - .5) for step in range(levels + 1))
    ], sides)


def cape():
    """Closed cloth with gravity folds, a pinched neck, and a scalloped hem."""
    rings = [(y, -.055 * (104 - y), -16 - (104 - y) * .09, width)
             for y, width in ((4, 31), (25, 29), (46, 27), (73, 26), (92, 24), (106, 18))]
    vertices, faces = loft([(y, x, z, width, 2.5) for y, x, z, width in rings], 24)
    for index, (x, y, z) in enumerate(vertices):
        fold = sin((x + 3) * .32)
        depth = max(0, (106 - y) / 102)
        vertices[index] = x, y + fold * depth * 3, z + (fold * 3.7 - cos(x * .06) * 2) * depth
    return vertices, faces


def build_hero():
    parts = []

    def add(name, color, *meshes, slot="", absent=False, metal=0, variant=""):
        vertices, faces = [], []
        for points, indices in meshes:
            offset = len(vertices)
            vertices.extend(points)
            faces.extend(tuple(index + offset for index in face) for face in indices)
        parts.append(Part(name, tuple(vertices), tuple(faces), color, slot, absent, metal, variant))

    add("cape", "#53303b", cape())
    add("cape_fastenings", "#ab8866",
        ellipsoid(-16, 102, 8, 2.8, 2.8, 1.3), ellipsoid(16, 102, 8, 2.8, 2.8, 1.3), metal=.48)

    add("trousers", "#414251", loft([
        (47, 0, 0, 16, 10), (51, 0, 0, 18, 11), (57, 0, 0, 19, 12), (63, 0, .5, 17, 10),
    ]), *(loft([
        (7, side * 13, 1 if side > 0 else -2, 6.3, 6.4),
        (22, side * 13.2, 2 if side > 0 else -2, 7.4, 7.5),
        (31, side * 13, .5, 8.2, 8), (44, side * 12, 0, 10, 9.7),
        (54, side * 10, 0, 10, 10),
    ]) for side in (-1, 1)))

    add("tunic", "#75424a", loft([
        (48, 0, 0, 17.5, 12.2), (55, 0, 0, 20, 13), (67, 0, 0, 16, 11.5),
        (78, 0, 0, 20, 13), (88, 0, 0, 23, 14), (98, 0, 0, 25, 13),
        (105, 0, -.5, 20, 10), (109, 0, -.5, 10, 7),
    ], 24))
    add("vest", "#805d50", loft([
        (64, 0, .5, 17, 12.75), (76, 0, .65, 20.1, 14.0), (88, 0, .7, 23.9, 14.8),
        (98, 0, .6, 25.7, 14.5), (105, 0, .3, 20.4, 10.8), (107, 0, .3, 15.8, 8.4),
    ]), slot="Chest", absent=True)
    add("sash", "#bb8e68", loft([
        (64, 12.5, 11.55, 2.8, .85), (73, 8, 14.0, 3, 1), (84, 2, 15.55, 3, 1.35),
        (94, -5, 15.5, 3, 1.2), (103, -12.4, 11.5, 2.8, 1.05),
    ], 12), slot="Chest", absent=True)
    add("sash_detail", "#aa7859",
        *(ellipsoid(x, y, z, .55, 1.05, .32, 8, 4) for x, y, z in (
            (9.5, 69.7, 13.1), (7.2, 75, 15.1), (4.6, 80.2, 16.1), (1.7, 85.2, 16.9),
            (-1.8, 90.1, 16.9), (-5.6, 95.1, 16.6), (-9.1, 100.2, 13.5),
        )), slot="Chest", absent=True)
    add("belt", "#433035", loft([
        (58, 0, 0, 20, 13), (59, 0, 0, 21, 14), (65, 0, 0, 19.5, 13), (66, 0, 0, 18.1, 12),
    ], 24))
    add("belt_trim", "#a67c52", loft([
        (59.5, 0, 0, 21.25, 14.2), (60.6, 0, 0, 21, 14.1),
    ], 24), ellipsoid(1, 62.7, 14.8, 4.2, 3.6, 1.4), metal=.42)
    add("buckle_center", "#554049", ellipsoid(1, 62.7, 16.2, 2.4, 2, .7))
    add("belt_pouches", "#714945",
        loft([(49, -15, 5, 3.5, 3.4), (53, -15, 6, 5.1, 4.4), (60.5, -14, 7, 5, 4)]),
        loft([(50, 15, -7, 3.2, 3.5), (57, 15, -8, 5, 4.3), (61, 15, -8, 4.8, 3.8)]))
    add("belt_studs", "#b29569",
        *(ellipsoid(x, 62.1, 13.4 - x * x * .012, .7, .7, .55, 8, 4)
          for x in (-16, -12, -8, 8, 12, 16)), metal=.4)

    for side, hand_z in ((-1, 6), (1, 10)):
        suffix = "left" if side < 0 else "right"
        add(f"sleeve_{suffix}", "#69414c", loft([
            (64, side * 33, hand_z * .38, 5.3, 6),
            (73, side * 33, 0, 7, 7), (81, side * 31, -1, 8.5, 8.3),
            (90, side * 28, -1.5, 9.1, 9.4),
            (97, side * 24.5, -1, 9.4, 8.5), (102, side * 22, -1, 5, 5.5),
        ]))
        add(f"shoulder_pad_{suffix}", "#8c695c", loft([
            (88, side * 31, -.4, 7.1, 8.5),
            (93, side * 29, -.5, 9.2, 9.9), (98, side * 25.6, -1, 10.1, 8.9),
            (103, side * 23, -1.3, 8.1, 6.4), (105, side * 21, -1.4, 4.5, 4.8),
        ]), slot="Chest", absent=True)
        add(f"wrapping_{suffix}", "#b5a18a", loft([
            (50, side * 37, hand_z, 4, 4.6),
            (58, side * 35.5, hand_z * .73, 5.4, 5.5),
            (65, side * 34, hand_z * .42, 5.8, 6.4),
            (69, side * 33.5, hand_z * .28, 5.4, 5.9),
        ]))
        add(f"bracer_{suffix}", "#5b3b3a", loft([
            (51, side * 37, hand_z, 4.65, 5.2),
            (56, side * 36.3, hand_z * .84, 5.7, 6.05),
            (62, side * 34.5, hand_z * .56, 5.9, 6.5), (65, side * 34, hand_z * .42, 6, 6.5),
        ]))
        add(f"bracer_studs_{suffix}", "#be9967",
            *(ellipsoid(side * (36.8 - step * .46), 54 + step * 2.4, hand_z + 4.1 - step * .73,
                        .8, .85, .65, 8, 4) for step in range(5)), metal=.42)
        add(f"glove_{suffix}", "#503637",
            ellipsoid(side * 38, 44.5, hand_z + 1.2, 4.3, 6.5, 4.6),
            ellipsoid(side * 35.3, 45.1, hand_z + 4.8, 1.9, 3.8, 1.9),
            *(ellipsoid(side * 38, 42.2 + digit * 1.5, hand_z + 4.1, 2.7, 1.1, 1.05)
              for digit in range(3)))
        z = 3 if side > 0 else -3
        add(f"boot_{suffix}", "#4e3840", loft([
            (-32, side * 14, z + 3, 7, 11.3), (-29, side * 14, z + 3, 7.7, 12.5),
            (-25, side * 14, z + 1.5, 7.1, 10), (-19, side * 13.5, z - 2, 5.6, 6.4),
            (-8, side * 13, z - 2, 6.1, 6.8), (6, side * 13, z - 1, 7.3, 7.4),
            (10, side * 13, z - 1, 7.6, 7.5),
        ]))
        add(f"boot_cuffs_{suffix}", "#79615d",
            *(loft([(y, side * 13.2, z - 1, radius, radius + .1),
                     (y + 2.4, side * 13.2, z - 1, radius + .2, radius + .3)])
              for y, radius in ((-15, 6.45), (-5, 7), (6, 8))))
        add(f"forged_boot_{suffix}", "#848895", loft([
            (-31, side * 14, z + 3.2, 7.8, 12.6), (-28, side * 14, z + 3.3, 8, 12.9),
            (-24, side * 14, z + 3.5, 7.5, 11), (-21, side * 14, z + 5.8, 6.7, 8.1),
            (-18, side * 13.7, z + 5.2, 4, 3),
        ]), slot="Boots", metal=.62, variant="boots")
        add(f"greave_{suffix}", "#8a8d9a", loft([
            (-15, side * 13.6, z + 5, 5, 1.75), (0, side * 13.3, z + 5, 6.2, 2.5),
            (13, side * 13, z + 5, 7, 3), (24, side * 13, z + 5.4, 6.7, 4.2),
            (28, side * 13, z + 4, 3.6, 2.5),
        ]), slot="Legs", metal=.59, variant="legs")
        add(f"greave_pin_{suffix}", "#bb9867", ellipsoid(side * 13, 23, z + 9.5, 1.8, 1.8, .8),
            slot="Legs", metal=.51)

    add("neck", "#a8735d", loft([
        (103, 0, 0, 5.8, 5.3), (107, 0, .4, 5.7, 5.4), (114, 0, .6, 5, 5), (117, 0, 1.5, 4, 4),
    ]))
    add("face", "#bc876e", loft([
        (111, 0, 2, 2.4, 2.7), (113, 0, 2, 5.1, 5.4), (116, 0, 1.16, 7.3, 6.7),
        (120, 0, .5, 8.4, 7.7), (124, 0, .25, 8.8, 8), (129, 0, -.1, 8.6, 8.1),
        (133, 0, -.7, 7.4, 7.6), (137, 0, -1, 5.7, 6), (139, 0, -1, 2.7, 3.4),
    ], 28), ellipsoid(0, 121.6, 8.55, 1.55, 2.5, 2.5),
        ellipsoid(0, 123.6, 8.3, 1.14, 2.8, 1.15),
        ellipsoid(-8.35, 121.7, .2, 1.55, 2.77, 2.0), ellipsoid(8.35, 121.7, .2, 1.55, 2.77, 2.0))
    add("hair", "#422b33", loft([
        (120, .1, -5.8, 6.7, 2.3), (125, 0, -4.5, 8.7, 4.6), (130, 0, -1.5, 9.1, 7.5),
        (133, 0, -.6, 8.1, 8.5), (137.2, -.55, -1.1, 7, 7.5),
        (140, -1.5, -1.9, 4.9, 5.5), (141, -1.9, -2.1, 2.3, 3),
    ], 22), ellipsoid(-7.8, 126, 1.1, 1.05, 3.3, 4.4), ellipsoid(7.8, 126.5, 1.1, 1.1, 2.7, 4.4),
        ellipsoid(0, 118, -8.1, 2.6, 6.3, 2.4), slot="Head", absent=True)
    add("hair_highlights", "#603c3e",
        *(ellipsoid(-3.9 + index * 1.45, 136 + sin(index * .6) * 2.4, 2 - index * .6, .95, 1.4, 5)
          for index in range(5)), slot="Head", absent=True)
    add("beard", "#503437", loft([
        (109.7, 0, 5.1, 1.45, 1.5), (111.1, 0, 5.4, 3.75, 2.6),
        (113.6, 0, 5.6, 5, 3.65), (116.1, 0, 5.2, 6.4, 3.55), (117.2, 0, 5.2, 6, 2.45),
    ]), ellipsoid(-3.35, 117.3, 7.2, 2.4, 1.05, 1.3),
        ellipsoid(3.35, 117.3, 7.2, 2.4, 1.05, 1.3),
        ellipsoid(-6.45, 118.3, 3.05, 1.6, 2.9, 1.3), ellipsoid(6.45, 118.3, 3.05, 1.6, 2.9, 1.3))
    add("eyes_and_brows", "#4e353a",
        *(ellipsoid(x, y, z, width, height, depth, 12, 6)
          for x, y, z, width, height, depth in (
              (-3.55,124.2,7.7,2.35,1.15,1.1),(3.55,124.2,7.7,2.35,1.15,1.1),
              (-3.6,126.0,7.8,2.65,.55,.85),(3.6,126.0,7.8,2.65,.55,.85),
              (0,116.8,8.6,2.7,.29,.25),
          )))
    add("eyes", "#b8a595",
        ellipsoid(-3.5,124.1,8.62,1.58,.46,.34), ellipsoid(3.5,124.1,8.62,1.58,.46,.34))
    add("iris", "#47494c",
        ellipsoid(-3.58,124.14,8.96,.59,.49,.2), ellipsoid(3.42,124.14,8.96,.59,.49,.2))

    add("helmet_shell", "#94949e", loft([
        (124, 0, -1.1, 9.65, 8.9), (127, 0, -1.4, 10.3, 9.2),
        (133.8, 0, -1.4, 9.2, 9.7), (138.2, 0, -1.4, 6.4, 7.2),
        (141.3, 0, -1.6, 3.4, 4.3), (142.5, 0, -2.1, .6, 1.4),
    ], 24), *(loft([
        (113, side * 7.8, 2.4, 1.55, 2.5), (118, side * 8.8, 1.65, 2, 5.2),
        (125.5, side * 8.6, .9, 2.65, 6.9), (128, side * 7.9, -.1, 2, 6.5),
    ]) for side in (-1, 1)), slot="Head", metal=.59, variant="helmet")
    add("helmet_rim", "#c7a477", loft([
        (125.9, 0, -1.15, 10.35, 9.17), (127.4, 0, -1.15, 10.51, 9.57),
        (128.4, 0, -1.1, 10.29, 9.4),
    ], 24), loft([
        (118.7, 0, 9.44, .75, .9), (122, 0, 9.1, 1.15, 1.4), (127, 0, 8.7, 1.35, 1),
    ], 10), slot="Head", metal=.57)

    add("chest_plate", "#858a99", loft([
        (65.5, 0, 0, 16.8, 12.4), (73, 0, .15, 19.3, 14.5), (83, 0, 1.2, 22.2, 15.9),
        (92, 0, 1, 24.4, 15), (99, 0, .55, 24.2, 13.1), (104, 0, .1, 17, 9.2),
        (106, 0, -.3, 11.8, 7.8),
    ], 24), slot="Chest", metal=.56, variant="armor")
    add("pauldrons", "#737a8b", *(loft([
        (86, side * 32, -.1, 6.9, 9.45), (91, side * 31, -.2, 9.8, 10.8),
        (97, side * 27.5, -.4, 11.9, 10.1), (102, side * 24.8, -.5, 9.6, 8.6),
        (106, side * 22, -.8, 5, 6.3),
    ]) for side in (-1, 1)), slot="Chest", metal=.54, variant="armor")
    add("armor_trim", "#b59874", loft([
        (98.3, 0, .55, 24.1, 13.81), (99.6, 0, .45, 23.9, 13.52),
    ], 24), *(loft([
        (88, side * 31.7, -.2, 8.4, 10.13), (89.3, side * 31.4, -.2, 9.35, 10.57),
    ]) for side in (-1, 1)),
        ellipsoid(.3, 87, 16.75, 4.8, 5.65, 1.4), slot="Chest", metal=.5)
    add("armor_medallion", "#5c4149", ellipsoid(.3, 87, 18, 2.65, 3.1, .72), slot="Chest", metal=.3)
    add("accessory_chain", "#d1a566", *(ellipsoid(
        x, 99 - 5.8 * (1 - abs(x) / 10), 15.05 - x * x * .024, .82, .85, .65, 8, 4,
    ) for x in range(-10, 11, 2)), ellipsoid(0, 91.15, 16.7, 2.7, 3.8, 1.3), slot="Accessory", metal=.52)
    add("accessory_gem", "#be6455", ellipsoid(0, 91.2, 17.87, 1.42, 2.12, .7), slot="Accessory", metal=.2)

    add("shield_edge", "#ac875d", loft([
        (25, -41, 13, 2.8, 1.4), (31, -41, 14, 9.2, 2.9), (43, -41, 15, 15, 4.3),
        (58, -41, 16, 17.6, 4.9), (70, -41, 15.5, 17.2, 4.3), (74, -40, 14.5, 12.5, 2.2),
        (76, -40, 14.5, 3.1, 1.35),
    ], 24), slot="Shield", metal=.51)
    add("shield_face", "#657b89", loft([
        (29, -41, 16, 2.3, .7), (34, -41, 16.4, 8.7, 2.1), (43.5, -41, 17, 13.3, 3.4),
        (58, -41, 18, 15.85, 4), (68.1, -41, 17.8, 15.45, 3.1),
        (71, -40.5, 17.2, 10.7, 1.7), (74, -40.2, 16.7, 2.6, .8),
    ], 24), slot="Shield", metal=.38, variant="shield")
    add("shield_detail", "#c2a27a", ellipsoid(-41, 53.5, 22, 6.1, 6.8, 2.8),
        *(ellipsoid(x, y, z, 1.1, 1.08, .7, 8, 4) for x, y, z in (
            (-41, 30, 16.9), (-52, 42, 18.4), (-30, 42, 18.4), (-56, 59, 18.2),
            (-26, 59, 18.2), (-50, 69, 19), (-32, 69, 19),
        )), slot="Shield", metal=.64)
    add("sword_grip", "#473137", loft([
        (34, 33, 12.2, 1.4, 1.7), (38, 34.7, 12, 1.75, 1.9),
        (45, 37.7, 11.8, 1.62, 1.75), (52, 40.8, 11, 1.5, 1.7),
    ], 12), slot="Weapon")
    add("sword_mounts", "#c09562",
        ellipsoid(33, 34.1, 12.1, 2.45, 2.5, 2.15),
        loft([(49.7, 40.1, 11, 6.3, 2.15), (51.2, 40.7, 11, 7.9, 2.5),
              (53.2, 41.4, 11, 7.65, 2.35), (54.2, 41.8, 11, 5.2, 1.63)]),
        slot="Weapon", metal=.6)
    add("sword_blade", "#9ca7af", loft([
        (53.2, 42, 11, 3.72, 1.28), (57.2, 44, 10.7, 3.45, 1.33), (67, 48.3, 10.2, 3.5, 1.33),
        (89.5, 58.3, 9.1, 3, 1.03), (105, 65.2, 8.3, 2.2, .82), (112.5, 68.6, 7.9, .15, .22),
    ], 10), slot="Weapon", metal=.47, variant="weapon")
    add("sword_fuller", "#5a5361", loft([
        (57.5, 44, 11.82, .68, .17), (61, 45.54, 11.84, .715, .19),
        (81.5, 54.68, 10.7, .67, .14), (101.5, 63.72, 9.34, .43, .13),
    ], 8), slot="Weapon", metal=.36, variant="fuller")
    return tuple(parts)


HERO_PARTS = build_hero()

# Material differences are deliberately subtler than the interface's rarity colors.
METAL_PALETTES = {
    "Common": "#aab3b3", "Uncommon": "#8ba6a5", "Rare": "#86a9c2",
    "Epic": "#9c8aa9", "Legendary": "#c8ab71",
}


def colors_for(gear):
    colors = {}
    for variant, slot in (("armor", "Chest"), ("helmet", "Head"), ("boots", "Boots"),
                          ("legs", "Legs"), ("weapon", "Weapon"), ("shield", "Shield")):
        item = gear.get(slot)
        if not item:
            continue
        name = item.name.casefold()
        if "leather" in name or "wooden" in name:
            colors[variant] = "#a48166" if variant == "weapon" else "#92664c"
            if variant == "weapon":
                colors["fuller"] = "#6d4a3c"
        elif slot == "Boots" and "wayfarer" in name:
            colors[variant] = "#9a7662"
        else:
            colors[variant] = METAL_PALETTES.get(item.rarity, "#8a969c")
    return colors
