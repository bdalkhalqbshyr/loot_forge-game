"""Deterministic voxel terrain, original landmarks, and a bounded column cache."""

from dataclasses import dataclass
from enum import IntEnum
from functools import lru_cache
from math import floor, inf

from systems.settlement_catalog import SOCIAL_SITES, VILLAGES, in_settlement, trail_distance
from systems.village_terrain import build_settlements


class Block(IntEnum):
    AIR = 0
    MEADOW = 1
    EARTH = 2
    STONE = 3
    WOOD = 4
    LEAVES = 5
    IRON = 6
    COAL = 7
    CRYSTAL = 8
    SAND = 9
    WATER = 10
    BRICKS = 11
    EMBERSTONE = 12
    BEDROCK = 13
    NEEDLES = 14
    BLOOM = 15
    PLASTER = 16
    TERRACOTTA = 17
    SLATE = 18
    WINDOW = 19
    FABRIC_TEAL = 20
    FABRIC_RUST = 21
    FABRIC_IRIS = 22
    TIMBER = 23
    MORTAR = 24
    LANTERN = 25
    COPPER = 26


CHUNK = 12
CEILING = 35
SEA = 3
SPAWN = (0.5, 5.0, 5.5)

# Item IDs belong to the catalog and are shared with the inventory and crafting.
DROPS = {
    Block.MEADOW: 1037, Block.EARTH: 1037, Block.STONE: 1036, Block.WOOD: 1003,
    Block.LEAVES: 1011, Block.NEEDLES: 1011, Block.IRON: 1001, Block.COAL: 1002,
    Block.CRYSTAL: 1008, Block.SAND: 1037, Block.BRICKS: 1036, Block.BLOOM: 1005,
}
BUILD_BLOCKS = (Block.WOOD, Block.STONE, Block.EARTH)
AUTOMATIC = (Block.AIR, Block.WATER)
PASSABLE = (*AUTOMATIC, Block.BLOOM)

LANDMARKS = (
    ("watchtower", "Cinderwatch Ruin", 1, -19),
    ("grove", "Glassroot Grove", -23, 9),
    ("arch", "The Broken Gate", 23, -6),
    ("foundry", "The Silent Foundry", 0, -39),
) + SOCIAL_SITES

BEACONS = {
    "watchtower": ("Cinderwatch", 1, 5, -22),
    "grove": ("Glassroot", -23, 5, 10),
    "arch": ("Broken Gate", 23, 5, -5),
    "foundry": ("Silent Foundry", 0, 5, -40),
}

SIDES = (
    ((1, 0, 0), ((1, 0, 1), (1, 0, 0), (1, 1, 0), (1, 1, 1)), .83),
    ((-1, 0, 0), ((0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)), .70),
    ((0, 1, 0), ((0, 1, 1), (1, 1, 1), (1, 1, 0), (0, 1, 0)), 1.00),
    ((0, -1, 0), ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)), .60),
    ((0, 0, 1), ((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)), .90),
    ((0, 0, -1), ((1, 0, 0), (0, 0, 0), (0, 1, 0), (1, 1, 0)), .76),
)


def chunk_at(x, z):
    return floor(x / CHUNK), floor(z / CHUNK)


def sample(x, z, salt=0):
    """Stable coordinate noise; Python's randomized hash is never used for generation."""
    state = (x * 374761393 + z * 668265263 + (1531 + salt) * 1442695041) & 0xffffffff
    state = (state ^ (state >> 13)) * 1274126177 & 0xffffffff
    return ((state ^ (state >> 16)) & 0xffffff) / 16777216


def field(x, z, scale, salt):
    """Interpolate lattice samples for continuous hills across chunk boundaries."""
    left, top = floor(x / scale), floor(z / scale)
    tx, tz = x / scale - left, z / scale - top
    tx, tz = tx * tx * (3 - 2 * tx), tz * tz * (3 - 2 * tz)
    north = sample(left, top, salt) * (1 - tx) + sample(left + 1, top, salt) * tx
    south = sample(left, top + 1, salt) * (1 - tx) + sample(left + 1, top + 1, salt) * tx
    return north * (1 - tz) + south * tz


@lru_cache(maxsize=24000)
def ground(x, z):
    if in_settlement(x, z, extra=3):
        return 4
    hills = field(x, z, 23, 7) * 6 + field(x, z, 8, 16) * 3
    height = max(2, min(9, int(hills + .25)))
    # Feather the authored level paths into the hills, including at chunk borders.
    ramp = min(
        max(abs(x) - 7, abs(z) - 7, 0),
        max(abs(x) - 2, -z - 24, z, 0),
        max(abs(x) - 23, abs(z - 5) - 1, 0),
        trail_distance(x, z),
        *(max(abs(x - lx) - 2, abs(z - lz) - 2, 0) for _, _, lx, lz in LANDMARKS),
    )
    return max(4 - ramp, min(4 + ramp, height))


@lru_cache(maxsize=24000)
def biome(x, z):
    if abs(x) <= 10 and abs(z) <= 11:
        return "Ember Meadow"
    heat = field(x, z, 26, 381)
    if x > 14 and z < 8 or heat < .31:
        return "Copper Barrens"
    if x < -11 or heat > .58:
        return "Glassroot Woods"
    return "Ember Meadow"


@lru_cache(maxsize=24000)
def tree(x, z):
    if max(abs(x), abs(z)) < 10 or ground(x, z) <= SEA or in_settlement(x, z, extra=3):
        return False
    if abs(x) <= 3 and -24 <= z <= 1 or abs(z - 5) <= 2 or trail_distance(x, z) <= 1:
        return False
    if any(max(abs(x - lx), abs(z - lz)) <= 4 for _, _, lx, lz in LANDMARKS):
        return False
    density = {"Glassroot Woods": .17, "Ember Meadow": .065, "Copper Barrens": .025}
    return x % 3 == 1 and z % 3 == 1 and sample(x, z, 97) < density[biome(x, z)] * 7


def authored_blocks():
    """Hand-built landmarks sit on top of the generated terrain."""
    layout = {}

    def add(x, y, z, material):
        layout.setdefault((x, z), {})[y] = material

    for z in range(-5, -1):
        for x in range(-3, 4):
            add(x, 4, z, Block.BRICKS)
    for x in (-4, 4):
        for y in range(5, 8):
            add(x, y, -4, Block.BRICKS)
        add(x, 8, -4, Block.EMBERSTONE)
    add(0, 5, -3, Block.EMBERSTONE)
    for z in (-8, -12, -16):
        add(-2, 5, z, Block.BRICKS)
        add(-2, 6, z, Block.EMBERSTONE)
        add(2, 5, z, Block.STONE)
    for x, z in ((-9, 5), (-16, 6), (11, 5), (18, 5)):
        if not in_settlement(x, z):
            add(x, ground(x, z) + 1, z, Block.EMBERSTONE)
    for x in range(-2, 5):
        for z in range(-23, -17):
            if x in (-2, 4) or z == -23 or z == -18 and x not in (0, 1, 2):
                stop = 8 + int(sample(x, z, 4) * 4)
                for y in range(5, stop):
                    if z != -23 or x % 2 == 0 or y != 7:
                        add(x, y, z, Block.BRICKS)
    add(1, 5, -22, Block.EMBERSTONE)
    for x in (-25, -23, -21):
        add(x, ground(x, 9) + 1, 9, Block.CRYSTAL)
        add(x, ground(x, 10) + 1, 10, Block.BRICKS)
    for x in (20, 26):
        for y in range(5, 11):
            add(x, y, -6, Block.BRICKS)
    for x in range(21, 26):
        add(x, 10 + (1 if x in (22, 23, 24) else 0), -6, Block.BRICKS)
    add(23, 12, -6, Block.EMBERSTONE)
    for x, z in ((-3, -26), (-1, -31), (0, -35)):
        add(x, ground(x, z) + 1, z, Block.EMBERSTONE)
    for x in range(-3, 4):
        for z in range(-42, -37):
            if x in (-3, 3) or z == -42:
                for y in range(5, 8 + (z == -42) * 2):
                    add(x, y, z, Block.BRICKS)
            if abs(x) <= 2:
                add(x, 4, z, Block.BRICKS)
    for _, x, y, z in BEACONS.values():
        add(x, y, z, Block.EMBERSTONE)
    for key, decoration in build_settlements(Block, ground, VILLAGES).items():
        layout.setdefault(key, {}).update(decoration)
    return layout


FEATURES = authored_blocks()


@lru_cache(maxsize=18000)
def column(x, z):
    height, zone = ground(x, z), biome(x, z)
    road = abs(x) <= 2 and -24 <= z <= 0 or abs(z - 5) <= 1 and -23 <= x <= 23 or trail_distance(x, z) == 0
    top = Block.SAND if height <= SEA or zone == "Copper Barrens" else Block.MEADOW
    if road:
        top = Block.EARTH
    tiles = [Block.BEDROCK]
    for y in range(1, height):
        vein = sample(x + y * 113, z - y * 11, 522)
        tiles.append(Block.IRON if vein < .080 else Block.COAL if vein < .15 else
                     Block.EARTH if y == height - 1 and top == Block.MEADOW else Block.STONE)
    tiles.append(top)
    tiles.extend([Block.WATER] * max(0, SEA - height))
    tiles.extend([Block.AIR] * (max(height, SEA, height + 10) + 1 - len(tiles)))
    if not road and top == Block.MEADOW and height > SEA and sample(x, z, 872) < .085:
        tiles[height + 1] = Block.BLOOM
    for tx in range(x - 2, x + 3):
        if tx % 3 != 1:
            continue
        for tz in range(z - 2, z + 3):
            if not tree(tx, tz):
                continue
            trunk = ground(tx, tz) + 1
            tall = int(sample(tx, tz, 461) * 3) + 3
            if (tx, tz) == (x, z):
                for y in range(trunk, trunk + tall):
                    tiles[y] = Block.WOOD
            leaf = Block.NEEDLES if biome(tx, tz) == "Glassroot Woods" else Block.LEAVES
            offset = abs(tx - x) + abs(tz - z)
            for tier, radius in ((-1, 2), (0, 3), (1, 2), (2, 1)):
                y = trunk + tall + tier
                if offset <= radius and y < len(tiles) and tiles[y] in (Block.AIR, Block.BLOOM):
                    tiles[y] = leaf
    for y, material in FEATURES.get((x, z), {}).items():
        while y >= len(tiles):
            tiles.append(Block.AIR)
        tiles[y] = material
    while tiles[-1] == Block.AIR:
        tiles.pop()
    return tuple(tiles)


@dataclass(frozen=True)
class Hit:
    block: tuple
    previous: tuple
    distance: float
    material: Block


class Terrain:
    """Store sparse changes to the seed and invalidate chunk borders after edits."""

    def __init__(self, edits=()):
        self.edits = {}
        self.extra_heights = {}
        self.changed = set()
        self.version = 0
        self._saved_edits = ()
        self.restore(edits)

    @staticmethod
    def original(x, y, z):
        if y < 0:
            return Block.BEDROCK
        values = column(x, z)
        return values[y] if y < len(values) else Block.AIR

    def at(self, x, y, z):
        if y < 0:
            return Block.BEDROCK
        key = (x, y, z)
        if key in self.edits:
            return self.edits[key]
        return self.original(x, y, z)

    def set_block(self, key, material):
        x, y, z = key
        if not 0 < y <= CEILING:
            return False
        material = Block(material)
        if material > Block.BLOOM:
            return False
        if self.at(*key) == material:
            return False
        if material == self.original(*key):
            self.edits.pop(key, None)
        else:
            self.edits[key] = material
            if material != Block.AIR:
                self.extra_heights[x, z] = max(y, self.extra_heights.get((x, z), 0))
        self._mark(x, z)
        return True

    def _mark(self, x, z):
        for offset_x, offset_z in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            self.changed.add(chunk_at(x + offset_x, z + offset_z))
        self.version += 1
        self._saved_edits = None

    def restore(self, edits):
        restored = {(x, y, z): Block(material) for x, y, z, material in edits}
        for x, y, z in self.edits.keys() | restored.keys():
            if self.edits.get((x, y, z)) != restored.get((x, y, z)):
                self._mark(x, z)
        self.edits = restored
        self.extra_heights.clear()
        for (x, y, z), material in restored.items():
            if material != Block.AIR:
                self.extra_heights[x, z] = max(y, self.extra_heights.get((x, z), 0))
        self._saved_edits = edits

    def snapshot(self):
        if self._saved_edits is None:
            self._saved_edits = tuple(sorted((*key, int(material)) for key, material in self.edits.items()))
        return self._saved_edits

    def highest(self, x, z):
        return max(len(column(x, z)) - 1, self.extra_heights.get((x, z), 0))

    def top_visible(self, x, z):
        for y in range(self.highest(x, z), -1, -1):
            material = self.at(x, y, z)
            if material != Block.AIR:
                return y, material
        return 0, Block.BEDROCK

    def surface(self, x, z, limit=None):
        highest = self.highest(x, z)
        if limit is not None:
            highest = min(highest, limit)
        for y in range(highest, -1, -1):
            if self.at(x, y, z) not in PASSABLE:
                return y + 1
        return 1

    def ray(self, origin, direction, distance, passable=AUTOMATIC):
        """Walk crossed voxels in order with a 3D grid DDA."""
        cell = [floor(coordinate) for coordinate in origin]
        step = [1 if component >= 0 else -1 for component in direction]
        interval = [abs(1 / component) if component else inf for component in direction]
        horizon = [
            ((cell[axis] + (step[axis] > 0)) - origin[axis]) / direction[axis] if direction[axis] else inf
            for axis in range(3)
        ]
        travelled, previous = 0, tuple(cell)
        while travelled <= distance:
            material = self.at(*cell)
            if material not in passable:
                return Hit(tuple(cell), previous, travelled, material)
            previous = tuple(cell)
            axis = min(range(3), key=horizon.__getitem__)
            travelled = horizon[axis]
            horizon[axis] += interval[axis]
            cell[axis] += step[axis]
        return None

    def faces(self, index):
        """Emit exposed cube faces only. O(chunk area × visible height)."""
        begin_x, begin_z = (chunk * CHUNK for chunk in index)
        for x in range(begin_x, begin_x + CHUNK):
            for z in range(begin_z, begin_z + CHUNK):
                for y in range(1, self.highest(x, z) + 1):
                    material = self.at(x, y, z)
                    if material == Block.AIR:
                        continue
                    for side, (normal, corners, shade) in enumerate(SIDES):
                        dx, dy, dz = normal
                        neighbor = self.at(x + dx, y + dy, z + dz)
                        visible = neighbor in (Block.AIR, Block.BLOOM)
                        if material != Block.WATER and neighbor == Block.WATER:
                            visible = True
                        if visible:
                            yield x, y, z, material, side, corners, shade
