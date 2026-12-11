class Heap:
    """
    Binary Heap implemented from scratch using a Python list.
    Supports both Min-Heap (is_min_heap=True) and Max-Heap (is_min_heap=False).
    """
    def __init__(self, is_min_heap=True, key=None):
        self.data = []
        self.is_min_heap = is_min_heap
        self.key = key if key is not None else (lambda x: x)

    def _compare(self, a, b):
        """Return True if element 'a' has higher heap priority than 'b'."""
        val_a = self.key(a)
        val_b = self.key(b)
        return val_a < val_b if self.is_min_heap else val_a > val_b

    def _parent(self, index):
        return (index - 1) // 2

    def _left_child(self, index):
        return 2 * index + 1

    def _right_child(self, index):
        return 2 * index + 2

    def _swap(self, i, j):
        self.data[i], self.data[j] = self.data[j], self.data[i]

    def _heapify_up(self, index):
        """Restore heap property moving upwards after insertion. Time Complexity: O(log n)"""
        while index > 0:
            parent_idx = self._parent(index)
            if self._compare(self.data[index], self.data[parent_idx]):
                self._swap(index, parent_idx)
                index = parent_idx
            else:
                break

    def _heapify_down(self, index):
        """Restore heap property moving downwards after extraction. Time Complexity: O(log n)"""
        n = len(self.data)
        while True:
            target = index
            left = self._left_child(index)
            right = self._right_child(index)

            if left < n and self._compare(self.data[left], self.data[target]):
                target = left
            if right < n and self._compare(self.data[right], self.data[target]):
                target = right

            if target != index:
                self._swap(index, target)
                index = target
            else:
                break

    def insert(self, item):
        """Insert a new item into the heap. Time Complexity: O(log n)"""
        self.data.append(item)
        self._heapify_up(len(self.data) - 1)

    def extract(self):
        """Remove and return the root item (min or max). Time Complexity: O(log n)"""
        if self.is_empty():
            raise IndexError("Cannot extract from an empty heap.")
        if len(self.data) == 1:
            return self.data.pop()

        root = self.data[0]
        self.data[0] = self.data.pop()
        self._heapify_down(0)
        return root

    def peek(self):
        """Return the root item without removing it. Time Complexity: O(1)"""
        if self.is_empty():
            return None
        return self.data[0]

    def is_empty(self):
        return len(self.data) == 0

    def size(self):
        return len(self.data)

    def __len__(self):
        return len(self.data)


class PriorityQueue:
    """
    Priority Queue built on top of the custom Heap.
    Higher numerical priority value = served first by default (Max-Priority Queue),
    or lowest numerical priority value if reverse=False (Min-Priority Queue).
    """
    def __init__(self, higher_priority_first=True):
        # Store entries as tuples: (priority, counter, item) to break ties in FIFO order
        self._counter = 0
        self._heap = Heap(
            is_min_heap=not higher_priority_first,
            key=lambda entry: (entry[0], -entry[1] if higher_priority_first else entry[1])
        )

    def push(self, item, priority):
        """Add an item with a given priority. Time Complexity: O(log n)"""
        self._heap.insert((priority, self._counter, item))
        self._counter += 1

    def pop(self):
        """Remove and return the highest-priority item. Time Complexity: O(log n)"""
        if self.is_empty():
            raise IndexError("Cannot pop from an empty priority queue.")
        _, _, item = self._heap.extract()
        return item

    def peek(self):
        """Return the highest-priority item without removing it."""
        if self.is_empty():
            return None
        return self._heap.peek()[2]

    def is_empty(self):
        return self._heap.is_empty()

    def size(self):
        return self._heap.size()

    def to_sorted_list(self):
        """Return items ordered by priority without mutating the queue."""
        temp_heap = Heap(is_min_heap=self._heap.is_min_heap, key=self._heap.key)
        temp_heap.data = list(self._heap.data)
        result = []
        while not temp_heap.is_empty():
            result.append(temp_heap.extract()[2])
        return result

    def __len__(self):
        return self.size()
