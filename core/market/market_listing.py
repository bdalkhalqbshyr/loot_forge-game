from dataclasses import dataclass

from core.items.item import Item


@dataclass(frozen=True)
class MarketListing:
    """A price-indexed offer whose price and stock change by replacement."""

    listing_id: int
    seller_character_id: int
    item: Item
    quantity: int
    price_per_unit: int
    status_id: int = 1

    @property
    def total_price(self):
        return self.quantity * self.price_per_unit
