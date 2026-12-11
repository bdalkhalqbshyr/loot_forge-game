# %%
from dataclasses import dataclass
from itertools import count


class BSTNode:
    def __init__(self, key, value):
        self.key = key
        self.values = [value]
        self.left = None
        self.right = None


class BinarySearchTree:
    def __init__(self):
        self.root = None
        self._size = 0

    def __len__(self):
        return self._size

    def is_empty(self):
        return self.root is None

    def insert(self, key, value):
        if self.root is None:
            self.root = BSTNode(key, value)
        else:
            node = self.root
            while True:
                if key == node.key:
                    node.values.append(value)
                    break
                elif key < node.key:
                    if node.left is None:
                        node.left = BSTNode(key, value)
                        break
                    node = node.left
                else:
                    if node.right is None:
                        node.right = BSTNode(key, value)
                        break
                    node = node.right
        self._size += 1

    def search(self, key):
        node = self.root
        while node:
            if key == node.key:
                return list(node.values)
            node = node.left if key < node.key else node.right
        return []

    def find_min(self):
        if not self.root:
            return None
        node = self.root
        while node.left:
            node = node.left
        return node.key, list(node.values)

    def find_max(self):
        if not self.root:
            return None
        node = self.root
        while node.right:
            node = node.right
        return node.key, list(node.values)

    def range_search(self, low, high):
        result = []

        def walk(node):
            if not node:
                return
            if low < node.key:
                walk(node.left)
            if low <= node.key <= high:
                result.extend((node.key, v) for v in node.values)
            if node.key < high:
                walk(node.right)

        walk(self.root)
        return result

    def inorder(self):
        result = []

        def walk(node):
            if node:
                walk(node.left)
                result.extend((node.key, v) for v in node.values)
                walk(node.right)

        walk(self.root)
        return result

    def inorder_desc(self):
        return list(reversed(self.inorder()))

    def remove(self, key, value):
        removed = [False]

        def _remove(node, key):
            if node is None:
                return None
            if key < node.key:
                node.left = _remove(node.left, key)
            elif key > node.key:
                node.right = _remove(node.right, key)
            else:
                if value not in node.values:
                    return node
                node.values.remove(value)
                removed[0] = True
                if node.values:
                    return node
                if node.left is None:
                    return node.right
                if node.right is None:
                    return node.left
                successor = node.right
                while successor.left:
                    successor = successor.left
                node.key, node.values = successor.key, successor.values
                node.right = self._delete_node(node.right, successor.key)
            return node

        self.root = _remove(self.root, key)
        if removed[0]:
            self._size -= 1
        return removed[0]

    def _delete_node(self, node, key):
        if node is None:
            return None
        if key < node.key:
            node.left = self._delete_node(node.left, key)
        elif key > node.key:
            node.right = self._delete_node(node.right, key)
        else:
            if node.left is None:
                return node.right
            if node.right is None:
                return node.left
            s = node.right
            while s.left:
                s = s.left
            node.key, node.values = s.key, s.values
            node.right = self._delete_node(node.right, s.key)
        return node


@dataclass
class MarketListing:
    listing_id: int
    item_id: int
    seller_id: int
    quantity: int
    price_per_unit: int
    status: str = "Active"


@dataclass
class MarketTransaction:
    transaction_id: int
    listing_id: int
    item_id: int
    seller_id: int
    buyer_id: int
    quantity: int
    price_per_unit: int


class MarketSystem:
    MIN_FACTOR = 0.5
    MAX_FACTOR = 2.0
    SENSITIVITY = 0.1

    def __init__(self):
        self.trees = {}
        self.listings = {}
        self.transactions = []
        self.characters = {}
        self.base_prices = {}
        self.demand = {}
        self._listing_ids = count(1)
        self._tx_ids = count(1)

    def register_character(self, character):
        self.characters[character.character_id] = character

    def set_base_price(self, item_id, price):
        self.base_prices[item_id] = price

    def sell(self, seller, item_id, quantity, price_per_unit):
        if quantity <= 0 or price_per_unit <= 0:
            print("Invalid quantity or price.")
            return None
        if hasattr(seller, "has_item") and not seller.has_item(item_id, quantity):
            print("Seller does not have enough of this item.")
            return None
        if hasattr(seller, "remove_item"):
            seller.remove_item(item_id, quantity)

        self.register_character(seller)
        listing = MarketListing(next(self._listing_ids), item_id,
                                seller.character_id, quantity, price_per_unit)
        self.listings[listing.listing_id] = listing
        self.trees.setdefault(item_id, BinarySearchTree()).insert(price_per_unit, listing)
        self.base_prices.setdefault(item_id, price_per_unit)
        return listing

    def cancel_listing(self, seller, listing_id):
        listing = self.listings.get(listing_id)
        if not listing or listing.status != "Active" or listing.seller_id != seller.character_id:
            return False
        self.trees[listing.item_id].remove(listing.price_per_unit, listing)
        listing.status = "Cancelled"
        if hasattr(seller, "add_item"):
            seller.add_item(listing.item_id, listing.quantity)
        return True

    def buy(self, buyer, item_id, quantity, max_price_per_unit=None):
        tree = self.trees.get(item_id)
        if quantity <= 0 or not tree:
            print("Nothing to buy.")
            return []
        self.register_character(buyer)

        plan, needed = [], quantity
        for price, listing in tree.inorder():
            if needed == 0:
                break
            if listing.seller_id == buyer.character_id:
                continue
            if max_price_per_unit is not None and price > max_price_per_unit:
                break
            take = min(needed, listing.quantity)
            plan.append((listing, take))
            needed -= take

        if needed > 0:
            print("Not enough stock at an acceptable price.")
            return []
        total = sum(l.price_per_unit * q for l, q in plan)
        if buyer.gold < total:
            print(f"Not enough gold: need {total}, have {buyer.gold}.")
            return []

        txs = []
        for listing, take in plan:
            cost = listing.price_per_unit * take
            buyer.gold -= cost
            seller = self.characters.get(listing.seller_id)
            if seller is not None:
                seller.gold += cost

            listing.quantity -= take
            if listing.quantity == 0:
                listing.status = "Sold"
                tree.remove(listing.price_per_unit, listing)

            tx = MarketTransaction(next(self._tx_ids), listing.listing_id, item_id,
                                   listing.seller_id, buyer.character_id,
                                   take, listing.price_per_unit)
            self.transactions.append(tx)
            txs.append(tx)

        if hasattr(buyer, "add_item"):
            buyer.add_item(item_id, quantity)
        self.demand[item_id] = self.demand.get(item_id, 0) + quantity
        return txs

    def active_listings(self, item_id=None):
        if item_id is not None:
            tree = self.trees.get(item_id)
            return [l for _, l in tree.inorder()] if tree else []
        result = []
        for tree in self.trees.values():
            result.extend(l for _, l in tree.inorder())
        return result

    def display_listings(self, item_id=None, ascending=True):
        listings = sorted(self.active_listings(item_id),
                          key=lambda l: l.price_per_unit, reverse=not ascending)
        if not listings:
            print("No active listings.")
            return
        print(f"{'ID':<5}{'Item':<7}{'Seller':<8}{'Qty':<6}{'Price/Unit':<10}")
        for l in listings:
            print(f"{l.listing_id:<5}{l.item_id:<7}{l.seller_id:<8}{l.quantity:<6}{l.price_per_unit:<10}")

    def sort_by_price(self, item_id=None, ascending=True):
        return sorted(self.active_listings(item_id),
                      key=lambda l: l.price_per_unit, reverse=not ascending)

    def best_price(self, item_id):
        tree = self.trees.get(item_id)
        return tree.find_min() if tree else None

    def search_by_price_range(self, item_id, low, high):
        tree = self.trees.get(item_id)
        return [l for _, l in tree.range_search(low, high)] if tree else []

    def supply(self, item_id):
        return sum(l.quantity for l in self.active_listings(item_id))

    def dynamic_price(self, item_id):
        base = self.base_prices.get(item_id)
        if base is None:
            return None
        supply = self.supply(item_id)
        demand = self.demand.get(item_id, 0)
        factor = 1 + self.SENSITIVITY * (demand - supply) / max(supply, 1)
        factor = max(self.MIN_FACTOR, min(self.MAX_FACTOR, factor))
        return max(1, round(base * factor))

    def apply_dynamic_pricing(self, item_id):
        new_price = self.dynamic_price(item_id)
        tree = self.trees.get(item_id)
        if new_price is None or not tree:
            return None
        for old_price, listing in tree.inorder():
            tree.remove(old_price, listing)
            listing.price_per_unit = new_price
            tree.insert(new_price, listing)
        self.demand[item_id] = 0
        return new_price


class Player:
    def __init__(self, cid, gold):
        self.character_id, self.gold, self.inv = cid, gold, {}

    def has_item(self, i, q): return self.inv.get(i, 0) >= q
    def remove_item(self, i, q): self.inv[i] -= q
    def add_item(self, i, q): self.inv[i] = self.inv.get(i, 0) + q


market = MarketSystem()
alice, bob, carol = Player(1, 100), Player(2, 500), Player(3, 400)
alice.inv[10] = 20
bob.inv[10] = 5

market.sell(alice, 10, 5, 30)
market.sell(alice, 10, 10, 25)
market.sell(bob, 10, 5, 40)

market.display_listings(10)
print("Best price:", market.best_price(10))

market.buy(carol, 10, 12)
print("Carol gold:", carol.gold, "| inventory:", carol.inv)

market.display_listings(10, ascending=False)
print("Dynamic price:", market.dynamic_price(10))

# %%



class BSTNode:
    def __init__(self, key, value):
        self.key = key
        self.values = [value]
        self.left = None
        self.right = None


class BinarySearchTree:
    def __init__(self):
        self.root = None
        self._size = 0  # number of stored values (not nodes)

    def __len__(self):
        return self._size

    def is_empty(self):
        return self.root is None

    def insert(self, key, value):
        if self.root is None:
            self.root = BSTNode(key, value)
        else:
            node = self.root
            while True:
                if key == node.key:
                    node.values.append(value)
                    break
                elif key < node.key:
                    if node.left is None:
                        node.left = BSTNode(key, value)
                        break
                    node = node.left
                else:
                    if node.right is None:
                        node.right = BSTNode(key, value)
                        break
                    node = node.right
        self._size += 1

   
    def search(self, key):
        """Return the list of values stored under `key` (empty list if none)."""
        node = self.root
        while node:
            if key == node.key:
                return list(node.values)
            node = node.left if key < node.key else node.right
        return []

    def find_min(self):
        """Return (key, values) with the smallest key, or None."""
        if not self.root:
            return None
        node = self.root
        while node.left:
            node = node.left
        return node.key, list(node.values)

    def find_max(self):
        """Return (key, values) with the largest key, or None."""
        if not self.root:
            return None
        node = self.root
        while node.right:
            node = node.right
        return node.key, list(node.values)

    def range_search(self, low, high):
        """All (key, value) pairs with low <= key <= high, ascending."""
        result = []

        def walk(node):
            if not node:
                return
            if low < node.key:
                walk(node.left)
            if low <= node.key <= high:
                result.extend((node.key, v) for v in node.values)
            if node.key < high:
                walk(node.right)

        walk(self.root)
        return result

   
    def inorder(self):
        """All (key, value) pairs sorted by key ascending."""
        result = []

        def walk(node):
            if node:
                walk(node.left)
                result.extend((node.key, v) for v in node.values)
                walk(node.right)

        walk(self.root)
        return result

    def inorder_desc(self):
        """All (key, value) pairs sorted by key descending."""
        return list(reversed(self.inorder()))

    
    def remove(self, key, value):
        """Remove one specific value stored under `key`. Returns True if removed."""
        removed = [False]

        def _remove(node, key):
            if node is None:
                return None
            if key < node.key:
                node.left = _remove(node.left, key)
            elif key > node.key:
                node.right = _remove(node.right, key)
            else:
                if value not in node.values:
                    return node
                node.values.remove(value)
                removed[0] = True
                if node.values:
                    return node
                # node is empty -> delete it from the tree
                if node.left is None:
                    return node.right
                if node.right is None:
                    return node.left
                successor = node.right
                while successor.left:
                    successor = successor.left
                node.key, node.values = successor.key, successor.values
                node.right = self._delete_node(node.right, successor.key)
            return node

        self.root = _remove(self.root, key)
        if removed[0]:
            self._size -= 1
        return removed[0]

    def _delete_node(self, node, key):
        if node is None:
            return None
        if key < node.key:
            node.left = self._delete_node(node.left, key)
        elif key > node.key:
            node.right = self._delete_node(node.right, key)
        else:
            if node.left is None:
                return node.right
            if node.right is None:
                return node.left
            s = node.right
            while s.left:
                s = s.left
            node.key, node.values = s.key, s.values
            node.right = self._delete_node(node.right, s.key)
        return node
    

# %%
from systems.market_system import MarketSystem

class Player:
    def __init__(self, cid, gold):
        self.character_id, self.gold, self.inv = cid, gold, {}
    def has_item(self, i, q): return self.inv.get(i, 0) >= q
    def remove_item(self, i, q): self.inv[i] -= q
    def add_item(self, i, q): self.inv[i] = self.inv.get(i, 0) + q
