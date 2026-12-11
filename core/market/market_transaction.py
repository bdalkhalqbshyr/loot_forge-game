from dataclasses import dataclass


@dataclass(frozen=True)
class MarketTransaction:
    """A fill against a listed offer or a sale to a broker."""

    listing_id: int
    seller_character_id: int
    buyer_character_id: int
    quantity: int
    unit_price: int

    @property
    def total_price(self):
        return self.quantity * self.unit_price
