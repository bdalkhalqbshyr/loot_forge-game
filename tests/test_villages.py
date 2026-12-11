"""Village geography, real contact checks, and the commissions and trade loop."""

from math import atan2, hypot, pi

import pytest

from systems.errors import GameError
from systems.game_manager import GameManager
from systems.settlement_catalog import BY_SITE, PEOPLE, VILLAGES
from systems.wildlands_system import Input, Wildlands
from systems.world_terrain import Block, chunk_at


@pytest.fixture
def game(tmp_path):
    return GameManager(tmp_path / "villages.db")


def stand_beside(game, key):
    """Move the test character to a resident's post and keep the same live sight check."""
    world = game._world
    world.time = 0
    person = next(person for person in PEOPLE.values() if person.key == key)
    x, z = person.routes[0]
    # Stand just alongside the villager, away from narrow wall cells.
    world.x, world.z = x + .62, z
    world.y = world.terrain.surface(int(x // 1), int(z // 1), 5)
    world.vy = 0
    world.active_region = None
    world.stream_creatures()
    assert world.villagers.contact(world.x, world.y, world.z, world.time, key) is not None
    return world


def test_walk_to_a_village_and_find_patrolling_residents():
    world = Wildlands()
    world.yaw = -pi / 2
    for _ in range(115):
        world.tick(.05, Input(forward=1), 10)
        if world.villagers.contact(world.x, world.y, world.z, world.time, "mara"):
            break
    assert world.zone == "Willowcross"
    assert world.x < -13
    assert world.villagers.contact(world.x, world.y, world.z, world.time, "mara")
    earlier = world.villagers.visible(-15, 5, 0)
    working = world.villagers.visible(-15, 5, 14)
    assert earlier[0].pose != working[0].pose and working[0].stride > 0
    for village in VILLAGES:
        assert world.protected((village.x, 4, village.z))
        assert world.terrain.top_visible(village.x - 5, village.z - 2)[1] is not Block.AIR


def test_vendor_prices_stock_and_receipts_survive_undo_and_reload(game):
    with pytest.raises(GameError, match="Move closer"):
        game.resident_trade("mara", 103, 1, True)
    stand_beside(game, "mara")
    stock = next(quantity for item, quantity, _ in game.resident_offers("mara") if item.item_id == 103)
    before = game.inventory.get_item_quantity(103)
    gold = game.character.gold
    assert game.resident_trade("mara", 103, 1, True) == 23
    assert game.character.gold == gold - 23 and game.inventory.get_item_quantity(103) == before + 1
    assert game.undo() == "Buy from Mara Reed"
    assert game.character.gold == gold
    assert game.redo() == "Buy from Mara Reed"
    game.save()
    game.reload()
    assert game.trade_totals() == (23, 0)
    assert game.inventory.get_item_quantity(103) == before + 1
    assert next(quantity for item, quantity, _ in game.resident_offers("mara") if item.item_id == 103) == stock - 1
    assert game.resident_trade("mara", 103, 1, False) == 12
    assert game.trade_totals() == (23, 12)
    assert game.character.gold == gold - 11


def test_resident_gives_quest_target_and_claims_after_talking_at_ford(game):
    with pytest.raises(GameError, match="Mara Reed"):
        game.accept_quest(17)
    game.quest_pin(17)
    assert game.world_view().quest.objective == "Talk to Mara Reed · T"
    stand_beside(game, "mara")
    assert game.world_talk().key == "mara"
    game.accept_quest(17, "mara")
    with pytest.raises(GameError, match="Moonwater Ford"):
        game.complete_quest(17, "mara")
    stand_beside(game, "fen")
    game.world_tick(.04, Input())
    assert game.world_talk().key == "fen"
    assert game.world_view().quest.objective == "Return to Mara Reed · T"
    with pytest.raises(GameError, match="Move closer to Mara"):
        game.complete_quest(17, "mara")
    stand_beside(game, "mara")
    supply = game.inventory.get_item_quantity(1025)
    game.complete_quest(17, "mara")
    assert game.inventory.get_item_quantity(1025) == supply + 2
    assert game.quests.status(17) == "Completed"
    game.save()
    game.reload()
    assert game._world.objective_count("talk", "fen") == 1
    assert game.quests.status(17) == "Completed"


def test_return_routes_point_to_residents_and_new_landmarks(game):
    for key in ("willowcross", "copperwick", "lanternrest", "quarry", "windcall", "orchard", "skyglass", "galespan"):
        _, x, z = BY_SITE[key]
        world = game._world
        world.x, world.z = (x + .5, z + .5)
        world.y = world.terrain.surface(x, z)
        world.active_region = chunk_at(x, z)
        game.world_tick(.01, Input())
        assert game._world.objective_count("discover", key) == 1
    assert len(game.quest_journal()) == 24
    assert game.quests.graph.ancestors(23) == [22, 21, 20, 19, 17]


def test_commissions_lead_from_willowcross_to_the_observatory(game):
    def discover(site):
        _, x, z = BY_SITE[site]
        world = game._world
        world.x, world.z = x + .5, z + .5
        world.y = world.terrain.surface(x, z)
        game.world_tick(.04, Input())

    def speak(key):
        stand_beside(game, key)
        assert game.world_talk().key == key

    def commission(key, quest, destination, contact):
        speak(key)
        game.accept_quest(quest, key)
        discover(destination)
        speak(contact)
        speak(key)
        game.complete_quest(quest, key)

    commission("mara", 17, "moonwater", "fen")
    commission("mara", 19, "copperwick", "iona")
    assert game.character.level == 2

    speak("iona")
    game.accept_quest(20, "iona")
    discover("quarry")
    world = game._world
    world.x, world.y, world.z = 35.4, 5., 16.
    world.stream_creatures()
    foe = world.enemies["quarry-scrapper"]
    for _ in range(4):
        if foe.hp == 0:
            break
        dx, dz = foe.x - world.x, foe.z - world.z
        world.look(atan2(dx, -dz) - world.yaw, atan2(foe.y + 1.1 - world.y - 1.57, hypot(dx, dz)) - world.pitch)
        game.world_strike()
        for _ in range(10):
            game.world_tick(.05, Input(guard=0 < foe.windup <= .18))
    speak("iona")
    game.complete_quest(20, "iona")
    assert game.inventory.get_item_quantity(1039) == 1

    commission("bran", 21, "lanternrest", "nera")
    commission("nera", 22, "windcall", "sable")
    speak("sable")
    game.accept_quest(23, "sable")
    discover("galespan")
    speak("sable")
    game.complete_quest(23, "sable")
    assert game.inventory.get_item_quantity(1040) == 1
    assert all(game.quests.status(key) == "Completed" for key in (17, 19, 20, 21, 22, 23))


def test_the_ridge_road_is_walkable_between_copperwick_and_lanternrest():
    world = Wildlands()
    world.x, world.z, world.y = 21.5, 8.5, 5.

    def walk(yaw, reached):
        world.yaw = yaw
        for _ in range(400):
            if reached():
                return
            world.tick(.05, Input(forward=1), 10)
        assert reached(), world.checkpoint()

    walk(pi / 2, lambda: world.x >= 28.4)
    world.x = 28.5
    walk(0, lambda: world.z <= -45.4)
    world.z = -45.5
    walk(-pi / 2, lambda: world.x <= 10.6)
    world.x = 10.5
    walk(0, lambda: world.z <= -51.25)
    assert world.zone == "Lanternrest"
