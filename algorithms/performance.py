"""Reproducible workloads for the DSA Performance page."""

from random import Random
from time import perf_counter

from algorithms.search_sort import binary_search, merge_sort, selection_sort
from data_structures.hash_table import HashTable


def benchmark(size):
    """Measure matching lookup targets and matching unsorted sort inputs."""
    generator = Random(811)
    values = list(range(size))
    generator.shuffle(values)
    keys = tuple(generator.randrange(size) for _ in range(300))
    table = HashTable()
    for value in values:
        table.insert(value, value)
    sorted_values = tuple(range(size))

    def measure(operation):
        start = perf_counter()
        operation()
        return (perf_counter() - start) * 1000

    return (
        ("Linear lookup", measure(lambda: [values.index(key) for key in keys])),
        ("Binary search", measure(lambda: [binary_search(sorted_values, key) for key in keys])),
        ("Hash lookup", measure(lambda: [table.search(key) for key in keys])),
        ("Selection sort", measure(lambda: selection_sort(values))),
        ("Merge sort", measure(lambda: merge_sort(values))),
    )
