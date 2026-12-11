"""The interface shared by the desktop GUI and headless integration checks."""

import os
import shutil
from dataclasses import dataclass
from pathlib import Path
from tempfile import NamedTemporaryFile

from algorithms.knapsack import Candidate, EXAMPLE, optimize
from algorithms.performance import benchmark
from algorithms.search_sort import binary_search, merge_sort
from data_access.connection import DATABASE_PATH
from data_access.save_repository import SaveRepository
from data_structures.hash_table import HashTable
from systems.crafting_system import CraftingSystem
from systems.equipment_system import EquipmentSystem
from systems.errors import GameError
from systems.inventory_system import InventorySystem
from systems.item_service import ItemManager
from systems.market_system import MarketSystem
from systems.quest_system import QuestSystem
from systems.shop_system import ShopSystem
from systems.tavern_system import GoblinShift, MimicMatch
from systems.undo_redo import Action, UndoRedoSystem

DEFAULT_SAVE = DATABASE_PATH.parent.parent / "lootforge-save.db"


@dataclass(frozen=True)
class GameState:
    progress: tuple
    inventory: tuple
    equipment: tuple
    shop: tuple
    market: tuple
    journal: tuple
    credits: tuple


class GameManager:
    """Coordinate one adventurer, the guild, and the persistent game state."""

    _PROGRESS = ("level", "experience", "base_health", "base_attack", "base_defense",
                 "base_speed", "base_critical_chance", "gold", "current_health")

    def __init__(self, database=DEFAULT_SAVE, character_id=1):
        path = Path(database)
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            with NamedTemporaryFile(dir=path.parent, suffix=".db", delete=False) as target:
                staged = Path(target.name)
                try:
                    with DATABASE_PATH.open("rb") as source:
                        shutil.copyfileobj(source, target)
                except OSError:
                    target.close()
                    staged.unlink(missing_ok=True)
                    raise
            try:
                os.link(staged, path)
            except FileExistsError:
                pass
            finally:
                staged.unlink(missing_ok=True)
        self._store = SaveRepository(path)
        self._character_id = character_id
        self._match = MimicMatch()
        self._shift = GoblinShift()
        self.reload()

    def reload(self):
        """Build the loaded session completely before replacing live references."""
        data = self._store.load(self._character_id)
        character = data["character"]
        catalog = ItemManager(data["items"])
        inventory = InventorySystem(character.inventory_capacity)
        inventory.restore(data["inventory"])
        equipment = EquipmentSystem(data["slots"], data["equipment"])
        crafting = CraftingSystem(data["recipes"])
        quests = QuestSystem(data["quests"], data["journal"])
        shop = ShopSystem(*data["shop"])
        market = MarketSystem(*data["market"])
        credits = HashTable()
        for identity, gold in data["credits"]:
            credits.insert(identity, gold)
        self.character, self.catalog = character, catalog
        self.inventory, self.equipment = inventory, equipment
        self.crafting, self.quests = crafting, quests
        self.shop, self.market = shop, market
        self._credits, self._revision = credits, data["revision"]
        self.history = UndoRedoSystem()
        self._sync_stats()
        self._saved_state = self.snapshot()

    @property
    def stats(self):
        return self.character.state

    @property
    def dirty(self):
        return self.snapshot() != self._saved_state

    @property
    def can_undo(self):
        return self.history.can_undo()

    @property
    def can_redo(self):
        return self.history.can_redo()

    def _sync_stats(self):
        stats = self.equipment.totals(self.character)
        self.character.state = stats
        self.character.current_health = min(self.character.current_health, stats.total_health)
        self.character.inventory_capacity = self.inventory.capacity

    def snapshot(self):
        return GameState(
            tuple(getattr(self.character, key) for key in self._PROGRESS),
            self.inventory.snapshot(),
            self.equipment.snapshot(),
            self.shop.snapshot(),
            self.market.snapshot(),
            self.quests.snapshot(),
            tuple(sorted((key, self._credits.search(key)) for key in self._credits.keys())),
        )

    def _restore(self, state):
        for key, value in zip(self._PROGRESS, state.progress):
            setattr(self.character, key, value)
        self.inventory.restore(state.inventory)
        self.equipment.restore(state.equipment)
        self.shop.restore(state.shop)
        self.market.restore(state.market)
        self.quests.restore(state.journal)
        self._credits = HashTable()
        for identity, gold in state.credits:
            self._credits.insert(identity, gold)
        self._sync_stats()

    def _change(self, label, operation, *args):
        """Roll back all participating systems and leave history intact on failure."""
        before = self.snapshot()
        try:
            result = operation(*args)
            if result is False:
                raise GameError(f"{label} could not be completed.")
            self._sync_stats()
            after = self.snapshot()
        except Exception:
            self._restore(before)
            raise
        if before != after:
            self.history.record_action(Action(label, before, after))
        return result

    def _credit_seller(self, identity, gold):
        balance = self._credits.search(identity)
        if balance is None:
            raise GameError("This market seller is unavailable.")
        self._credits.insert(identity, balance + gold)

    def save(self):
        state = self.snapshot()
        self._revision = self._store.save(self.character, self.stats, state, self._revision)
        self._saved_state = state

    def undo(self):
        return self.history.undo(self._restore)

    def redo(self):
        return self.history.redo(self._restore)

    def item(self, item_id):
        item = self.catalog.search_by_id(item_id)
        if item is None:
            raise GameError("Unknown item.")
        return item

    def catalog_search(self, item_id):
        """Use binary search on an ID-sorted catalog view."""
        items = merge_sort(self.catalog.filter(), key=lambda item: item.item_id)
        index = binary_search(items, item_id, key=lambda item: item.item_id)
        return items[index] if index >= 0 else None

    def pack(self, query="", category=None, rarity=None):
        return tuple(entry for entry in self.inventory.search_by_name(query)
                     if (category is None or entry.item.item_type == category)
                     and (rarity is None or entry.item.rarity == rarity))

    def add(self, item_id, quantity=1):
        return self._change("Add item", self.inventory.add_item, self.item(item_id), quantity)

    def remove(self, slot, quantity=1):
        return self._change("Discard item", self.inventory.remove_item, slot, quantity)

    def move(self, source, target):
        def place():
            return self.inventory.move_item(source, target) or self.inventory.swap_items(source, target)

        return self._change("Move item", place)

    def sort_pack(self, field, descending=False):
        if field not in ("name", "weight", "price", "rarity"):
            raise GameError("Unknown sort field.")
        return self._change("Sort pack", self.inventory.sort_items, field, descending)

    def stack_pack(self):
        return self._change("Stack pack", self.inventory.stack_all)

    def equip(self, pack_slot, equipment_slot=None):
        return self._change("Equip gear", self.equipment.equip, self.inventory, pack_slot, equipment_slot)

    def unequip(self, equipment_slot):
        return self._change("Unequip gear", self.equipment.unequip, self.inventory, equipment_slot)

    def compare(self, item):
        return self.equipment.preview(self.character, item)

    def buy_shop(self, item_id, quantity=1):
        return self._change("Buy from shop", self.shop.buy, self.character, self.inventory, self.item(item_id), quantity)

    def sell_shop(self, item_id, quantity=1):
        return self._change("Sell to shop", self.shop.sell, self.character, self.inventory, self.item(item_id), quantity)

    def market_buy_offer(self, item_id, quantity=1, max_price=None):
        return self._change("Buy on exchange", self.market.buy, self.character, self.inventory,
                            self.item(item_id), quantity, max_price, self._credit_seller)

    def market_sell(self, item_id, quantity=1):
        return self._change("Sell to guild", self.market.sell, self.character, self.inventory, self.item(item_id), quantity)

    def market_list(self, item_id, quantity, price):
        return self._change("List offer", self.market.list_item, self.character, self.inventory,
                            self.item(item_id), quantity, price)

    def market_cancel(self, listing_id):
        return self._change("Withdraw offer", self.market.cancel_listing, self.character, self.inventory, listing_id)

    def craft(self, item_id, times=1):
        return self._change("Craft item", self.crafting.craft, item_id, self.inventory, times)

    def accept_quest(self, quest_id):
        return self._change("Accept quest", self.quests.accept, quest_id, self.character)

    def complete_quest(self, quest_id):
        def award(amount):
            if self.character.grant_xp(amount):
                self.character.current_health = self.equipment.totals(self.character).total_health

        return self._change("Claim quest reward", self.quests.complete, quest_id, self.character, self.inventory, award)

    def optimize_pack(self, capacity, example=False):
        candidates = EXAMPLE if example else tuple(
            Candidate(f"Slot {entry.slot_index + 1} · {entry.item.name} ×{entry.quantity}",
                      entry.item.weight * entry.quantity, entry.item.price * entry.quantity)
            for entry in self.inventory.items
        )
        return optimize(candidates, capacity)

    def recipe_dependencies(self, item_id, method="bfs"):
        if method not in ("bfs", "dfs"):
            raise GameError("Unknown traversal method.")
        traverse = getattr(self.crafting.graph, method)
        order = traverse(item_id, reverse=True)
        return tuple(self.item(key) for key in order)

    def recipe_edges(self, item_id):
        graph = self.crafting.graph
        vertices = (item_id, *graph.ancestors(item_id))
        return tuple((source, target, weight) for target in vertices
                     for source, weight in graph.predecessors(target))

    def item_types(self):
        return tuple(sorted(self.catalog.classify_by_type()))

    def pack_slots(self):
        return tuple(self.inventory.slots)

    def pack_slot(self, index):
        return self.inventory.get_slot(index)

    def pack_summary(self):
        return self.inventory.used_slots, self.inventory.capacity, self.inventory.total_weight

    def equipment_slots(self):
        return self.equipment.slots

    def loadout(self):
        return dict(self.equipment.snapshot())

    def shop_offers(self):
        return self.shop.offers()

    def exchange_offers(self):
        return self.market.active_listings()

    def exchange_quote(self, item):
        return self.market.dynamic_price(item)

    def shop_sale_quote(self, item):
        return self.shop.sale_quote(item)

    def exchange_sale_quote(self, item):
        return self.market.sale_quote(item)

    def owned_items(self):
        """Return each carried catalog item once with its total quantity."""
        counts = HashTable()
        for entry in self.inventory.items:
            key = entry.item.item_id
            counts.insert(key, counts.search(key, 0) + entry.quantity)
        items = ((self.item(key), counts.search(key)) for key in counts.keys())
        return merge_sort(items, key=lambda entry: entry[0].name.casefold())

    def recipes(self):
        return self.crafting.all_recipes()

    def recipe(self, item_id):
        return self.crafting.get_recipe(item_id)

    def recipe_missing(self, item_id, times):
        return self.crafting.missing_materials(item_id, self.inventory, times)

    def recipe_preview(self, item_id, times):
        trial = InventorySystem(self.inventory.capacity)
        trial.restore(self.inventory.snapshot())
        return self.crafting.craft(item_id, trial, times)

    def recipe_raw_materials(self, item_id):
        return tuple((self.item(key), count) for key, count in self.crafting.raw_materials(item_id))

    def quest_journal(self):
        return self.quests.ranked()

    def quest_progress(self, quest):
        return (self.quests.status(quest.quest_id), self.quests.blockers(quest, self.character),
                self.quests.missing_items(quest, self.inventory))

    def quest_dependencies(self, quest):
        graph = self.quests.graph
        ids = graph.bfs(quest.quest_id, reverse=True)
        entries = tuple(self.quests.quests.search(key) for key in ids)
        edges = tuple((source, key, None) for key in ids for source, _ in graph.predecessors(key))
        return entries, edges

    def recent_actions(self):
        return tuple(action.label for action in self.history.get_history()[:5])

    def trade_totals(self):
        """Return shop and market totals for the current adventurer."""
        bought = sum(qty * price for _, qty, price, direction in self.shop.transactions if direction == "Buy")
        sold = sum(qty * price for _, qty, price, direction in self.shop.transactions if direction == "Sell")
        for fill in self.market.transactions:
            if fill.buyer_character_id == self.character.character_id:
                bought += fill.total_price
            if fill.seller_character_id == self.character.character_id:
                sold += fill.total_price
        return bought, sold

    @staticmethod
    def performance_benchmark(size):
        return benchmark(size)

    def match_view(self):
        return self._match.view()

    def match_start(self):
        return self._match.start()

    def match_flip(self, index):
        return self._match.flip(index)

    def match_cover(self):
        return self._match.cover()

    def shift_view(self):
        return self._shift.view()

    def shift_start(self, practice=False):
        return self._shift.start(practice)

    def shift_strike(self, index):
        return self._shift.strike(index)

    def shift_next_wave(self):
        return self._shift.next_wave()

    def shift_stop(self):
        return self._shift.stop()
