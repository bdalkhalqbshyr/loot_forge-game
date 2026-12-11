from core.items.item import Item


class MarketListing: 

    def __init__(
        self,
        listing_id,
        seller_character_id: int,
        item: Item,
        quantity: int,
        price_per_unit: int,
        status_id: int = 1,
        status_name: str | None = None,
    ):
        self._listing_id = listing_id
        self._seller_character_id = seller_character_id
        self._item = item
        self.quantity = quantity
        self.price_per_unit = price_per_unit
        self._status_id = status_id
        self._status_name = status_name

    @property
    def listing_id(self):
        return self._listing_id

    @listing_id.setter
    def listing_id(self, value):
        self._listing_id = value

    @property
    def seller_character_id(self):
        return self._seller_character_id

    @property
    def item(self):
        return self._item

    @property
    def quantity(self):
        return self._quantity

    @quantity.setter
    def quantity(self, value):
        if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
            raise ValueError("Quantity must be a positive integer.")
        self._quantity = value

    @property
    def price_per_unit(self):
        return self._price_per_unit

    @price_per_unit.setter
    def price_per_unit(self, value):
        if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
            raise ValueError("Price per unit must be a positive integer.")
        self._price_per_unit = value

    @property
    def status_id(self):
        return self._status_id

    @property
    def status_name(self):
        return self._status_name

    @property
    def total_price(self):
        return self._quantity * self._price_per_unit