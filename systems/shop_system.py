"""Buy from and sell back to the fixed-price shop."""

from core.shop.game_shop import GameShop
from data_structures.hash_table import HashTable
from systems.errors import GameError


class ShopSystem:
    def __init__(self, stock=(), transactions=()):
        self.restore((tuple(stock), tuple(transactions)))

    def restore(self, snapshot):
        stock, transactions = snapshot
        self.stock = HashTable()
        for item, quantity in stock:
            self.stock.insert(item.item_id, GameShop(item, quantity))
        self.transactions = list(transactions)

    def snapshot(self):
        return (
            tuple((entry.item, entry.quantity) for entry in self.offers()),
            tuple(self.transactions),
        )

    def offers(self):
        return sorted(self.stock.values(), key=lambda entry: entry.item.item_id)

    def buy(self, character, inventory, item, quantity, unit_price=None):
        """Check stock, gold and pack space before committing the purchase."""
        entry = self.stock.search(item.item_id)
        if type(quantity) is not int or quantity < 1:
            raise GameError("Enter a positive quantity.")
        if entry is None or entry.quantity < quantity:
            raise GameError("The shop does not have that quantity.")
        price_per_item = item.price if unit_price is None else unit_price
        price = price_per_item * quantity
        if character.gold < price:
            raise GameError(f"This purchase costs {price} gold.")
        if not inventory.add_item(item, quantity):
            raise GameError("Your pack has no room for this purchase.")
        character.gold -= price
        self.stock.insert(item.item_id, GameShop(item, entry.quantity - quantity))
        self.transactions.append((item.item_id, quantity, price_per_item, "Buy"))
        return price

    @staticmethod
    def sale_quote(item):
        return item.price // 2

    def sell(self, character, inventory, item, quantity, unit_price=None):
        if not inventory.remove_item_by_id(item.item_id, quantity):
            raise GameError("Your pack does not contain that quantity.")
        entry = self.stock.search(item.item_id)
        stock = entry.quantity if entry else 0
        self.stock.insert(item.item_id, GameShop(item, stock + quantity))
        price = self.sale_quote(item) if unit_price is None else unit_price
        character.gold += price * quantity
        self.transactions.append((item.item_id, quantity, price, "Sell"))
        return price * quantity
