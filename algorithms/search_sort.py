"""Search and sorting implementations shared between gameplay and benchmarks."""


def binary_search(values, target, key=lambda value: value):
    """Return the first matching index in sorted values, or -1. O(log n) time."""
    low, high = 0, len(values)
    while low < high:
        middle = (low + high) // 2
        if key(values[middle]) < target:
            low = middle + 1
        else:
            high = middle
    return low if low < len(values) and key(values[low]) == target else -1


def selection_sort(values, key=lambda value: value, reverse=False):
    """Sort a copy by repeated selection in O(n²) time."""
    result = list(values)
    for index in range(len(result)):
        selected = index
        for candidate in range(index + 1, len(result)):
            left, right = key(result[candidate]), key(result[selected])
            if (left > right) if reverse else (left < right):
                selected = candidate
        result[index], result[selected] = result[selected], result[index]
    return result


def merge_sort(values, key=lambda value: value, reverse=False):
    """Stably sort a copy in O(n log n) time and O(n) auxiliary space."""
    values = list(values)

    def sort(start, stop):
        if stop - start < 2:
            return values[start:stop]
        middle = (start + stop) // 2
        left, right = sort(start, middle), sort(middle, stop)
        result = []
        first = second = 0
        while first < len(left) and second < len(right):
            a, b = key(left[first]), key(right[second])
            if (a >= b) if reverse else (a <= b):
                result.append(left[first])
                first += 1
            else:
                result.append(right[second])
                second += 1
        result.extend(left[first:])
        result.extend(right[second:])
        return result

    return sort(0, len(values))
