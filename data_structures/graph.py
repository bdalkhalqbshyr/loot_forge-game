"""Directed weighted graph with forward and reverse adjacency."""

from data_structures.hash_table import HashTable
from data_structures.linked_list import LinkedList
from data_structures.queue import Queue
from data_structures.stack import Stack


class Graph:
    """Traverse in O(V + E) expected time using custom hash, queue and stack structures."""

    def __init__(self):
        self._adj = HashTable()
        self._reverse = HashTable()
        self._vertices = LinkedList()

    def add_vertex(self, vertex):
        if vertex not in self._adj:
            self._adj.insert(vertex, LinkedList())
            self._reverse.insert(vertex, LinkedList())
            self._vertices.prepend(vertex)

    def has_vertex(self, vertex):
        return vertex in self._adj

    def vertices(self):
        return list(reversed(list(self._vertices.iter())))

    def __len__(self):
        return len(self._adj)

    def add_edge(self, source, target, weight=1):
        """Insert or update a directed edge in O(out-degree + in-degree)."""
        self.add_vertex(source)
        self.add_vertex(target)
        self.remove_edge(source, target)
        self._adj.search(source).prepend((target, weight))
        self._reverse.search(target).prepend((source, weight))

    def remove_edge(self, source, target):
        for table, vertex, neighbor in (
            (self._adj, source, target), (self._reverse, target, source)
        ):
            bucket = table.search(vertex)
            if bucket is not None:
                for edge in bucket.iter():
                    if edge[0] == neighbor:
                        bucket.delete_by_value(edge)
                        break

    @staticmethod
    def _edges(table, vertex):
        bucket = table.search(vertex)
        return list(reversed(list(bucket.iter()))) if bucket is not None else []

    def neighbors(self, vertex):
        return self._edges(self._adj, vertex)

    def predecessors(self, vertex):
        return self._edges(self._reverse, vertex)

    def get_weight(self, source, target):
        return next((weight for neighbor, weight in self.neighbors(source) if neighbor == target), None)

    def has_edge(self, source, target):
        return any(neighbor == target for neighbor, _ in self.neighbors(source))

    def bfs(self, start, reverse=False):
        if not self.has_vertex(start):
            return []
        edges = self.predecessors if reverse else self.neighbors
        visited = HashTable()
        pending = Queue()
        visited.insert(start, True)
        pending.enqueue(start)
        order = []
        while pending:
            vertex = pending.dequeue()
            order.append(vertex)
            for neighbor, _ in edges(vertex):
                if neighbor not in visited:
                    visited.insert(neighbor, True)
                    pending.enqueue(neighbor)
        return order

    def dfs(self, start, reverse=False):
        if not self.has_vertex(start):
            return []
        edges = self.predecessors if reverse else self.neighbors
        visited = HashTable()
        pending = Stack()
        pending.push(start)
        order = []
        while pending:
            vertex = pending.pop()
            if vertex in visited:
                continue
            visited.insert(vertex, True)
            order.append(vertex)
            for neighbor, _ in reversed(edges(vertex)):
                if neighbor not in visited:
                    pending.push(neighbor)
        return order

    def ancestors(self, vertex):
        return self.dfs(vertex, reverse=True)[1:]

    def topological_sort(self, subset=None):
        """Kahn's algorithm. Return None if the selected subgraph is cyclic."""
        selected = set(self.vertices() if subset is None else subset)
        vertices = [vertex for vertex in self.vertices() if vertex in selected]
        degrees = HashTable()
        pending = Queue()
        for vertex in vertices:
            degree = sum(source in selected for source, _ in self.predecessors(vertex))
            degrees.insert(vertex, degree)
            if degree == 0:
                pending.enqueue(vertex)
        order = []
        while pending:
            vertex = pending.dequeue()
            order.append(vertex)
            for target, _ in self.neighbors(vertex):
                if target in selected:
                    degree = degrees.search(target) - 1
                    degrees.insert(target, degree)
                    if degree == 0:
                        pending.enqueue(target)
        return order if len(order) == len(vertices) else None

    def has_cycle(self):
        return self.topological_sort() is None
