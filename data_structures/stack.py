class _Node:
    __slots__ = ("value", "next")

    def __init__(self, value, next_node=None):
        self.value = value
        self.next = next_node


class Stack:
    def __init__(self, max_size=None):
        if max_size is not None:
            if isinstance(max_size, bool) or not isinstance(max_size, int):
                raise TypeError("max_size must be an int or None.")
            if max_size <= 0:
                raise ValueError("max_size must be positive.")
        self._top = None
        self._size = 0
        self._max_size = max_size

    def is_empty(self):
        return self._top is None

    def is_full(self):
        return self._max_size is not None and self._size >= self._max_size

    def push(self, item):
        if self.is_full():
            raise OverflowError(f"Cannot push to a full stack (max_size={self._max_size}).")
        self._top = _Node(item, self._top)
        self._size += 1

    def pop(self):
        if self.is_empty():
            raise IndexError("Cannot pop from an empty stack.")
        node = self._top
        self._top = node.next
        self._size -= 1
        return node.value

    def peek(self):
        if self.is_empty():
            raise IndexError("Cannot peek at an empty stack.")
        return self._top.value

    def clear(self):
        current = self._top
        self._top = None
        self._size = 0
        while current is not None:
            nxt = current.next
            current.next = None
            current = nxt

    def size(self):
        return self._size

    def to_list(self):
        return list(self)

    def __iter__(self):
        current = self._top
        while current is not None:
            yield current.value
            current = current.next

    def __len__(self):
        return self._size

    def __bool__(self):
        return self._top is not None

    def __repr__(self):
        return f"Stack({self.to_list()!r})"