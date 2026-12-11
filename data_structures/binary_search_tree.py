"""Unbalanced binary search tree with buckets for duplicate keys."""

from data_structures.stack import Stack


class BSTNode:
    def __init__(self, key, value):
        self.key = key
        self.values = [value]
        self.left = None
        self.right = None


class BinarySearchTree:
    """An ordered multimap. A key lookup uses O(h) time for tree height h."""

    def __init__(self):
        self.root = None
        self._size = 0

    def __len__(self):
        return self._size

    def is_empty(self):
        return self.root is None

    def _locate(self, key):
        parent, node = None, self.root
        while node is not None and key != node.key:
            parent = node
            node = node.left if key < node.key else node.right
        return parent, node

    def _attach(self, parent, key, node):
        if parent is None:
            self.root = node
        elif key < parent.key:
            parent.left = node
        else:
            parent.right = node

    def insert(self, key, value):
        parent, node = self._locate(key)
        if node is None:
            self._attach(parent, key, BSTNode(key, value))
        else:
            node.values.append(value)
        self._size += 1

    def search(self, key):
        _, node = self._locate(key)
        return list(node.values) if node is not None else []

    def find_min(self):
        node = self.root
        if node is None:
            return None
        while node.left is not None:
            node = node.left
        return node.key, list(node.values)

    def find_max(self):
        node = self.root
        if node is None:
            return None
        while node.right is not None:
            node = node.right
        return node.key, list(node.values)

    def _ascending(self, low=None, high=None):
        pending = Stack()
        node = self.root
        while node is not None or pending:
            while node is not None:
                if low is not None and node.key < low:
                    node = node.right
                else:
                    pending.push(node)
                    node = node.left
            if not pending:
                break
            node = pending.pop()
            if high is not None and node.key > high:
                break
            for value in node.values:
                yield node.key, value
            node = node.right

    def range_search(self, low, high):
        """Return the matching entries in O(h + k) time for k results."""
        return list(self._ascending(low, high))

    def inorder(self):
        """Return all entries in ascending order in O(n) time."""
        return list(self._ascending())

    def inorder_desc(self):
        return list(reversed(self.inorder()))

    def remove(self, key, value):
        """Remove one entry in O(h + b) time for bucket size b."""
        parent, node = self._locate(key)
        if node is None or value not in node.values:
            return False
        node.values.remove(value)
        self._size -= 1
        if node.values:
            return True
        if node.left is None or node.right is None:
            self._attach(parent, key, node.left if node.left is not None else node.right)
            return True
        successor_parent, successor = node, node.right
        while successor.left is not None:
            successor_parent, successor = successor, successor.left
        self._attach(successor_parent, successor.key, successor.right)
        node.key, node.values = successor.key, successor.values
        return True
