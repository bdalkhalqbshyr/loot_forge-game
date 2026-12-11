from contextlib import closing
import sqlite3

import pytest

from data_access.connection import SCHEMA_VERSION, get_connection, upgrade
from data_access.seed import seed
from systems.errors import GameError
from systems.game_manager import GameManager


def test_repeatable_seed_and_schema(tmp_path):
    path = seed(tmp_path / "first.db")
    other = seed(tmp_path / "second.db")
    with closing(get_connection(path)) as left, closing(get_connection(other)) as right:
        assert list(left.iterdump()) == list(right.iterdump())
        assert left.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
        assert left.execute("PRAGMA foreign_key_check").fetchall() == []
        upgrade(left)
        assert left.execute("PRAGMA user_version").fetchone()[0] == SCHEMA_VERSION
        assert left.execute("SELECT count(*) = count(DISTINCT Name COLLATE NOCASE) FROM Item").fetchone()[0]
        assert left.execute("SELECT count(*) FROM Item WHERE ImagePath = '' OR Description = ''").fetchone()[0] == 0
    with pytest.raises(FileExistsError):
        seed(path)
    assert seed(path, replace=True) == path


def test_exact_slot_rules_guard_insert_and_update(tmp_path):
    path = seed(tmp_path / "slots.db")
    with closing(get_connection(path)) as db, db:
        shield = db.execute("SELECT InventoryItemID FROM InventoryItem WHERE ItemID = 1020").fetchone()[0]
        with pytest.raises(sqlite3.IntegrityError, match="does not fit"):
            db.execute("INSERT INTO CharacterEquipment (CharacterID, InventoryItemID, SlotID) VALUES (1, ?, 1)", (shield,))
        db.execute("INSERT INTO CharacterEquipment (CharacterID, InventoryItemID, SlotID) VALUES (1, ?, 5)", (shield,))
        with pytest.raises(sqlite3.IntegrityError, match="does not fit"):
            db.execute("UPDATE CharacterEquipment SET SlotID = 1 WHERE InventoryItemID = ?", (shield,))
        with pytest.raises(sqlite3.IntegrityError, match="invalidate"):
            db.execute("UPDATE InventoryItem SET ItemID = 102 WHERE InventoryItemID = ?", (shield,))


def test_quest_dependencies_and_atomic_item_rewards(tmp_path):
    game = GameManager(seed(tmp_path / "quests.db"))
    game.character.level = 6
    with pytest.raises(GameError, match="Complete First Hunt"):
        game.accept_quest(2)
    game.accept_quest(1)
    game.inventory.clear()
    game.add(1001, 3)
    game.add(101, game.inventory.capacity - 1)
    before = game.snapshot()
    with pytest.raises(GameError, match="no room"):
        game.complete_quest(1)
    assert game.snapshot() == before
    game.remove(1)
    game.complete_quest(1)
    assert game.inventory.get_item_quantity(1001) == 1
    assert game.inventory.get_item_quantity(1002) == 3
    game.accept_quest(2)
    assert game.quests.graph.bfs(1) == [1, 2, 3, 4, 5, 6]


def test_accessory_stats_persist_and_multiple_fills_share_offer(tmp_path):
    path = seed(tmp_path / "market.db")
    game = GameManager(path)
    game.market_buy_offer(1031)
    game.market_buy_offer(1031)
    slot = game.inventory.search_by_id(1031)[0].slot_index
    before = game.stats
    game.equip(slot, "Accessory")
    assert game.stats.speed == before.speed + 0.8
    assert game.stats.critical_chance == before.critical_chance + 6
    game.save()
    loaded = GameManager(path)
    assert loaded.equipment.get("Accessory").item_id == 1031
    assert loaded.stats == game.stats
    assert len(loaded.market.transactions) == 2
    assert len({fill.listing_id for fill in loaded.market.transactions}) == 1
