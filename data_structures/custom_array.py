class CustomArray:
    """Custom fixed-size array that can be resized. Each slot holds a value or None."""

    def __init__(self, capacity: int = 10):
        if capacity <= 0:
            raise ValueError("Capacity must be greater than 0")
        self._capacity = capacity
        self._data = [None] * capacity

    # ---------- Basic info ----------
    @property
    def capacity(self) -> int:
        return self._capacity

    def __len__(self) -> int:
        """Number of occupied slots (not None)."""
        count = 0
        for i in range(self._capacity):
            if self._data[i] is not None:
                count += 1
        return count

    def is_full(self) -> bool:
        return len(self) == self._capacity

    def is_empty(self) -> bool:
        return len(self) == 0

    def _check_index(self, index: int):
        if not 0 <= index < self._capacity:
            raise IndexError(f"Index {index} out of range (capacity={self._capacity})")

    # ---------- Read / write ----------
    def __getitem__(self, index: int):
        self._check_index(index)
        return self._data[index]

    def __setitem__(self, index: int, value):
        self._check_index(index)
        self._data[index] = value

    def __iter__(self):
        for i in range(self._capacity):
            yield self._data[i]

    def __repr__(self):
        return "CustomArray(" + ", ".join(repr(x) for x in self) + ")"

    # ---------- Operations ----------
    def delete_at(self, index: int):
        """Empty a slot (sets it to None without shifting other slots)."""
        self._check_index(index)
        value = self._data[index]
        self._data[index] = None
        return value

    def find_first_empty(self) -> int:
        for i in range(self._capacity):
            if self._data[i] is None:
                return i
        return -1

    def swap(self, i: int, j: int):
        self._check_index(i)
        self._check_index(j)
        self._data[i], self._data[j] = self._data[j], self._data[i]

    def resize(self, new_capacity: int):
        """Grow or shrink the array (shrinking is rejected if items would be lost)."""
        if new_capacity <= 0:
            raise ValueError("Capacity must be greater than 0")
        if new_capacity < self._capacity:
            for i in range(new_capacity, self._capacity):
                if self._data[i] is not None:
                    raise ValueError("Cannot shrink: occupied slots would be lost")
        new_data = [None] * new_capacity
        for i in range(min(self._capacity, new_capacity)):
            new_data[i] = self._data[i]
        self._data = new_data
        self._capacity = new_capacity
