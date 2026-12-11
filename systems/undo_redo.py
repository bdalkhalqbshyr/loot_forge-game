"""Restore the full before/after state using two custom stacks."""

from dataclasses import dataclass

from data_structures.stack import Stack


@dataclass(frozen=True)
class Action:
    label: str
    before: object
    after: object


class UndoRedoSystem:
    def __init__(self):
        self._undo_stack = Stack()
        self._redo_stack = Stack()

    def can_undo(self):
        return bool(self._undo_stack)

    def can_redo(self):
        return bool(self._redo_stack)

    def record_action(self, action):
        self._undo_stack.push(action)
        self._redo_stack.clear()

    def undo(self, restore):
        return self._apply(self._undo_stack, self._redo_stack, restore, "before")

    def redo(self, restore):
        return self._apply(self._redo_stack, self._undo_stack, restore, "after")

    @staticmethod
    def _apply(source, target, restore, state):
        if not source:
            return None
        action = source.peek()
        restore(getattr(action, state))
        target.push(source.pop())
        return action.label

    def get_history(self):
        return self._undo_stack.to_list()
