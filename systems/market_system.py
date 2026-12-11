"""Price-ordered offers and supply/demand pricing."""

from dataclasses import replace

from core.market.market_listing import MarketListing
from core.market.market_transaction import MarketTransaction
from data_structures.binary_search_tree import BinarySearchTree
from data_structures.hash_table import HashTable
from systems.errors import GameError


class MarketSystem:
    """Use a custom hash catalog and a per-item BST of active offers."""

    def __init__(self, listings=(), demand=(), transactions=(), broker_id=2):
        self.broker_id = broker_id
        self.restore((tuple(listings), tuple(demand), tuple(transactions)))

    def snapshot(self):
        return (
            tuple(sorted(self.listings.values(), key=lambda listing: listing.listing_id)),
            tuple(sorted((key, self.demand.search(key)) for key in self.demand.keys())),
            tuple(self.transactions),
        )

    def restore(self, snapshot):
        listings, demand, transactions = snapshot
        self.listings = HashTable()
        self.trees = HashTable()
        self.demand = HashTable()
        for key, count in demand:
            self.demand.insert(key, count)
        self.transactions = list(transactions)
        for listing in listings:
            self._put(listing)

    def _put(self, listing):
        old = self.listings.search(listing.listing_id)
        item_id = listing.item.item_id
        tree = self.trees.search(item_id)
        if tree is None:
            tree = BinarySearchTree()
            self.trees.insert(item_id, tree)
        if old is not None and old.status_id == 1:
            tree.remove(old.price_per_unit, old)
        self.listings.insert(listing.listing_id, listing)
        if listing.status_id == 1:
            tree.insert(listing.price_per_unit, listing)

    def active_listings(self, item_id=None):
        """Read offers by price in O(n), or O(n log n) across the entire market."""
        if item_id is not None:
            tree = self.trees.search(item_id)
            return [listing for _, listing in tree.inorder()] if tree is not None else []
        return sorted(
            (listing for listing in self.listings.values() if listing.status_id == 1),
            key=lambda listing: (listing.price_per_unit, listing.listing_id),
        )

    def search_by_price_range(self, item_id, low, high):
        tree = self.trees.search(item_id)
        return [listing for _, listing in tree.range_search(low, high)] if tree is not None else []

    def dynamic_price(self, item):
        """Quote a bounded price using recent signed demand and active supply."""
        supply = sum(listing.quantity for listing in self.active_listings(item.item_id))
        demand = self.demand.search(item.item_id, 0)
        factor = 1 + 0.1 * (demand - supply) / max(1, supply)
        return max(1, round(item.price * min(2.0, max(0.5, factor))))

    def _next_id(self):
        return max(self.listings.keys(), default=0) + 1

    def _reprice(self, item):
        price = self.dynamic_price(item)
        for listing in self.active_listings(item.item_id):
            if listing.seller_character_id == self.broker_id:
                self._put(replace(listing, price_per_unit=price))

    def buy(self, buyer, inventory, item, quantity=1, max_price=None, credit_seller=None):
        """Plan the complete fill before changing stock, gold, or demand."""
        if type(quantity) is not int or quantity < 1:
            raise GameError("Enter a positive quantity.")
        plan = []
        remaining = quantity
        for listing in self.active_listings(item.item_id):
            if listing.seller_character_id == buyer.character_id:
                continue
            if max_price is not None and listing.price_per_unit > max_price:
                break
            filled = min(remaining, listing.quantity)
            plan.append((listing, filled))
            remaining -= filled
            if remaining == 0:
                break
        if remaining:
            raise GameError("There is insufficient stock at that price.")
        total = sum(listing.price_per_unit * filled for listing, filled in plan)
        if buyer.gold < total:
            raise GameError(f"This trade costs {total} gold.")
        if not inventory.add_item(item, quantity):
            raise GameError("Your pack has no room for this trade.")
        buyer.gold -= total
        for listing, filled in plan:
            stock = listing.quantity - filled
            fill = MarketTransaction(listing.listing_id, listing.seller_character_id, buyer.character_id,
                                     filled, listing.price_per_unit)
            self._put(replace(listing, quantity=stock, status_id=1 if stock else 2))
            self.transactions.append(fill)
            if credit_seller is not None:
                credit_seller(listing.seller_character_id, fill.total_price)
        self.demand.insert(item.item_id, self.demand.search(item.item_id, 0) + quantity)
        self._reprice(item)
        return total

    def sale_quote(self, item):
        return max(1, self.dynamic_price(item) * 3 // 5)

    def sell(self, seller, inventory, item, quantity=1):
        """Sell directly to the guild broker, moving items and paying immediately."""
        if type(quantity) is not int or quantity < 1 or seller.character_id == self.broker_id:
            raise GameError("Enter a valid quantity and seller.")
        price = self.sale_quote(item)
        if not inventory.remove_item_by_id(item.item_id, quantity):
            raise GameError("Your pack does not contain that quantity.")
        listing = next((offer for offer in self.active_listings(item.item_id)
                        if offer.seller_character_id == self.broker_id), None)
        if listing is None:
            listing = MarketListing(self._next_id(), self.broker_id, item, quantity, self.dynamic_price(item))
        else:
            listing = replace(listing, quantity=listing.quantity + quantity)
        self._put(listing)
        self.transactions.append(MarketTransaction(
            listing.listing_id, seller.character_id, self.broker_id, quantity, price
        ))
        seller.gold += price * quantity
        self.demand.insert(item.item_id, self.demand.search(item.item_id, 0) - quantity)
        self._reprice(item)
        return price * quantity

    def list_item(self, seller, inventory, item, quantity, price):
        """Reserve stock at a player-set asking price."""
        if type(price) is not int or price < 1:
            raise GameError("Enter a positive asking price.")
        if not inventory.remove_item_by_id(item.item_id, quantity):
            raise GameError("Your pack does not contain that quantity.")
        listing = MarketListing(self._next_id(), seller.character_id, item, quantity, price)
        self._put(listing)
        return listing

    def cancel_listing(self, seller, inventory, listing_id):
        listing = self.listings.search(listing_id)
        if listing is None or listing.status_id != 1 or listing.seller_character_id != seller.character_id:
            raise GameError("This offer cannot be withdrawn.")
        if not inventory.add_item(listing.item, listing.quantity):
            raise GameError("Your pack has no room for the returned items.")
        self._put(replace(listing, status_id=3))
