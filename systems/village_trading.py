"""Village price lists, finite stock, and trade history."""

from dataclasses import dataclass

from data_structures.hash_table import HashTable
from systems.errors import GameError
from systems.shop_system import ShopSystem


@dataclass(frozen=True)
class Price:
    item: object
    buy: int
    sell: int


class VillageTrading:
    """Reuse shop transactions while giving each resident an independent stock."""

    def __init__(self, offers=(), receipts=()):
        self.prices = HashTable()
        for resident, item, _, buy, sell in offers:
            self.prices.insert((resident, item.item_id), Price(item, buy, sell))
        self.restore((tuple((resident, item.item_id, count) for resident, item, count, _, _ in offers), receipts))

    def snapshot(self):
        stock = tuple(
            (resident, offer.item.item_id, offer.quantity)
            for resident in sorted(self.shops.keys()) for offer in self.shops.search(resident).offers()
        )
        return stock, tuple(self.receipts)

    def restore(self, snapshot):
        stock, receipts = snapshot
        buckets = {}
        for resident, identity, count in stock:
            buckets.setdefault(resident, []).append((self.prices.search((resident, identity)).item, count))
        self.shops = HashTable()
        for resident, quantities in buckets.items():
            self.shops.insert(resident, ShopSystem(tuple(quantities)))
        self.receipts = list(receipts)

    def offers(self, resident):
        shop = self.shops.search(resident)
        if shop is None:
            return ()
        return tuple(
            (entry.item, entry.quantity, self.prices.search((resident, entry.item.item_id)))
            for entry in shop.offers()
        )

    def trade(self, resident, character, inventory, item, quantity, buy):
        shop = self.shops.search(resident)
        price = self.prices.search((resident, item.item_id))
        if shop is None or price is None:
            raise GameError("This resident does not trade that item.")
        if buy:
            total = shop.buy(character, inventory, item, quantity, price.buy)
        else:
            total = shop.sell(character, inventory, item, quantity, price.sell)
        self.receipts.append((resident, *shop.transactions.pop()))
        return total
