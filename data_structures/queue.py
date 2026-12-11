class Node:
    """Node representing a single element in the Queue."""
    def __init__(self, data):
        self.data = data
        self.next = None


class Queue:
    """
    Standard FIFO (First-In, First-Out) Queue implemented from scratch using a Linked List.
    Used for pending market orders, crafting tasks, and waiting quests.
    """
    def __init__(self):
        self.front_node = None
        self.rear_node = None
        self._size = 0

    def enqueue(self, item):
        """Add an element to the back of the queue. Time Complexity: O(1)"""
        new_node = Node(item)
        if self.is_empty():
            self.front_node = self.rear_node = new_node
        else:
            self.rear_node.next = new_node
            self.rear_node = new_node
        self._size += 1

    def dequeue(self):
        """Remove and return the front element of the queue. Time Complexity: O(1)"""
        if self.is_empty():
            raise IndexError("Cannot dequeue from an empty queue.")
        removed_data = self.front_node.data
        self.front_node = self.front_node.next
        if self.front_node is None:
            self.rear_node = None
        self._size -= 1
        return removed_data

    def peek(self):
        """Return the front element without removing it. Time Complexity: O(1)"""
        if self.is_empty():
            return None
        return self.front_node.data

    def is_empty(self):
        """Check if the queue is empty."""
        return self._size == 0

    def size(self):
        """Return the number of elements in the queue."""
        return self._size

    def to_list(self):
        """Return all elements in order from front to rear (for display/UI)."""
        elements = []
        current = self.front_node
        while current:
            elements.append(current.data)
            current = current.next
        return elements

    def __len__(self):
        return self._size

    def __repr__(self):
        return f"Queue({self.to_list()})"
