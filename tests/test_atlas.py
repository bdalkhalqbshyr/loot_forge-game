from pathlib import Path

import pytest

from systems.errors import GameError
from systems.game_manager import GameManager
from systems.wildlands_system import Enemy, Input, MOSS


@pytest.fixture
def game(tmp_path):
    return GameManager(tmp_path / "atlas.db")


def markers(game):
    return {marker.key: marker for marker in game.world_atlas().markers}


def test_map_lists_distant_residents_and_all_current_quests(game):
    game.accept_quest(7)
    game.accept_quest(8)
    game.quest_pin(17)
    world = game._world
    atlas = markers(game)
    assert atlas["npc:sable"].position == world.villagers.map_positions(world.time)["sable"][::2]
    assert all(person.key != "sable" for person in game.world_view().residents)
    assert atlas["quest:7"].position == (1.5, -18.5)
    assert atlas["quest:8"].position is None
    assert "No fixed location" in atlas["quest:8"].detail
    assert atlas["quest:17"].position == atlas["npc:mara"].position
    world.x, world.y, world.z = -15.9, 5., 5.5
    game.accept_quest(17, "mara")
    assert markers(game)["quest:17"].position == (-19.5, 22.5)
    world.remember("site:moonwater")
    atlas = markers(game)
    assert atlas["quest:17"].position == atlas["npc:fen"].position
    assert "Speak to Fen Quill" in atlas["quest:17"].detail
    world.remember("talk:fen")
    assert markers(game)["quest:17"].position == markers(game)["npc:mara"].position
    assert "Return to" in markers(game)["quest:17"].detail


def test_fast_travel_is_unlocked_by_discovery_and_restores_after_reload(game):
    with pytest.raises(GameError, match="Discover Willowcross"):
        game.world_fast_travel("willowcross")
    with pytest.raises(GameError, match="Choose a village"):
        game.world_fast_travel("moonwater")
    world = game._world
    for x, z in ((-15, 5), (21, 8)):
        world.x, world.y, world.z = x + .5, 5., z + .5
        game.world_tick(.04, Input())
    game.save()
    assert not game.dirty
    before = game.snapshot()
    assert game.world_fast_travel("willowcross") == "Willowcross"
    assert game.world_atlas().current_village == "willowcross"
    assert game.snapshot() == before
    assert game.dirty
    with pytest.raises(GameError, match="already in Willowcross"):
        game.world_fast_travel("willowcross")
    game.save()
    loaded = GameManager(Path(game._store.path))
    assert loaded.world_atlas().current_village == "willowcross"
    assert loaded.world_fast_travel("copperwick") == "Copperwick"


def test_fast_travel_does_not_escape_nearby_aggro(game):
    world = game._world
    world.remember("site:willowcross")
    world.x, world.y, world.z = .5, 5., -10.5
    enemy = Enemy("guard", MOSS, (0.5, -13.5), 0.5, 5., -13.5, hp=MOSS.health, aggro=True)
    world.enemies = {enemy.key: enemy}
    before = world.checkpoint()
    assert game.world_atlas().threatened
    with pytest.raises(GameError, match="nearby enemies"):
        game.world_fast_travel("willowcross")
    assert world.checkpoint() == before
    enemy.aggro = False
    assert game.world_fast_travel("willowcross") == "Willowcross"
