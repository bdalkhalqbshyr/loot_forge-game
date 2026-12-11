class MarketTransaction:

    def __init__(
        self,
        transaction_id,
        listing_id: int,
        seller_character_id: int,
        buyer_character_id: int,
        total_price: int,
    ):
        self._transaction_id = transaction_id
        self._listing_id = listing_id
        self._seller_character_id = seller_character_id
        self._buyer_character_id = buyer_character_id
        self._total_price = total_price

    @property
    def transaction_id(self):
        return self._transaction_id

    @transaction_id.setter
    def transaction_id(self, value) -> None:
        self._transaction_id = value

    @property
    def listing_id(self) -> int:
        return self._listing_id

    @property
    def seller_character_id(self) -> int:
        return self._seller_character_id

    @property
    def buyer_character_id(self) -> int:
        return self._buyer_character_id

    @property
    def total_price(self) -> int:
        return self._total_price
    