from core.items.item import Item


class QuestReward:

    def __init__(self, reward_id, item: Item, quantity: int):
        self._reward_id = reward_id
        self._item = item
        self._quantity = quantity

    @property
    def reward_id(self):
        return self._reward_id

    @property
    def item(self) -> Item:
        return self._item

    @property
    def quantity(self) -> int:
        return self._quantity