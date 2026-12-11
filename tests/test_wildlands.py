"""Terrain, open-world actions, combat, and SQLite round trips."""

from math import floor, pi

import pytest

from systems.errors import GameError
from systems.game_manager import GameManager
from systems.wildlands_system import Enemy, Input, MOSS, Wildlands
from systems.world_terrain import SPAWN, Block, chunk_at, ground


@pytest.fixture
def game(tmp_path):
    return GameManager(tmp_path / "ashwild.db")


def elevated_site(game):
    """Give action tests a deterministic, unoccluded building face above the hills."""
    world = game._world
    world.x, world.y, world.z = 25.5, 18, 22.5
    world.yaw = world.pitch = 0
    world.terrain.set_block((25, 17, 22), Block.STONE)
    world.active_region = chunk_at(world.x, world.z)
    world.enemies.clear()
    return world


def test_world_seed_continuous_borders_and_negative_coordinates():
    first, second = Wildlands(), Wildlands()
    cells = ((-120, 16), (-12, 7), (-1, -1), (0, 0), (12, 0), (163, -457))
    for x, z in cells:
        for y in (1, ground(x, z), ground(x, z) + 1):
            assert first.terrain.at(x, y, z) == second.terrain.at(x, y, z)
    assert chunk_at(-.001, -12.1) == (-1, -2)
    first.terrain.set_block((12, 16, 11), Block.WOOD)
    assert {(0, 0), (1, 0), (1, 1)} <= first.terrain.changed
    assert second.terrain.at(12, 16, 11) != Block.WOOD


def test_walk_jump_and_stream_past_starting_chunks():
    world = Wildlands()
    start = world.checkpoint()
    for _ in range(16):
        world.tick(.05, Input(forward=1), 10)
    assert world.z < start[2] - 3
    height = world.y
    world.tick(.05, Input(jump=True), 10)
    assert world.y > height + .1
    world.recall()
    world.z = 4.5
    world.yaw = pi / 2
    for _ in range(140):
        world.tick(.05, Input(forward=1, sprint=True), 10)
    assert world.active_region[0] >= 2
    assert world.y >= 1


def test_mine_build_undo_and_save_reload(game):
    world = elevated_site(game)
    target = (25, 19, 19)
    world.terrain.set_block(target, Block.IRON)
    world.update_aim()
    wood = game.inventory.get_item_quantity(1003)
    ore = game.inventory.get_item_quantity(1001)
    assert world.aim.block.block == target
    assert world.aim.block.previous == (25, 19, 20)
    game.world_place()
    assert world.terrain.at(25, 19, 20) == Block.WOOD
    assert game.inventory.get_item_quantity(1003) == wood - 1
    assert game.undo() == "Place Wood"
    assert world.terrain.at(25, 19, 20) == Block.AIR
    assert game.redo() == "Place Wood"
    game.world_mine()
    assert game.inventory.get_item_quantity(1003) == wood
    game.world_mine()
    assert game.inventory.get_item_quantity(1001) == ore + 1
    assert world.terrain.at(*target) == Block.AIR
    game.save()
    reloaded = GameManager(game._store.path)
    assert reloaded.world_view().pose == game.world_view().pose
    assert reloaded.inventory.get_item_quantity(1001) == ore + 1
    assert reloaded._world.terrain.at(*target) == Block.AIR
    assert not reloaded.dirty


def test_full_pack_does_not_destroy_mined_block(game):
    world = elevated_site(game)
    target = (25, 19, 19)
    world.terrain.set_block(target, Block.IRON)
    world.update_aim()
    game.inventory.clear()
    game.add(101, game.inventory.capacity)
    snapshot = game.snapshot()
    with pytest.raises(GameError, match="full"):
        game.world_mine()
    assert game.snapshot() == snapshot
    assert world.terrain.at(*target) == Block.IRON


def test_combat_respects_cover_and_awards_gold_and_xp_once(game):
    world = elevated_site(game)
    foe = Enemy("test-foe", MOSS, (25.5, 20.3), 25.5, 18, 20.3, hp=MOSS.health)
    world.pitch = -.26
    world.enemies[foe.key] = foe
    blocker = (25, 19, 21)
    world.terrain.set_block(blocker, Block.STONE)
    world.update_aim()
    assert world.aim.enemy is None
    assert not world._clear_strike(foe)
    world.terrain.set_block(blocker, Block.AIR)
    world.update_aim()
    assert world.aim.enemy is foe
    before = game.character.gold
    game.world_strike()
    assert 0 < foe.hp < MOSS.health
    with pytest.raises(GameError, match="recover"):
        game.world_strike()
    world.attack_delay = 0
    game.world_strike()
    assert foe.hp == 0
    assert game.character.gold == before + MOSS.gold
    assert game.character.experience == MOSS.xp
    game.save()
    restored = GameManager(game._store.path)
    assert "foe:test-foe" in restored._world.ledger
    restored._world._spawn("test-foe", MOSS, 25.5, 20.3)
    assert "test-foe" not in restored._world.enemies


def test_defending_potions_and_respawn(game):
    world = elevated_site(game)
    foe = Enemy("sparring", MOSS, (25.5, 21.2), 25.5, 18, 21.2, hp=23, windup=.01)
    world.enemies[foe.key] = foe
    hp = game.character.current_health
    world.guard = True  # The guard is already held, beyond the parry window.
    game.world_tick(.04, Input(guard=True))
    assert game.character.current_health == hp - 3
    game.world_drink()
    assert game.character.current_health == hp

    gold = game.character.gold
    game.character.current_health = 1
    foe.windup = .01
    game.world_tick(.04, Input())
    assert game.world_view().pose[:3] == SPAWN
    assert game.character.current_health == game.stats.total_health
    assert game.character.gold == gold - 20


def test_discovery_is_saved_and_does_not_repeat(game):
    world = game._world
    world.x, world.z = 1.5, -19.5
    world.y = float(world.terrain.surface(floor(world.x), floor(world.z)))
    gold = game.character.gold
    game.world_tick(.04, Input())
    assert game.world_view().explored == 1
    assert game.character.gold == gold + 15
    game.save()
    game.reload()
    game.world_tick(.04, Input())
    assert game.character.gold == gold + 15
