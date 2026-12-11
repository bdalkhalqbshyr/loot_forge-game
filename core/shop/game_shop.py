from core.items.item import Item


class GameShop:

    def __init__(
        self,
        item: Item,
        quantity: int,
        total_price: int | None = None,
    ):
        self._item = item
        self.quantity = quantity
        unit_price = getattr(item, "price", 0)
        self.total_price = (
            total_price if total_price is not None else unit_price * self.quantity
        )

    @property
    def item(self) -> Item:
        return self._item

    @property
    def quantity(self) -> int:
        return self._quantity

    @quantity.setter
    def quantity(self, value: int) -> None:
        if value < 0:
            raise ValueError("Quantity cannot be negative.")
        self._quantity = value

    @property
    def total_price(self) -> int:
        return self._total_price

    @total_price.setter
    def total_price(self, value: int) -> None:
        if value < 0:
            raise ValueError("Total price cannot be negative.")
        self._total_price = value

    @property
    def calculated_total_price(self) -> int:
        unit_price = getattr(self._item, "price", 0)
        return unit_price * self._quantity