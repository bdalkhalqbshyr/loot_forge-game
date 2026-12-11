from enum import Enum
from data_structures.stack import Stack


class ActionType(Enum):
    ADD = "Add"
    REMOVE = "Remove"
    MOVE = "Move"
    BUY = "Buy"
    SELL = "Sell"


class Action:
    def __init__(self, action_type: ActionType, item, source=None, destination=None, price=0):
        self.action_type = action_type
        self.item = item
        self.source = source
        self.destination = destination
        self.price = price

    def __repr__(self):
        return f"[{self.action_type.value}] Item: {self.item}"


class UndoRedoSystem:
    def __init__(self):
        self._undo_stack = Stack()
        self._redo_stack = Stack()

    def can_undo(self) -> bool:
        return not self._undo_stack.is_empty()

    def can_redo(self) -> bool:
        return not self._redo_stack.is_empty()

    def record_action(self, action: Action):
        self._undo_stack.push(action)
        self._redo_stack.clear()

    def undo(self):
        if not self.can_undo():
            return None
        action = self._undo_stack.pop()
        self._redo_stack.push(action)
        return action

    def redo(self):
        if not self.can_redo():
            return None
        action = self._redo_stack.pop()
        self._undo_stack.push(action)
        return action

    def get_history(self):
        return self._undo_stack.to_list()