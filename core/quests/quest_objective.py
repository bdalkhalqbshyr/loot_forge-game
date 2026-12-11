"""An event objective and its evaluated progress."""

from dataclasses import dataclass


@dataclass(frozen=True)
class QuestObjective:
    kind: str
    target: str
    amount: int
    label: str
    landmark: str | None = None


@dataclass(frozen=True)
class ObjectiveProgress:
    label: str
    count: int
    amount: int
    landmark: str | None = None

    @property
    def complete(self):
        return self.count >= self.amount
