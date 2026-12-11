"""Coordinate SQL repositories at one transaction boundary per load and save."""

from contextlib import closing

from data_access import (character_repository, equipment_repository, inventory_repository, item_repository,
                         market_repository, quest_repository, recipe_repository, shop_repository)
from data_access.connection import get_connection, upgrade


class SaveRepository:
    def __init__(self, path):
        self.path = path
        with closing(get_connection(path)) as connection:
            upgrade(connection)

    def load(self, character_id):
        with closing(get_connection(self.path)) as connection, connection:
            connection.execute("BEGIN")
            character, revision = character_repository.load(connection, character_id)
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
                "credits": tuple(tuple(row) for row in connection.execute(
                    "SELECT CharacterID, Gold FROM Character WHERE CharacterID <> ? ORDER BY CharacterID",
                    (character_id,),
                )),
            }

    def save(self, character, stats, state, revision):
        character_id = character.character_id
        capacity = len(state.inventory[1])
        with closing(get_connection(self.path)) as connection, connection:
            connection.execute("BEGIN IMMEDIATE")
            character_repository.save(connection, character, capacity, stats, revision)
            equipment_repository.clear(connection, character_id)
            inventory_repository.save(connection, character_id, state.inventory)
            equipment_repository.save(connection, character_id, capacity, state.equipment)
            shop_repository.save(connection, character_id, state.shop)
            market_repository.save(connection, state.market)
            quest_repository.save(connection, character_id, state.journal)
            connection.executemany("UPDATE Character SET Gold = ? WHERE CharacterID = ?",
                                   ((gold, identity) for identity, gold in state.credits))
        return revision + 1
