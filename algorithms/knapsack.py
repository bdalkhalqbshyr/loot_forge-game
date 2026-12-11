"""0/1 inventory optimization using dynamic programming."""

from dataclasses import dataclass

from data_structures.custom_array import CustomArray


@dataclass(frozen=True)
class Candidate:
    name: str
    weight: int
    value: int


@dataclass(frozen=True)
class Packing:
    value: int
    weight: int
    selected: tuple


EXAMPLE = (
    Candidate("Iron Sword", 5, 100),
    Candidate("Iron Shield", 6, 80),
    Candidate("Iron Cuirass", 9, 80),
    Candidate("Forge Hammer", 12, 110),
)


def optimize(candidates, capacity):
    """Choose each candidate at most once. O(n × capacity) time and space."""
    if type(capacity) is not int or capacity < 0:
        raise ValueError("Capacity must be a nonnegative integer.")
    candidates = tuple(candidates)
    table = CustomArray(len(candidates) + 1)
    table[0] = [0] * (capacity + 1)
    for row, item in enumerate(candidates, start=1):
        if type(item.weight) is not int or item.weight < 0:
            raise ValueError("Weights must be nonnegative integers.")
        previous = table[row - 1]
        current = previous.copy()
        for weight in range(item.weight, capacity + 1):
            current[weight] = max(previous[weight], previous[weight - item.weight] + item.value)
        table[row] = current

    remaining, selected = capacity, []
    for row in range(len(candidates), 0, -1):
        if table[row][remaining] != table[row - 1][remaining]:
            item = candidates[row - 1]
            selected.append(item)
            remaining -= item.weight
    return Packing(table[len(candidates)][capacity], capacity - remaining, tuple(reversed(selected)))
