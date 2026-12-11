"""Deterministic short patrols, sight checks, and village activity."""

from dataclasses import dataclass
from math import atan2, floor, hypot

from systems.errors import GameError
from systems.settlement_catalog import BY_SITE, PEOPLE, RESIDENTS, in_settlement
from systems.world_terrain import PASSABLE, ground


@dataclass(frozen=True)
class ResidentView:
    key: str
    name: str
    role: str
    coat: str
    skin: str
    hair: str
    pose: tuple
    stride: float


class VillageLife:
    """Keep village NPC positions in sync across simulation, rendering, and reach checks."""

    def __init__(self, terrain):
        self.terrain = terrain
        self._sample_key = None
        self._sample = ()

    @staticmethod
    def safe(x, z):
        if in_settlement(x, z, extra=1):
            return True
        return any(hypot(x - BY_SITE[key][1] - .5, z - BY_SITE[key][2] - .5) <= 4.1
                   for key in ("moonwater", "windcall"))

    def _location(self, x, z):
        xx, zz = floor(x), floor(z)
        height = self.terrain.surface(xx, zz, ground(xx, zz) + 1)
        if self.terrain.at(xx, height, zz) not in PASSABLE or self.terrain.at(xx, height + 1, zz) not in PASSABLE:
            return None
        return height

    def _pose(self, profile, seconds, offset):
        # Each resident spends roughly half the loop working at their post.
        moment = (seconds + offset * 2.4) % 28
        routes = profile.routes
        position, yaw, stride = routes[0], 0, 0
        if moment >= 12:
            segment = min(len(routes) - 1, int((moment - 12) / 4))
            start, finish = routes[segment], routes[(segment + 1) % len(routes)]
            blend = min(1., (moment - 12 - segment * 4) / 2.9)
            position = tuple(a + (b - a) * blend for a, b in zip(start, finish))
            yaw = atan2(finish[0] - start[0], start[1] - finish[1])
            stride = seconds * 7.8 if blend < 1 else 0
        y = self._location(*position)
        if y is None:
            for point in routes:
                y = self._location(*point)
                if y is not None:
                    position, stride = point, 0
                    break
        if y is None:
            return None
        return ResidentView(profile.key, profile.name, profile.role, profile.coat, profile.skin, profile.hair,
                            (position[0], y, position[1], yaw), stride)

    def visible(self, x, z, seconds):
        key = (x, z, seconds, self.terrain.version)
        if key != self._sample_key:
            self._sample_key = key
            self._sample = tuple(
                view for offset, profile in enumerate(RESIDENTS)
                if hypot(x - profile.routes[0][0], z - profile.routes[0][1]) <= 29
                and (view := self._pose(profile, seconds, offset)) is not None
            )
        return self._sample

    def map_positions(self, seconds):
        """Return all residents at their current patrol positions."""
        return {profile.key: view.pose for index, profile in enumerate(RESIDENTS)
                if (view := self._pose(profile, seconds, index)) is not None}

    def contact(self, x, y, z, seconds, resident_key=None):
        """Find a resident in speaking range with a clear line of sight."""
        nearby = []
        for resident in self.visible(x, z, seconds):
            if resident_key is not None and resident.key != resident_key:
                continue
            rx, ry, rz, _ = resident.pose
            separation = hypot(rx - x, rz - z)
            if separation > 3.25 or abs(ry - y) > 1.5:
                continue
            offset = rx - x, ry - y - .25, rz - z
            distance = hypot(*offset)
            obstruction = self.terrain.ray((x, y + 1.55, z),
                                           tuple(axis / max(.001, distance) for axis in offset),
                                           max(0, distance - .13), PASSABLE)
            if obstruction is None:
                nearby.append((separation, resident))
        return min(nearby, default=(0, None), key=lambda entry: entry[0])[1]

    def require(self, x, y, z, seconds, resident_key):
        resident = self.contact(x, y, z, seconds, resident_key)
        if resident is not None:
            return resident
        profile = PEOPLE.get(resident_key)
        raise GameError(f"Move closer to {profile.name} to talk." if profile else "There is nobody close enough to talk to.")
