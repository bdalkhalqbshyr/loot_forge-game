class BSTNode:
    def __init__(self, key, value):
        self.key = key
        self.values = [value]
        self.left = None
        self.right = None


class BinarySearchTree:
    """Unbalanced multimap. Search/insert take O(h), where h is tree height."""

    def __init__(self):
        self.root = None
        self._size = 0

    def __len__(self):
        return self._size

    def is_empty(self):
        return self.root is None

    def insert(self, key, value):
        if self.root is None:
            self.root = BSTNode(key, value)
        else:
            node = self.root
            while True:
                if key == node.key:
                    node.values.append(value)
                    break
                elif key < node.key:
                    if node.left is None:
                        node.left = BSTNode(key, value)
                        break
                    node = node.left
                else:
                    if node.right is None:
                        node.right = BSTNode(key, value)
                        break
                    node = node.right
        self._size += 1

    def search(self, key):
        node = self.root
        while node:
            if key == node.key:
                return list(node.values)
            node = node.left if key < node.key else node.right
        return []

    def find_min(self):
        if not self.root:
            return None
        node = self.root
        while node.left:
            node = node.left
        return node.key, list(node.values)

    def find_max(self):
        if not self.root:
            return None
        node = self.root
        while node.right:
            node = node.right
        return node.key, list(node.values)

    def range_search(self, low, high):
        result = []

        def walk(node):
            if not node:
                return
            if low < node.key:
                walk(node.left)
            if low <= node.key <= high:
                result.extend((node.key, v) for v in node.values)
            if node.key < high:
                walk(node.right)

        walk(self.root)
        return result

    def inorder(self):
        result = []

        def walk(node):
            if node:
                walk(node.left)
                result.extend((node.key, v) for v in node.values)
                walk(node.right)

        walk(self.root)
        return result

    def inorder_desc(self):
        return list(reversed(self.inorder()))

    def remove(self, key, value):
        removed = [False]

        def _remove(node, key):
            if node is None:
                return None
            if key < node.key:
                node.left = _remove(node.left, key)
            elif key > node.key:
                node.right = _remove(node.right, key)
            else:
                if value not in node.values:
                    return node
                node.values.remove(value)
                removed[0] = True
                if node.values:
                    return node
                if node.left is None:
                    return node.right
                if node.right is None:
                    return node.left
                successor = node.right
                while successor.left:
                    successor = successor.left
                node.key, node.values = successor.key, successor.values
                node.right = self._delete_node(node.right, successor.key)
            return node

        self.root = _remove(self.root, key)
        if removed[0]:
            self._size -= 1
        return removed[0]

    def _delete_node(self, node, key):
        if node is None:
            return None
        if key < node.key:
            node.left = self._delete_node(node.left, key)
        elif key > node.key:
            node.right = self._delete_node(node.right, key)
        else:
            if node.left is None:
                return node.right
            if node.right is None:
                return node.left
            s = node.right
            while s.left:
                s = s.left
            node.key, node.values = s.key, s.values
            node.right = self._delete_node(node.right, s.key)
        return node
