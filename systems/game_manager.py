"""The interface shared by the desktop GUI and headless integration checks."""

import os
import shutil
from dataclasses import dataclass
from math import cos, floor, hypot, pi
from pathlib import Path
from tempfile import NamedTemporaryFile

from algorithms.knapsack import Candidate, EXAMPLE, optimize
from algorithms.performance import benchmark
from algorithms.search_sort import binary_search, merge_sort
from core.quests.quest_objective import ObjectiveProgress
from data_access.connection import DATABASE_PATH
from data_access.save_repository import SaveRepository
from data_structures.hash_table import HashTable
from systems.crafting_system import CraftingSystem
from systems.equipment_system import EquipmentSystem
from systems.errors import GameError
from systems.atlas import AtlasView, MapMarker, terrain_samples
from systems.expedition import CreatureView, ExpeditionView, TrackedQuest
from systems.inventory_system import InventorySystem
from systems.item_service import ItemManager
from systems.market_system import MarketSystem
from systems.quest_system import QuestSystem
from systems.settlement_catalog import BY_SITE, PEOPLE, VILLAGE_KEYS, VILLAGES, in_settlement
from systems.shop_system import ShopSystem
from systems.tavern_system import GoblinShift, MimicMatch
from systems.undo_redo import Action, UndoRedoSystem
from systems.village_trading import VillageTrading
from systems.wildlands_system import BELLKEEPER, Wildlands, WorldChanges
from systems.world_terrain import BEACONS, BUILD_BLOCKS, DROPS, LANDMARKS, SPAWN, Block, biome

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
    world: WorldChanges
    village: tuple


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
        position, edits, ledger, metrics, tracking = data["world"]
        world = Wildlands(WorldChanges(edits, ledger, metrics), position)
        credits = HashTable()
        for identity, gold in data["credits"]:
            credits.insert(identity, gold)
        self.character, self.catalog = character, catalog
        self.inventory, self.equipment = inventory, equipment
        self.crafting, self.quests = crafting, quests
        self.shop, self.market, self._world = shop, market, world
        self._village = VillageTrading(*data["village"])
        self._quest_order = tuple(quests.ranked())
        self._tracked_quest = self._saved_focus = tracking
        self._credits, self._revision = credits, data["revision"]
        self.history = UndoRedoSystem()
        self._sync_stats()
        self._saved_state = self.snapshot()
        self._saved_position = self._world.checkpoint()

    @property
    def stats(self):
        return self.character.state

    @property
    def dirty(self):
        return (self._tracked_quest != self._saved_focus or self._world.checkpoint() != self._saved_position
                or self.snapshot() != self._saved_state)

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
            self._world.changes(),
            self._village.snapshot(),
        )

    def _restore(self, state):
        for key, value in zip(self._PROGRESS, state.progress):
            setattr(self.character, key, value)
        self.inventory.restore(state.inventory)
        self.equipment.restore(state.equipment)
        self.shop.restore(state.shop)
        self.market.restore(state.market)
        self.quests.restore(state.journal)
        self._world.restore_changes(state.world)
        self._village.restore(state.village)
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
        position = self._world.checkpoint()
        self._revision = self._store.save(
            self.character, self.stats, state, self._revision, position, self._tracked_quest)
        self._saved_state, self._saved_position, self._saved_focus = state, position, self._tracked_quest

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
        def craft_batch():
            made = self.crafting.craft(item_id, self.inventory, times)
            self._world.record("craft", item_id, made)
            return made
        return self._change("Craft item", craft_batch)

    def _quest_contact(self, quest_id, resident):
        quest = self.quests.get(quest_id)
        if quest and quest.giver:
            person = PEOPLE[quest.giver]
            if resident != quest.giver:
                place = BY_SITE[person.home][0]
                raise GameError(f"Speak to {person.name} at {place}.")
            self._require_villager(resident)

    def accept_quest(self, quest_id, resident=None):
        self._quest_contact(quest_id, resident)
        return self._change("Accept quest", self.quests.accept, quest_id, self.character)

    def complete_quest(self, quest_id, resident=None):
        self._quest_contact(quest_id, resident)

        def award(amount):
            if self.character.grant_xp(amount):
                self.character.current_health = self.equipment.totals(self.character).total_health

        quest = self.quests.get(quest_id)
        objectives = self.quest_objectives(quest, include_items=False) if quest else ()
        claimed = self._change(
            "Claim quest reward", self.quests.complete, quest_id, self.character, self.inventory, award, objectives)
        if self._tracked_quest == quest_id:
            self._tracked_quest = None
        return claimed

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
        return self._quest_order

    def quest_objectives(self, quest, include_items=True):
        finished = self.quests.status(quest.quest_id) == "Completed"
        goals = tuple(ObjectiveProgress(goal.label, goal.amount if finished else min(
            goal.amount, self._world.objective_count(goal.kind, goal.target)),
            goal.amount, goal.landmark) for goal in quest.objectives)
        if not include_items:
            return goals
        return goals + tuple(ObjectiveProgress(
            f"Deliver {item.name}", quantity if finished else min(quantity, self.inventory.get_item_quantity(item.item_id)),
            quantity) for item, quantity in quest.requirements)

    def quest_pin(self, quest_id):
        quest = self.quests.get(quest_id)
        state = self.quests.status(quest_id)
        can_find_giver = quest and quest.giver and state == "Available" and not self.quests.blockers(quest, self.character)
        if state != "InProgress" and not can_find_giver:
            raise GameError("Accept this quest before pinning it.")
        self._tracked_quest = None if self._tracked_quest == quest_id else quest_id
        return self._tracked_quest is not None

    def quest_pinned(self, quest_id):
        return self._tracked_quest == quest_id

    def active_quest(self):
        pinned = self.quests.get(self._tracked_quest) if self._tracked_quest is not None else None
        if pinned is not None:
            state = self.quests.status(pinned.quest_id)
            if state == "InProgress" or pinned.giver and state == "Available" and not self.quests.blockers(pinned, self.character):
                return pinned
        active = [quest for quest in self._quest_order if self.quests.status(quest.quest_id) == "InProgress"]
        return next((quest for quest in active if quest.objectives), active[0] if active else None)

    def _quest_tracker(self):
        quest = self.active_quest()
        if quest is None:
            return None
        guide = PEOPLE.get(quest.giver)
        if guide and self.quests.status(quest.quest_id) == "Available":
            _, x, z = BY_SITE[guide.home]
            return TrackedQuest(quest.name, f"Talk to {guide.name} · T", "", (x, z), False)
        goals = self.quest_objectives(quest)
        remaining = next((objective for objective in goals if not objective.complete), None)
        if remaining is None:
            if guide:
                _, x, z = BY_SITE[guide.home]
                return TrackedQuest(quest.name, f"Return to {guide.name} · T", "", (x, z), True)
            return TrackedQuest(quest.name, "Ready to claim · J", "", None, True)
        location = None
        if remaining.landmark:
            _, _, x, z = next(entry for entry in LANDMARKS if entry[0] == remaining.landmark)
            location = x, z
        return TrackedQuest(quest.name, remaining.label, f"{remaining.count}/{remaining.amount}", location, False)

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
        for resident, item_id, qty, price, direction in self._village.receipts:
            if direction == "Buy":
                bought += qty * price
            else:
                sold += qty * price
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

    def resident_profile(self, resident):
        return PEOPLE.get(resident)

    def _require_villager(self, resident):
        world = self._world
        return world.villagers.require(world.x, world.y, world.z, world.time, resident)

    def world_talk(self):
        world = self._world
        nearby = self._require_villager(None)
        key = "talk:" + nearby.key
        if key not in world.ledger:
            self._change(f"Talk to {nearby.name}", world.remember, key)
        return PEOPLE[nearby.key]

    def resident_quests(self, resident):
        return tuple(quest for quest in self._quest_order if quest.giver == resident)

    def resident_offers(self, resident):
        return self._village.offers(resident)

    def resident_trade(self, resident, item_id, quantity, buy):
        self._require_villager(resident)
        label = "Buy from" if buy else "Sell to"
        name = PEOPLE[resident].name
        return self._change(f"{label} {name}", self._village.trade, resident,
                            self.character, self.inventory, self.item(item_id), quantity, buy)

    def world_view(self):
        world = self._world
        target = world.aim.enemy
        block = world.aim.block
        foes = tuple(
            CreatureView(foe.key, foe.creature.family, (foe.x, foe.y, foe.z, foe.yaw), foe.flash > 0 or foe.stunned > 0, foe.windup > 0)
            for foe in world.enemies.values() if hypot(foe.x - world.x, foe.z - world.z) < 24
        )
        markers = tuple((name, x, z, "site:" + tag in world.ledger) for tag, name, x, z in LANDMARKS)
        residents = world.villagers.visible(world.x, world.z, world.time)
        contact = world.villagers.contact(world.x, world.y, world.z, world.time)
        villages = tuple((village.name, village.x, village.z, village.accent,
                          "site:" + village.key in world.ledger) for village in VILLAGES)
        nearby = world.nearby_beacon()
        beacons = tuple((x, y, z, "beacon:" + key in world.ledger) for key, (_, x, y, z) in BEACONS.items())
        return ExpeditionView(
            world.checkpoint(), world.zone, block.material.name.title() if block else "",
            (target.creature.name, target.hp, target.creature.health, target.windup, target.stunned > 0)
            if target else (),
            self.character.current_health, self.stats.total_health, world.stamina, world.guard, world.swing,
            world.damage_flash, world.message, foes, world.selected,
            sum(key.startswith("site:") for key in world.ledger), markers,
            block.block if block else None, world.combo, world.evading, world.parry_window > 0,
            self._quest_tracker(), beacons, f"G · Light {nearby[1]} beacon" if nearby and not nearby[2] else "",
            residents, villages, f"T · Talk to {contact.name}" if contact else "",
            .82 + .18 * cos(world.time * 2 * pi / 190), world.villagers.safe(world.x, world.z),
        )

    def world_atlas(self):
        """Sample all residents and current quest goals, including those outside render range."""
        world = self._world
        poses = world.villagers.map_positions(world.time)
        markers = [MapMarker("camp", "Ember Camp", "landmark", (SPAWN[0], SPAWN[2]),
                             "Guild camp and recall point.", "Camp")]
        for key, name, x, z in LANDMARKS:
            visited = "site:" + key in world.ledger
            is_village = key in VILLAGE_KEYS
            status = "Travel unlocked" if is_village and visited else "Discovered" if visited else "Undiscovered"
            detail = ("Select Fast travel to arrive at the village square." if visited else
                      "Discover this village on foot to unlock fast travel.") if is_village else "Ashwild landmark."
            markers.append(MapMarker(key, name, "village" if is_village else "landmark",
                                     (x + .5, z + .5), detail, status, visited))
        for person in PEOPLE.values():
            pose = poses.get(person.key)
            if pose:
                x, _, z, _ = pose
            else:
                _, x, z = BY_SITE[person.home]
            name = BY_SITE[person.home][0]
            role = person.role + (" · Trader" if self.resident_offers(person.key) else "")
            markers.append(MapMarker("npc:" + person.key, person.name, "resident", (x, z), role, name))
        for quest in self._quest_order:
            state = self.quests.status(quest.quest_id)
            if state == "InProgress" or (state == "Available" and self.quest_pinned(quest.quest_id)
                                         and not self.quests.blockers(quest, self.character)):
                markers.append(self._atlas_quest(quest, poses))
        village = in_settlement(world.x, world.z)
        return AtlasView(world.checkpoint(), world.zone, tuple(markers), village.key if village else None,
                         world.travel_threatened())

    def _atlas_quest(self, quest, poses):
        """Use the first incomplete objective, or the quest giver for turn-in."""
        goals = self.quest_objectives(quest)
        pending = next(((index, goal) for index, goal in enumerate(goals) if not goal.complete), None)
        available = self.quests.status(quest.quest_id) == "Available"
        resident, site, position = None, None, None
        if quest.giver and (available or pending is None):
            resident = PEOPLE[quest.giver]
            site = resident.home
            detail = f"{'Talk to' if available else 'Return to'} {resident.name}"
        elif pending is None:
            detail = "Ready to claim in the quest journal."
        else:
            index, goal = pending
            site = goal.landmark
            if index < len(quest.objectives) and quest.objectives[index].kind == "talk":
                resident = PEOPLE.get(quest.objectives[index].target)
            detail = f"{goal.label} · {goal.count}/{goal.amount}"
        if resident and (pose := poses.get(resident.key)):
            position = (pose[0], pose[2])
        elif site:
            position = next(((x + .5, z + .5) for key, _, x, z in LANDMARKS if key == site), None)
        if position is None and pending is not None:
            detail += " · No fixed location"
        status = "Tracked" if self.quest_pinned(quest.quest_id) else "Ready to claim" if pending is None else "Active"
        return MapMarker(f"quest:{quest.quest_id}", quest.name, "quest", position, detail, status)

    @staticmethod
    def atlas_terrain(x, z, count, step):
        return terrain_samples(x, z, count, step)

    def world_fast_travel(self, village_key):
        village = VILLAGE_KEYS.get(village_key)
        if village is None:
            raise GameError("Choose a village to fast travel.")
        if "site:" + village.key not in self._world.ledger:
            raise GameError(f"Discover {village.name} on foot first.")
        current = in_settlement(self._world.x, self._world.z)
        if current and current.key == village_key:
            raise GameError(f"You are already in {village.name}.")
        self._world.travel_to(village)
        return village.name

    def world_materials(self):
        return tuple((self.item(DROPS[block]), self.inventory.get_item_quantity(DROPS[block]))
                     for block in BUILD_BLOCKS)

    def world_look(self, yaw, pitch):
        self._world.look(yaw, pitch)

    def world_select(self, index):
        self._world.select(index)

    def world_faces(self, chunk):
        return self._world.terrain.faces(chunk)

    def world_render_changes(self):
        changed = set(self._world.terrain.changed)
        self._world.terrain.changed.clear()
        return id(self._world), changed, self._world.terrain.version

    def world_map(self, center_x, center_z, radius):
        terrain = self._world.terrain
        samples = []
        for z in range(center_z - radius, center_z + radius + 1):
            for x in range(center_x - radius, center_x + radius + 1):
                height, material = terrain.top_visible(x, z)
                samples.append((x, z, height, biome(x, z), material))
        return tuple(samples)

    def world_note(self, message):
        self._world.note(message)

    def world_dodge(self, forward=0, across=0):
        self._world.dodge(forward, across)

    def world_light(self):
        self._change("Light beacon", self._world.light_beacon)

    def world_recall(self):
        self._world.recall()
        self._world.note("Back at the guild camp. Rest here to recover your health.")

    def world_rest(self):
        def rest():
            if self._world.zone != "Ember Camp" and not self._world.villagers.safe(self._world.x, self._world.z):
                raise GameError("Rest at Ember Camp or in a village.")
            self.character.current_health = self.stats.total_health
        self._change("Rest at camp", rest)
        self._world.note(f"You rested at {self._world.zone}. Health restored.")

    def world_drink(self):
        def drink():
            if self.character.current_health >= self.stats.total_health:
                raise GameError("Your health is already full.")
            for identity, healing in ((103, 30), (1022, 30), (1024, 65)):
                if self.inventory.remove_item_by_id(identity):
                    self.character.current_health = min(self.stats.total_health, self.character.current_health + healing)
                    return self.item(identity).name
            raise GameError("You do not have a health potion.")
        name = self._change("Drink potion", drink)
        self._world.note(f"You drank a {name}.")

    def world_mine(self):
        world = self._world
        cell, material = world.mine_target()
        item = self.item(DROPS[material])

        def mine():
            if not self.inventory.add_item(item):
                raise GameError("Your pack is full. The block stays in place.")
            if not world.terrain.set_block(cell, Block.AIR):
                return False
            world.record("mine", item.item_id)
            x, _, z = cell
            for site, _, sx, sz in LANDMARKS:
                if hypot(x - sx, z - sz) <= 5:
                    world.record("mine", f"{item.item_id}@{site}")
            return True

        self._change(f"Mine {item.name}", mine)
        world.swing = .22
        world.update_aim()
        world.note(f"+1 {item.name}")

    def world_place(self):
        world = self._world
        cell, material = world.build_target()
        item = self.item(DROPS[material])

        def place():
            if not self.inventory.remove_item_by_id(item.item_id):
                raise GameError(f"You need {item.name} in your pack.")
            if not world.terrain.set_block(cell, material):
                return False
            if world.remember("build:" + "/".join(map(str, cell))):
                world.record("build")
            return True

        self._change(f"Place {item.name}", place)
        world.swing = .19
        world.update_aim()
        world.note(f"Placed {item.name}.")

    def _expedition_award(self, gold, xp):
        self.character.gold += gold
        levels = self.character.grant_xp(xp)
        self._sync_stats()
        if levels:
            self.character.current_health = self.stats.total_health
        # Whole-inventory action snapshots cannot be replayed across a new combat reward.
        self.history = UndoRedoSystem()
        return levels

    def world_strike(self):
        world = self._world
        foe, critical, damage = world.strike(self.stats.total_attack, self.stats.critical_chance)
        if foe is None:
            world.note("Step closer and center the reticle on a creature.")
        elif foe.hp > 0:
            kind = "Finisher" if world.combo == 3 else "Critical hit" if critical else f"Hit {world.combo}"
            world.note(f"{kind} · {damage} damage to {foe.creature.name}.")
        else:
            creature = foe.creature
            levels = self._expedition_award(creature.gold, creature.xp)
            world.note(f"{creature.name} defeated · +{creature.gold} gold, +{creature.xp} XP"
                       + (f" · Level {self.character.level}!" if levels else ""))

    def world_primary(self):
        if self._world.aim.enemy is not None or self._world.aim.block is None:
            self.world_strike()
        else:
            self.world_mine()

    def world_tick(self, dt, control):
        world = self._world
        attacks, discovery = world.tick(dt, control, self.stats.speed)
        for foe in attacks:
            creature = foe.creature
            if world.evading:
                if not world.dodge_credited:
                    world.record("evade")
                    world.dodge_credited = True
                    self.history = UndoRedoSystem()
                world.note("Evaded the strike.")
                continue
            if world.parry_window > 0:
                world.parry_window = 0
                foe.stunned = .95 if creature == BELLKEEPER else 1.18
                foe.flash = .24
                world.stamina = min(100, world.stamina + 18)
                world.record("parry")
                self.history = UndoRedoSystem()
                world.note(f"Parried {creature.name} · counterattack now.")
                continue
            damage = max(1, creature.damage + (4 if creature == BELLKEEPER and foe.hp * 2 < creature.health else 0)
                         - self.stats.total_defense // 4)
            if world.guard:
                shield = self.equipment.get("Shield")
                damage = max(1, damage // (4 if shield else 2))
            self.character.current_health = max(0, self.character.current_health - damage)
            world.damage_flash = .4
            if not world.guard:
                world.combo = world.combo_time = 0
            world.note(f"{'Blocked part of the hit' if world.guard else creature.name + ' hit you'} · {damage} damage.")
            self.history = UndoRedoSystem()
            if self.character.current_health == 0:
                cost = min(self.character.gold, 20)
                self.character.gold -= cost
                world.recall()
                self.character.current_health = self.stats.total_health
                world.note(f"The guild rescued you. You recovered at camp and paid {cost} gold.")
                return
        if discovery and world.remember("site:" + discovery[0]):
            self._expedition_award(15, 24)
            village = next((village for village in VILLAGES if village.key == discovery[0]), None)
            tip = " · Press T near a resident." if village else "."
            world.note(f"Discovered {discovery[1]} · +15 gold, +24 XP{tip}")
