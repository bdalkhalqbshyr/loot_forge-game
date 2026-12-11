"""Coordinate SQL repositories at one transaction boundary per load and save."""

from contextlib import closing

from data_access import (character_repository, equipment_repository, inventory_repository, item_repository,
                         market_repository, quest_repository, recipe_repository, shop_repository, village_repository, world_repository)
from data_access.connection import get_connection, upgrade


class SaveRepository:
    def __init__(self, path):
        self.path = path
        with closing(get_connection(path)) as connection:
            upgrade(connection)

    def load(self, character_id):
        with closing(get_connection(self.path)) as connection, connection:
            connection.execute("BEGIN")
            character, character_revision = character_repository.load(connection, character_id)
            world_revision = connection.execute("SELECT Revision FROM WorldRevision WHERE Singleton = 1").fetchone()[0]
            revision = character_revision, world_revision
            items = item_repository.load(connection)
            by_id = {item.item_id: item for item in items}
            return {
                "character": character,
                "revision": revision,
                "items": items,
                "inventory": inventory_repository.load(connection, character_id, character.inventory_capacity,
                                                       by_id.__getitem__),
                "slots": equipment_repository.slots(connection),
                "equipment": equipment_repository.load(connection, character_id, by_id.__getitem__),
                "recipes": recipe_repository.load(connection, by_id.__getitem__),
                "quests": quest_repository.definitions(connection, by_id.__getitem__),
                "journal": quest_repository.load(connection, character_id),
                "shop": shop_repository.load(connection, character_id, by_id.__getitem__),
                "market": market_repository.load(connection, by_id.__getitem__),
                "world": world_repository.load(connection, character_id),
                "village": village_repository.load(connection, character_id, by_id.__getitem__),
                "credits": tuple(tuple(row) for row in connection.execute(
                    "SELECT CharacterID, Gold FROM Character WHERE CharacterID <> ? ORDER BY CharacterID",
                    (character_id,),
                )),
            }

    def save(self, character, stats, state, revision, position, tracked_quest):
        character_id = character.character_id
        capacity = len(state.inventory[1])
        with closing(get_connection(self.path)) as connection, connection:
            connection.execute("BEGIN IMMEDIATE")
            character_revision, world_revision = revision
            changed = connection.execute("""
                UPDATE WorldRevision SET Revision = Revision + 1 WHERE Singleton = 1 AND Revision = ?
            """, (world_revision,))
            if changed.rowcount != 1:
                raise character_repository.SaveConflict("A newer save exists. Reload before saving again.")
            character_repository.save(connection, character, capacity, stats, character_revision)
            equipment_repository.clear(connection, character_id)
            inventory_repository.save(connection, character_id, state.inventory)
            equipment_repository.save(connection, character_id, capacity, state.equipment)
            shop_repository.save(connection, character_id, state.shop)
            market_repository.save(connection, state.market)
            quest_repository.save(connection, character_id, state.journal)
            world_repository.save(connection, character_id, position, state.world, tracked_quest)
            village_repository.save(connection, character_id, state.village)
            connection.executemany("UPDATE Character SET Gold = ? WHERE CharacterID = ?",
                                   ((gold, identity) for identity, gold in state.credits))
        return character_revision + 1, world_revision + 1
