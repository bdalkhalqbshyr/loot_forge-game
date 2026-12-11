"""World map data for the regional atlas."""

from dataclasses import dataclass

from systems.settlement_catalog import ROADS
from systems.world_terrain import SEA, biome, ground

ROUTES = ((-25, 5, 23, 5), (0, 5, 0, -22), (0, -22, 0, -44), *ROADS)


@dataclass(frozen=True)
class MapMarker:
    key: str
    name: str
    kind: str
    position: tuple | None
    detail: str
    status: str = ""
    discovered: bool = True


@dataclass(frozen=True)
class AtlasView:
    player: tuple
    area: str
    markers: tuple
    current_village: str | None
    threatened: bool
    routes: tuple = ROUTES


def terrain_samples(x, z, count, step):
    """Sample the regional heightfield in O(count²) for an atlas image tile."""
    for row in range(count):
        for column in range(count):
            xx, zz = x + column * step, z + row * step
            height = ground(xx, zz)
            yield column, row, height, "Water" if height < SEA else biome(xx, zz)
