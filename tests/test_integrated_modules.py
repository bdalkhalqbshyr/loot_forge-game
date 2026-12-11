import pytest

from core.character.character import Character
from core.items.item import Item
from core.market.market_listing import MarketListing
from core.recipes.recipe import Recipe
from core.recipes.recipe_material import RecipeMaterial
from data_structures.binary_search_tree import BinarySearchTree
from data_structures.custom_array import CustomArray
from data_structures.graph import Graph
from data_structures.heap import Heap, PriorityQueue
from data_structures.queue import Queue
from data_structures.stack import Stack
from systems.crafting_system import CraftingSystem
from systems.errors import GameError
from systems.inventory_system import InventorySystem
from systems.market_system import MarketSystem


def test_array_uses_fixed_slots_and_protects_shrinking():
    slots = CustomArray(3)
    slots[2] = "ore"
    with pytest.raises(ValueError):
        slots.resize(2)
    slots.swap(2, 0)
    assert slots.resize(1) is None
    assert list(slots) == ["ore"]


def test_stack_and_queue_order_and_underflow():
    stack = Stack(max_size=2)
    queue = Queue()
    for element in ("ore", "coal"):
        stack.push(element)
        queue.enqueue(element)
    with pytest.raises(OverflowError):
        stack.push("iron")
    assert [stack.pop(), stack.pop()] == ["coal", "ore"]
    assert [queue.dequeue(), queue.dequeue()] == ["ore", "coal"]
    with pytest.raises(IndexError):
        queue.dequeue()


def test_heap_order_and_priority_ties():
    heap = Heap()
    for value in [8, 5, 7, 3]:
        heap.insert(value)
    assert [heap.extract() for _ in range(4)] == [3, 5, 7, 8]
    priority = PriorityQueue()
    for value, rank in [("first", 10), ("second", 10), ("hard", 5)]:
        priority.push(value, rank)
    assert priority.to_sorted_list() == ["first", "second", "hard"]
    assert len(priority) == 3


def test_bst_remove_root_and_preserve_duplicate_bucket():
    tree = BinarySearchTree()
    for key, value in [(5, "root"), (2, "left"), (8, "right"), (6, "a"), (6, "b")]:
        tree.insert(key, value)
    assert tree.remove(5, "root")
    assert tree.search(6) == ["a", "b"]
    assert tree.range_search(5, 7) == [(6, "a"), (6, "b")]
    assert len(tree) == 4


def test_graph_traversal_weight_and_cycle_detection():
    graph = Graph()
    for source, target in [("a", "b"), ("a", "c"), ("b", "d"), ("c", "d")]:
        graph.add_edge(source, target, 2)
    assert graph.get_weight("a", "b") == 2
    assert graph.bfs("a") == ["a", "b", "c", "d"]
    assert graph.dfs("a") == ["a", "b", "d", "c"]
    assert graph.bfs("d", reverse=True) == ["d", "b", "c", "a"]
    assert graph.topological_sort() == ["a", "b", "c", "d"]
    graph.add_edge("d", "a")
    assert graph.has_cycle()
    graph.remove_edge("d", "a")
    assert not graph.has_cycle()


@pytest.fixture
def materials():
    ore = Item(1, "Ore", 10, 1, True, 10, "Material", "Common", None)
    iron = Item(2, "Iron", 30, 2, True, 10, "Material", "Uncommon", None)
    return ore, iron


def test_crafting_full_pack_and_recipe_replacement(materials):
    ore, iron = materials
    coal = Item(3, "Coal", 4, 1, True, 10, "Material", "Common", None)
    system = CraftingSystem((Recipe(1, iron, 1, 5, [RecipeMaterial(1, ore, 1)]),))
    pack = InventorySystem(1)
    assert pack.add_item(ore, 2)
    before = pack.snapshot()
    with pytest.raises(GameError, match="no room"):
        system.craft(iron.item_id, pack)
    assert pack.snapshot() == before
    system.add_recipe(Recipe(1, iron, 1, 5, [RecipeMaterial(2, coal, 1)]))
    assert system.graph.predecessors(iron.item_id) == [(coal.item_id, 1)]
    with pytest.raises(GameError, match="circular"):
        system.add_recipe(Recipe(2, coal, 1, 5, [RecipeMaterial(3, iron, 1)]))
    assert system.graph.predecessors(iron.item_id) == [(coal.item_id, 1)]


def test_market_stock_gold_and_demand_unchanged_when_inventory_full(materials):
    ore, iron = materials
    buyer = Character(1, "Buyer", gold=100)
    market = MarketSystem([MarketListing(1, 2, iron, 3, 30)])
    pack = InventorySystem(1)
    pack.add_item(ore)
    before = market.snapshot()
    with pytest.raises(GameError, match="no room"):
        market.buy(buyer, pack, iron, 2)
    assert market.snapshot() == before
    assert buyer.gold == 100
    assert pack.remove_item(0)
    assert market.buy(buyer, pack, iron, 2) == 60
    assert market.active_listings(iron.item_id)[0].quantity == 1
    assert market.dynamic_price(iron) > iron.price
