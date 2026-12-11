import sqlite3

import pytest

from algorithms.knapsack import Candidate, EXAMPLE, optimize
from algorithms.search_sort import binary_search, merge_sort, selection_sort
from data_access.character_repository import SaveConflict
from data_access.connection import get_connection
from systems.errors import GameError
from systems.game_manager import GameManager


@pytest.fixture
def game(tmp_path):
    return GameManager(tmp_path / "game.db")


def test_search_and_sorts():
    values = [("a", 2), ("b", 1), ("c", 2)]
    key = lambda entry: entry[1]
    assert merge_sort(values, key) == [("b", 1), ("a", 2), ("c", 2)]
    assert merge_sort(values, key, reverse=True) == [("a", 2), ("c", 2), ("b", 1)]
    assert selection_sort([8, 5, 4]) == [4, 5, 8]
    assert selection_sort([8, 5, 4], reverse=True) == [8, 5, 4]
    assert binary_search([2, 4, 4, 5], 4) == 1
    assert binary_search([2, 4, 4, 5], 3) == -1
    assert binary_search([], 3) == -1


def test_zero_one_knapsack_example_and_zero_weight():
    packing = optimize(EXAMPLE, 20)
    assert packing.value == 260 and packing.weight == 20
    token = Candidate("Token", 0, 18)
    assert optimize([token], 0).selected == (token,)
    assert optimize([Candidate("Ore", 3, 5)], 12).value == 5


def test_buy_equip_save_reload(game):
    path = game._store.path
    with get_connection(path) as connection:
        connection.execute("""
            INSERT INTO GameShop (ItemID, Quantity, TotalPrice) VALUES (101, 2, 200)
            ON CONFLICT(ItemID) DO NOTHING
        """)
    game.reload()
    gold = game.character.gold
    game.buy_shop(101)
    slot = game.inventory.search_by_id(101)[0].slot_index
    game.equip(slot, "Weapon")
    game.save()
    loaded = GameManager(path)
    assert loaded.character.gold == gold - 100
    assert loaded.equipment.get("Weapon").item_id == 101
    assert loaded.inventory.get_item_quantity(101) == 0
    assert loaded.shop.stock.search(101).quantity == 1
    assert not loaded.dirty


def test_all_requested_actions_undo_and_redo(game):
    def replay(operation):
        before = game.snapshot()
        operation()
        after = game.snapshot()
        assert before != after
        assert game.undo() and game.snapshot() == before
        assert game.redo() and game.snapshot() == after

    replay(lambda: game.add(101))
    sword_slot = game.inventory.search_by_id(101)[0].slot_index
    replay(lambda: game.move(sword_slot, 19))
    replay(lambda: game.equip(19))
    replay(lambda: game.unequip("Weapon"))
    replay(lambda: game.remove(game.inventory.search_by_id(101)[0].slot_index))
    replay(lambda: game.buy_shop(103, 2))
    replay(lambda: game.sell_shop(103, 1))
    replay(lambda: game.market_sell(103, 1))
    replay(lambda: game.market_buy_offer(103, 1))
    game.undo()
    game.add(101)
    assert not game.can_redo


def test_wrong_slot_fails_and_replacement_updates_comparison(game):
    shields = game.inventory.get_item_quantity(1020)
    game.add(1020)
    slot = game.inventory.search_by_id(1020)[0].slot_index
    before = game.snapshot()
    with pytest.raises(GameError, match="cannot be equipped"):
        game.equip(slot, "Head")
    assert game.snapshot() == before
    _, stats, delta = game.compare(game.item(1020))
    assert stats.total_defense == game.stats.total_defense + 5
    assert delta.total_defense == 5
    game.equip(slot, "Shield")
    game.add(1021)
    game.equip(game.inventory.search_by_id(1021)[0].slot_index)
    assert game.inventory.get_item_quantity(1020) == shields + 1
    assert game.equipment.get("Shield").item_id == 1021


def test_quest_level_and_rewards(game):
    priorities = [quest.difficulty_priority for quest in game.quests.ranked()]
    assert priorities == sorted(priorities, reverse=True)
    assert [quest.difficulty_priority for quest in game.quests.ranked() if quest.quest_id <= 6] == [15, 15, 10, 10, 5, 5]
    with pytest.raises(GameError, match="level"):
        game.accept_quest(2)
    first = game.quests.ranked()[0]
    gold = game.character.gold
    for item, quantity in first.requirements:
        game.add(item.item_id, quantity)
    game.accept_quest(first.quest_id)
    game.complete_quest(first.quest_id)
    assert game.quests.status(first.quest_id) == "Completed"
    assert game.character.level == 2 and game.character.experience == 0
    assert game.character.gold == gold + first.reward_gold
    for reward in first.rewards:
        assert game.inventory.get_item_quantity(reward.item.item_id) >= reward.quantity
    with pytest.raises(GameError):
        game.complete_quest(first.quest_id)


def test_failed_save_rolls_back_and_stale_save_is_rejected(game):
    path = game._store.path
    rival = GameManager(path)
    before = game.character.gold
    game.buy_shop(103)
    with get_connection(path) as connection:
        connection.execute("""
            CREATE TRIGGER abort_pack BEFORE INSERT ON InventoryItem
            BEGIN SELECT RAISE(ABORT, 'forced failure'); END
        """)
    with pytest.raises(sqlite3.IntegrityError, match="forced failure"):
        game.save()
    assert GameManager(path).character.gold == before
    assert game.dirty
    with get_connection(path) as connection:
        connection.execute("DROP TRIGGER abort_pack")
    game.save()
    rival.add(101)
    with pytest.raises(SaveConflict, match="newer save"):
        rival.save()


def test_undo_saved_market_listing_then_save(game):
    game.add(101)
    listing = game.market_list(101, 1, 120)
    game.save()
    assert GameManager(game._store.path).market.listings.search(listing.listing_id) is not None
    assert game.undo() == "List offer"
    game.save()
    assert GameManager(game._store.path).market.listings.search(listing.listing_id) is None
