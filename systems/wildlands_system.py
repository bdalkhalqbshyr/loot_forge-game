"""Ashwild movement, block interactions, exploration, and stylized RPG combat."""

from dataclasses import dataclass
from math import atan2, cos, floor, hypot, inf, pi, sin

from systems.errors import GameError
from systems.settlement_catalog import OUTPOSTS, in_settlement
from systems.village_life import VillageLife
from systems.world_terrain import (
    AUTOMATIC, BEACONS, BUILD_BLOCKS, CEILING, DROPS, LANDMARKS, PASSABLE, SPAWN, Block, Terrain,
    biome, chunk_at, ground, sample,
)

REACH = 4.8
MELEE_RANGE = 3.15
HERO_RADIUS = .27
HERO_HEIGHT = 1.72
EYES = 1.57


@dataclass(frozen=True)
class Creature:
    name: str
    family: str
    health: int
    damage: int
    speed: float
    gold: int
    xp: int


MOSS = Creature("Mossling", "moss", 26, 8, 2.05, 9, 23)
CINDER = Creature("Cinder imp", "cinder", 36, 11, 2.7, 17, 34)
WARDEN = Creature("Ruin warden", "warden", 57, 16, 1.7, 34, 58)
BELLKEEPER = Creature("The Bellkeeper", "bellkeeper", 155, 23, 1.75, 95, 135)


@dataclass
class Enemy:
    key: str
    creature: Creature
    home: tuple
    x: float
    y: float
    z: float
    age: float = 0
    hp: int = 0
    yaw: float = 0
    cooldown: float = 0
    windup: float = 0
    flash: float = 0
    aggro: bool = False
    stunned: float = 0


@dataclass(frozen=True)
class WorldChanges:
    edits: tuple = ()
    ledger: tuple = ()
    metrics: tuple = ()


@dataclass(frozen=True)
class Input:
    forward: int = 0
    across: int = 0
    sprint: bool = False
    jump: bool = False
    guard: bool = False


@dataclass(frozen=True)
class Aim:
    block: object = None
    enemy: object = None


class Wildlands:
    """A streamed world. Sparse edits and one-time rewards are durable."""

    def __init__(self, changes=WorldChanges(), checkpoint=None):
        self.terrain = Terrain(changes.edits)
        self.villagers = VillageLife(self.terrain)
        self.ledger = set(changes.ledger)
        self._ledger_view = changes.ledger
        self.metrics = {(kind, target): count for kind, target, count in changes.metrics}
        self._metric_view = changes.metrics
        point = checkpoint if checkpoint is not None else (*SPAWN, 0, -.10)
        self.x, self.y, self.z, self.yaw, self.pitch = point
        self.vy = 0
        self.grounded = False
        self.guard = False
        self.parry_window = 0.
        self.dodge_time = self.dodge_cooldown = 0.
        self.dodge_direction = (0., 0.)
        self.dodge_origin = None
        self.dodge_credited = self.evading = False
        self.combo = 0
        self.combo_time = 0.
        self.stamina = 100.0
        self.attack_delay = 0.0
        self.swing = 0.0
        self.damage_flash = 0.0
        self.time = 0.0
        self.enemies = {}
        self.active_region = None
        self.arrival = None
        self.aim = Aim()
        self.selected = 0
        self.message = "Follow the west road to Willowcross. Press T to talk to a nearby resident."
        self.respawn_if_blocked()
        self.stream_creatures()
        self.update_aim()

    def checkpoint(self):
        return tuple(round(value, 3) for value in (self.x, self.y, self.z, self.yaw, self.pitch))

    def changes(self):
        return WorldChanges(self.terrain.snapshot(), self._ledger_view, self._metric_view)

    def restore_changes(self, state):
        self.terrain.restore(state.edits)
        if state.metrics != self._metric_view:
            self.metrics = {(kind, target): count for kind, target, count in state.metrics}
            self._metric_view = state.metrics
        if state.ledger != self._ledger_view:
            self.ledger = set(state.ledger)
            self._ledger_view = state.ledger
            self.active_region = None
            self.stream_creatures()
        self.respawn_if_blocked()
        self.update_aim()

    def note(self, message):
        self.message = message

    def remember(self, tag):
        if tag in self.ledger:
            return False
        self.ledger.add(tag)
        self._ledger_view = tuple(sorted(self.ledger))
        return True

    def record(self, kind, target="*", count=1):
        key = (kind, str(target))
        self.metrics[key] = self.metrics.get(key, 0) + count
        self._metric_view = tuple(sorted((key[0], key[1], total) for key, total in self.metrics.items()))

    def objective_count(self, kind, target):
        prefix = {"discover": "site:", "vanquish": "foe:", "light": "beacon:", "talk": "talk:"}.get(kind)
        if prefix:
            return int(prefix + target in self.ledger)
        return self.metrics.get((kind, target), 0)

    def nearby_beacon(self):
        for key, (name, x, y, z) in BEACONS.items():
            if hypot(self.x - x - .5, self.z - z - .5) <= 2.6 and abs(self.y - y) < 2.4:
                return key, name, "beacon:" + key in self.ledger
        return None

    def light_beacon(self):
        near = self.nearby_beacon()
        if near is None:
            raise GameError("Move beside a beacon to light it.")
        key, name, lit = near
        if lit:
            raise GameError(f"The {name} beacon is already burning.")
        self.remember("beacon:" + key)
        self.note(f"{name} beacon lit. The signal can be seen from camp.")

    def look(self, yaw, pitch):
        self.yaw = (self.yaw + yaw + pi) % (2 * pi) - pi
        self.pitch = max(-1.28, min(1.28, self.pitch + pitch))
        self.update_aim()

    def _arrive(self, position):
        self.x, self.y, self.z = position
        self.yaw, self.pitch, self.vy = 0, -.10, 0
        self.guard, self.grounded = False, True
        self.parry_window = self.dodge_time = self.dodge_cooldown = 0.
        self.dodge_origin = None
        self.evading = False
        self.combo = self.combo_time = 0
        self.attack_delay = self.swing = 0
        self.damage_flash = 0.
        for enemy in self.enemies.values():
            enemy.aggro = False
            enemy.windup = 0
        self.active_region = None
        self.stream_creatures()
        self.update_aim()

    def recall(self):
        self._arrive(SPAWN)
        self.stamina = 100

    def travel_threatened(self):
        if self.villagers.safe(self.x, self.z) or self.protected((floor(self.x), 4, floor(self.z))):
            return False
        return any(foe.hp > 0 and (foe.aggro or foe.windup > 0)
                   and hypot(foe.x - self.x, foe.z - self.z) < 9
                   and abs(foe.y - self.y) < 3 for foe in self.enemies.values())

    def travel_to(self, village):
        """Find a clear landing inside the village before moving the player."""
        if self.travel_threatened():
            raise GameError("Deal with nearby enemies before fast traveling.")
        for dx, dz in ((0, 0), (0, 2), (0, 3), (2, 1), (-2, 1), (0, -2), (1, 0), (-1, 0)):
            cx, cz = village.x + dx, village.z + dz
            x, z = cx + .5, cz + .5
            y = self.terrain.surface(cx, cz, 5)
            if self.terrain.at(cx, y - 1, cz) not in PASSABLE and not self._blocked(x, y, z):
                self._arrive((x, y, z))
                self.arrival = village.key
                self.note(f"Arrived in {village.name}. Press T near a resident to talk.")
                return
        raise GameError(f"The arrival point at {village.name} is obstructed.")

    def respawn_if_blocked(self):
        if self._blocked(self.x, self.y, self.z):
            self.y = self.terrain.surface(floor(self.x), floor(self.z)) + .001
            self.vy = 0
            if self._blocked(self.x, self.y, self.z):
                self.recall()

    def _blocked(self, x, y, z, radius=HERO_RADIUS, height=HERO_HEIGHT):
        for xx in range(floor(x - radius), floor(x + radius) + 1):
            for zz in range(floor(z - radius), floor(z + radius) + 1):
                for yy in range(floor(y + .002), floor(y + height - .002) + 1):
                    if self.terrain.at(xx, yy, zz) not in PASSABLE:
                        return True
        return False

    def _walk(self, dx, dz):
        for delta_x, delta_z in ((dx, 0), (0, dz)):
            if not delta_x and not delta_z:
                continue
            x, z = self.x + delta_x, self.z + delta_z
            if self._blocked(x, self.y, z):
                if not self.grounded or self._blocked(x, self.y + 1.01, z):
                    continue
                self.y += 1.01
            self.x, self.z = x, z

    def _fall(self, dt):
        self.vy = max(-18, self.vy - dt * 18)
        new_y = self.y + self.vy * dt
        if not self._blocked(self.x, new_y, self.z):
            self.y = new_y
            self.grounded = False
            return
        self.grounded = self.vy <= 0
        if self.grounded:
            ground = floor(new_y + .002) + 1
            if not self._blocked(self.x, ground, self.z):
                self.y = ground
        self.vy = 0

    def dodge(self, forward, across):
        if self.dodge_cooldown:
            raise GameError("A moment before you can dodge again.")
        if self.stamina < 22:
            raise GameError("You need 22 stamina to dodge.")
        if not self.grounded:
            raise GameError("Land before dodging.")
        if not forward and not across:
            forward = 1
        dx = sin(self.yaw) * forward + cos(self.yaw) * across
        dz = -cos(self.yaw) * forward + sin(self.yaw) * across
        length = hypot(dx, dz)
        self.dodge_direction = dx / length, dz / length
        self.dodge_origin = (self.x, self.y, self.z)
        self.dodge_time, self.dodge_cooldown = .23, .72
        self.dodge_credited = False
        self.evading = True
        self.stamina -= 22
        self.guard = False
        self.parry_window = 0
        self.note("Sidestep")

    def select(self, index):
        if 0 <= index < len(BUILD_BLOCKS):
            self.selected = index

    def mine_target(self):
        hit = self.aim.block
        if hit is None:
            raise GameError("Aim at a nearby block.")
        if hit.material in (Block.BEDROCK, Block.EMBERSTONE) or hit.material not in DROPS:
            raise GameError("This stone is bound to the land.")
        if self.protected(hit.block):
            raise GameError("The guild keeps the campsite intact.")
        return hit.block, hit.material

    def build_target(self):
        hit = self.aim.block
        if hit is None or hit.block == hit.previous:
            raise GameError("Aim at a face to place the next block.")
        cell = hit.previous
        if cell[1] >= CEILING:
            raise GameError("The Ashwild's build limit is 35 blocks.")
        if self.protected(cell):
            raise GameError("Build just outside the guild's camp.")
        if self.terrain.at(*cell) not in AUTOMATIC:
            raise GameError("That space is occupied.")
        if self._overlaps(cell, self.x, self.y, self.z, HERO_RADIUS, HERO_HEIGHT):
            raise GameError("Step back before placing a block there.")
        if any(self._overlaps(cell, foe.x, foe.y, foe.z, .38, 1.5) for foe in self.enemies.values()):
            raise GameError("A creature is in the way.")
        return cell, BUILD_BLOCKS[self.selected]

    @staticmethod
    def protected(cell):
        x, y, z = cell
        return (abs(x) <= 4 and -5 <= z <= 6 and y <= 8) or in_settlement(x, z) is not None

    @staticmethod
    def _overlaps(cell, x, y, z, radius, height):
        a, b, c = cell
        return a < x + radius and a + 1 > x - radius and b < y + height and b + 1 > y and c < z + radius and c + 1 > z - radius

    def direction(self):
        normal = cos(self.pitch)
        return sin(self.yaw) * normal, sin(self.pitch), -cos(self.yaw) * normal

    @staticmethod
    def _box_hit(origin, vector, foe):
        low, high = 0, inf
        bounds = ((foe.x - .50, foe.x + .50), (foe.y, foe.y + 1.6), (foe.z - .50, foe.z + .50))
        for value, speed, (near, far) in zip(origin, vector, bounds):
            if abs(speed) < 1e-8:
                if not near <= value <= far:
                    return inf
                continue
            first, last = sorted(((near - value) / speed, (far - value) / speed))
            low, high = max(low, first), min(high, last)
            if low > high:
                return inf
        return low

    def update_aim(self):
        origin = (self.x, self.y + EYES, self.z)
        direction = self.direction()
        block = self.terrain.ray(origin, direction, REACH)
        distance = min(MELEE_RANGE, block.distance if block else MELEE_RANGE)
        enemy = None
        for foe in self.enemies.values():
            if foe.hp <= 0:
                continue
            hit = self._box_hit(origin, direction, foe)
            if hit <= distance:
                distance, enemy = hit, foe
        self.aim = Aim(block, enemy)

    def strike(self, attack, critical_chance):
        """Spend stamina and resolve the nearest unoccluded foe within melee reach."""
        foe = self.aim.enemy
        if self.dodge_time > 0:
            raise GameError("Finish your sidestep before swinging.")
        if self.attack_delay > 0:
            raise GameError("Let your swing recover.")
        if self.stamina < 12:
            raise GameError("Catch your breath before swinging again.")
        self.attack_delay, self.swing = .44, .30
        self.stamina -= 12
        if foe is None:
            self.combo = self.combo_time = 0
            return None, False, 0
        self.combo = self.combo % 3 + 1 if self.combo_time else 1
        self.combo_time = 1.05
        critical = sample(floor(self.x * 1000), floor(self.time * 1000), 839) < critical_chance / 100
        power = 1.46 if self.combo == 3 else .92
        strength = max(1, round(attack * power * (1.48 if critical else 1)))
        foe.hp = max(0, foe.hp - strength)
        foe.flash = .19
        foe.aggro = True
        if self.combo == 3:
            foe.stunned = .40
            foe.windup = 0
        if foe.hp == 0:
            self.remember("foe:" + foe.key)
            self.record("hunt", foe.creature.family)
        self.update_aim()
        return foe, critical, strength

    def _spawn(self, key, profile, x, z):
        if key in self.enemies or "foe:" + key in self.ledger:
            return
        y = float(self.terrain.surface(floor(x), floor(z), ground(floor(x), floor(z)) + 1))
        self.enemies[key] = Enemy(key, profile, (x, z), x, y, z, hp=profile.health)

    def stream_creatures(self):
        region = chunk_at(self.x, self.z)
        if self.active_region == region:
            return
        self.active_region = region
        self.enemies = {key: foe for key, foe in self.enemies.items()
                        if "foe:" + key not in self.ledger and hypot(foe.home[0] - self.x, foe.home[1] - self.z) < 31}
        for key, profile, x, z in (
            ("meadow-moss", MOSS, .55, -11.4),
            ("ruin-moss", MOSS, -3.7, -14.7),
            ("ruin-warden", WARDEN, 1.5, -21.7),
            ("glassroot-imp", CINDER, -22.5, 8.5),
            ("broken-gate-warden", WARDEN, 23.4, -7.9),
            ("bellkeeper", BELLKEEPER, 1.55, -40.65),
            ("quarry-scrapper", CINDER, 35.8, 17.4),
        ):
            if hypot(x - self.x, z - self.z) < 29:
                self._spawn(key, profile, x, z)
        for cx in range(region[0] - 2, region[0] + 3):
            for cz in range(region[1] - 2, region[1] + 3):
                if max(abs(cx), abs(cz)) < 2 or sample(cx, cz, 121) > .80:
                    continue
                x = cx * 12 + 2 + sample(cx, cz, 11) * 8
                z = cz * 12 + 2 + sample(cx, cz, 312) * 8
                if hypot(x - self.x, z - self.z) < 27 and not self.villagers.safe(x, z):
                    profile = {"Ember Meadow": MOSS, "Glassroot Woods": CINDER, "Copper Barrens": WARDEN}
                    self._spawn(f"{cx}/{cz}", profile[biome(floor(x), floor(z))], x, z)

    def _foe_move(self, foe, dx, dz, dt):
        gap = hypot(dx, dz)
        if gap < .1:
            return
        foe.yaw = atan2(dx, -dz)
        speed = min(foe.creature.speed * dt, gap)
        for move_x, move_z in ((dx / gap * speed, 0), (0, dz / gap * speed)):
            x, z = foe.x + move_x, foe.z + move_z
            limit = floor(foe.y + .1)
            height = self.terrain.surface(floor(x), floor(z), limit)
            if (not self.villagers.safe(x, z) and abs(height - foe.y) <= 1.1
                    and not self._blocked(x, height, z, .31, 1.48)):
                foe.x, foe.y, foe.z = x, height, z

    def _clear_strike(self, foe, pose=None):
        origin = (foe.x, foe.y + 1.05, foe.z)
        x, y, z = pose or (self.x, self.y, self.z)
        offset = x - origin[0], y + 1.05 - origin[1], z - origin[2]
        distance = hypot(*offset)
        if distance <= .01:
            return True
        direction = tuple(value / distance for value in offset)
        return self.terrain.ray(origin, direction, distance, PASSABLE) is None

    def tick(self, dt, control, speed):
        """Step the simulation and return successful enemy attacks and a discovery."""
        dt = min(.065, max(0, dt))
        self.time += dt
        self.attack_delay = max(0, self.attack_delay - dt)
        self.swing = max(0, self.swing - dt)
        self.damage_flash = max(0, self.damage_flash - dt)
        self.dodge_cooldown = max(0, self.dodge_cooldown - dt)
        self.combo_time = max(0., self.combo_time - dt)
        if not self.combo_time:
            self.combo = 0
        guard_before = self.guard
        self.guard = control.guard and self.stamina > 3 and self.dodge_time <= 0
        self.parry_window = max(0., self.parry_window - dt) if self.guard else 0.
        if self.guard and not guard_before:
            self.parry_window = .23
        running = (control.sprint and not self.guard and self.stamina > 5 and self.dodge_time <= 0
                   and (control.forward or control.across))
        recovery = 8 if self.attack_delay > .16 or self.dodge_time > 0 else 24
        self.stamina = min(100, max(0, self.stamina + (-24 if running else -10 if self.guard else recovery) * dt))
        if control.jump and self.grounded and self.dodge_time <= 0:
            self.vy = 6.6
            self.grounded = False
        heading = self.yaw
        dx = sin(heading) * control.forward + cos(heading) * control.across
        dz = -cos(heading) * control.forward + sin(heading) * control.across
        scale = min(7.5, 4.15 + (speed - 10) * .07) * (1.5 if running else .55 if self.guard else 1)
        if self.terrain.at(floor(self.x), floor(self.y), floor(self.z)) == Block.WATER:
            scale *= .62
        scale *= dt / max(1, hypot(dx, dz))
        if self.dodge_time > 0:
            dash_x, dash_z = self.dodge_direction
            self._walk(dash_x * 10.5 * dt, dash_z * 10.5 * dt)
        else:
            self._walk(dx * scale, dz * scale)
        self._fall(dt)
        self.stream_creatures()
        village = in_settlement(self.x, self.z)
        if village is not None and self.arrival != village.key:
            self.note(f"Welcome to {village.name}. Press T near a resident to talk.")
        self.arrival = village.key if village else None

        attacks = []
        camping = self.protected((floor(self.x), 4, floor(self.z))) or self.villagers.safe(self.x, self.z)
        for foe in self.enemies.values():
            foe.flash = max(0, foe.flash - dt)
            if foe.hp <= 0:
                continue
            foe.age += dt
            foe.stunned = max(0, foe.stunned - dt)
            if foe.stunned:
                continue
            foe.cooldown = max(0, foe.cooldown - dt)
            dx, dz = self.x - foe.x, self.z - foe.z
            gap = hypot(dx, dz)
            if camping or gap > 13:
                foe.aggro, foe.windup = False, 0
            elif gap < 7.5 and abs(self.y - foe.y) < 2:
                foe.aggro = True
            close = gap < 1.65 and abs(self.y - foe.y) < 1.3
            if foe.windup > 0:
                foe.windup -= dt
                if foe.windup <= 0:
                    foe.cooldown = 1.2
                    dodged_out = (self.dodge_time > 0 and self.dodge_origin
                                  and hypot(self.dodge_origin[0] - foe.x, self.dodge_origin[2] - foe.z) < 1.65
                                  and abs(self.dodge_origin[1] - foe.y) < 1.3)
                    if (close and self._clear_strike(foe) or dodged_out and self._clear_strike(foe, self.dodge_origin)):
                        attacks.append(foe)
                continue
            if foe.aggro:
                if close and not foe.cooldown and self._clear_strike(foe):
                    if foe.creature == BELLKEEPER:
                        foe.windup = .39 if foe.hp * 2 < foe.creature.health else .66
                    else:
                        foe.windup = .50 if foe.creature == WARDEN else .42
                    foe.yaw = atan2(dx, -dz)
                elif not close:
                    self._foe_move(foe, dx, dz, dt)
            else:
                offset_x = foe.home[0] + sin(foe.age * .32) * 1.7
                offset_z = foe.home[1] + cos(foe.age * .27) * 2.0
                self._foe_move(foe, offset_x - foe.x, offset_z - foe.z, dt * .32)
        self.enemies = {key: foe for key, foe in self.enemies.items() if foe.hp > 0 or foe.flash > 0}
        discovery = next(
            ((tag, name) for tag, name, x, z in LANDMARKS
             if "site:" + tag not in self.ledger and hypot(x + .5 - self.x, z + .5 - self.z) < 4),
            None,
        )
        self.evading = self.dodge_time > 0
        self.dodge_time = max(0, self.dodge_time - dt)
        self.update_aim()
        return attacks, discovery

    @property
    def zone(self):
        village = in_settlement(self.x, self.z)
        if village:
            return village.name
        outpost = next((name for _, name, x, z in OUTPOSTS if hypot(x + .5 - self.x, z + .5 - self.z) < 3.8), None)
        if outpost:
            return outpost
        return "Ember Camp" if self.protected((floor(self.x), 4, floor(self.z))) else biome(floor(self.x), floor(self.z))
