"""Field objectives, combat timing, and journal persistence."""

from math import atan2, hypot

import pytest

from systems.errors import GameError
from systems.game_manager import GameManager
from systems.wildlands_system import BELLKEEPER, CINDER, MOSS, WARDEN, Enemy, Input
from systems.world_terrain import BEACONS, Block, chunk_at


@pytest.fixture
def game(tmp_path):
    return GameManager(tmp_path / "expedition.db")


def practice_arena(game, profile=MOSS):
    """Stage one opponent on a clear floor so each input has a repeatable result."""
    world = game._world
    world.x, world.y, world.z = 25.5, 18., 22.5
    world.yaw, world.pitch = 0, -.38
    world.vy, world.grounded = 0., True
    world.active_region = chunk_at(world.x, world.z)
    for xx in range(22, 29):
        for zz in range(18, 25):
            world.terrain.set_block((xx, 17, zz), Block.STONE)
    foe = Enemy("sparring", profile, (25.5, 21.), 25.5, 18., 21., hp=profile.health)
    world.enemies = {foe.key: foe}
    world.update_aim()
    return world, foe


def test_field_quests_block_claims_track_lifetime_progress_and_persist(game):
    game.accept_quest(7)
    assert game.quest_pin(7)
    assert game.world_view().quest.objective == "Discover Cinderwatch Ruin"
    with pytest.raises(GameError, match="Discover Cinderwatch"):
        game.complete_quest(7)
    # Enter the discovery radius through the world and let the usual tick award credit.
    world = game._world
    world.x, world.y, world.z = 1.5, 5., -19.5
    game.world_tick(.04, Input())
    assert game.world_view().quest.objective == "Defeat a Mossling"
    _, foe = practice_arena(game)
    for _ in range(2):
        game.world_strike()
        for _ in range(10):
            game.world_tick(.05, Input())
    assert foe.hp == 0 and game.world_view().quest.ready
    game.save()
    game.reload()
    assert game.quest_pinned(7) and game.world_view().quest.ready
    game.complete_quest(7)
    assert game.character.level >= 2
    assert game.quests.status(7) == "Completed"
    with pytest.raises(GameError, match="Accept this quest"):
        game.complete_quest(7)


def test_guard_timing_parries_instead_of_taking_damage(game):
    _, foe = practice_arena(game)
    foe.windup = .03
    before = game.character.current_health
    game.world_tick(.05, Input(guard=True))
    assert game.character.current_health == before
    assert foe.stunned > .8
    assert game._world.objective_count("parry", "*") == 1
    game.accept_quest(10)
    assert game.quest_objectives(game.quests.get(10))[0].complete
    game.complete_quest(10)
    assert game.quests.status(10) == "Completed"


def test_dodge_protects_and_counts_once_when_two_swings_land(game):
    world, foe = practice_arena(game)
    foe.windup = .03
    other = Enemy("other", MOSS, (25.34, 21.05), 25.34, 18., 21.05, hp=21, windup=.03)
    world.enemies[other.key] = other
    before = game.character.current_health
    game.world_dodge(0, 1)
    game.world_tick(.05, Input())
    assert game.character.current_health == before
    assert world.x > 26 and world.evading
    assert world.objective_count("evade", "*") == 1
    with pytest.raises(GameError, match="moment"):
        game.world_dodge(0, 1)
    for _ in range(16):
        game.world_tick(.05, Input())
    assert not world.evading


def test_finisher_staggers_an_enemy(game):
    world, foe = practice_arena(game, BELLKEEPER)
    damage = []
    for attack in range(3):
        world.yaw = atan2(foe.x - world.x, world.z - foe.z)
        world.pitch = atan2(foe.y + 1.15 - world.y - 1.57, hypot(foe.x - world.x, foe.z - world.z))
        world.update_aim()
        before = foe.hp
        game.world_strike()
        damage.append(before - foe.hp)
        if attack < 2:
            for _ in range(9):
                game.world_tick(.05, Input(guard=True))
    assert world.combo == 3 and foe.stunned > 0
    assert damage[-1] > damage[0]
    assert "Finisher" in world.message


def test_crafting_credits_undo_and_redo_and_still_requires_delivery(game):
    game.accept_quest(14)
    game.add(1009, 2)
    game.add(1006, 1)
    bread = game.craft(1025)
    assert bread == 2
    assert game.quest_objectives(game.quests.get(14))[0].complete
    game.undo()
    assert not game.quest_objectives(game.quests.get(14))[0].complete
    game.redo()
    assert all(progress.complete for progress in game.quest_objectives(game.quests.get(14)))
    game.complete_quest(14)
    assert game.inventory.get_item_quantity(1025) == 0


def test_lighting_beacons_persists_and_checks_proximity(game):
    with pytest.raises(GameError, match="Move beside"):
        game.world_light()
    for key, (_, x, y, z) in BEACONS.items():
        world = game._world
        world.x, world.y, world.z = x + 1., y, z + .1
        game.world_light()
        assert world.objective_count("light", key) == 1
        with pytest.raises(GameError, match="already burning"):
            game.world_light()
    game.save()
    game.reload()
    assert all(entry[-1] for entry in game.world_view().beacons)


def test_new_quest_lines_retain_old_quests_and_gate_finale(game):
    quests = game.quest_journal()
    assert len(quests) == 24
    assert len([quest for quest in quests if quest.objectives and not quest.giver]) == 10
    with pytest.raises(GameError, match="A Voice in the Gate"):
        game.accept_quest(15)
    assert game.quests.graph.ancestors(15) == [13, 12, 11, 7]


def test_mining_and_building_track_actual_actions_and_distinct_locations(game):
    world, _ = practice_arena(game)
    world.enemies.clear()
    world.pitch = 0
    for z in (18, 19):
        world.terrain.set_block((25, 19, z), Block.IRON)
    world.update_aim()
    game.accept_quest(8)
    game.accept_quest(9)
    assert game.quest_objectives(game.quests.get(8))[0].count == 0
    game.world_mine()
    game.world_mine()
    game.craft(1012)
    assert all(goal.complete for goal in game.quest_objectives(game.quests.get(8)))
    world.terrain.set_block((25, 19, 18), Block.STONE)
    world.update_aim()
    game.world_place()
    game.world_mine()
    game.world_place()
    assert world.objective_count("build", "*") == 1
    game.undo()
    assert world.objective_count("build", "*") == 1


def test_main_expedition_unlocks_bellkeeper_without_manually_granting_levels(game):
    chapters = (
        (7, "watchtower", "meadow-moss", MOSS),
        (11, "watchtower", "ruin-warden", WARDEN),
        (12, "grove", "glassroot-imp", CINDER),
        (13, "arch", "broken-gate-warden", WARDEN),
        (15, "foundry", "bellkeeper", BELLKEEPER),
    )
    for quest, site, key, profile in chapters:
        game.accept_quest(quest)
        game.world_recall()
        world = game._world
        _, x, y, z = BEACONS[site]
        world.x, world.y, world.z = x + .75, float(y), z + .6
        game.world_tick(.04, Input())
        if quest != 7:
            game.world_light()

        world, foe = practice_arena(game, profile)
        foe.key = key
        world.enemies = {key: foe}
        for _ in range(12):
            if foe.hp == 0:
                break
            game.world_strike()
            for _ in range(9):
                game.world_tick(.05, Input(guard=0 < foe.windup <= .18))
        assert not foe.hp
        game.complete_quest(quest)
    assert game.inventory.get_item_quantity(1038) == 1
    assert all(game.quests.status(quest) == "Completed" for quest, *_ in chapters)
