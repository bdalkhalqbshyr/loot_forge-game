import random
import time
from core.items.item import Item
from core.items.item_status import ItemStatus
from systems.item_service import ItemManager

N = 20_000
LOOKUPS = 200


def make_item(i):
    return Item(
        item_id=i, name=f"item_{i}", price=10, weight=1,
        is_stackable=False, max_stack=1,
        item_type="Weapon", rarity="Common",
        status=ItemStatus(0, 0, 0),
    )


def test_hash_search_faster_than_linear_search():
    items = [make_item(i) for i in range(N)]
    mgr = ItemManager(items)
    targets = [random.randrange(N) for _ in range(LOOKUPS)]

    start = time.perf_counter()
    for t in targets:
        for item in items:                 # linear search
            if item.item_id == t:
                break
    linear_time = time.perf_counter() - start

    start = time.perf_counter()
    for t in targets:
        mgr.search_by_id(t)                # hash search
    hash_time = time.perf_counter() - start

    print(f"\nLinear: {linear_time:.4f}s | Hash: {hash_time:.4f}s")
    assert hash_time < linear_time