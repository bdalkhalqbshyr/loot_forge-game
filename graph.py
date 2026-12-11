"""
data_structures/graph.py

في الـ Crafting System:
    Vertex = Item (خامة أو منتج)
    Edge   = ingredient -> product
    Weight = الكمية المطلوبة من الخامة
"""


class Graph:
    def __init__(self):
        self._adj = {}   # vertex -> list of [neighbor, weight]  (الخارج)
        self._rev = {}   # vertex -> list of [neighbor, weight]  (الداخل)

    # ---------- Vertices ----------
    def add_vertex(self, v):
        if v not in self._adj:
            self._adj[v] = []
            self._rev[v] = []

    def has_vertex(self, v):
        return v in self._adj

    def vertices(self):
        return list(self._adj.keys())

    def __len__(self):
        return len(self._adj)

    # ---------- Edges ----------
    def add_edge(self, u, v, weight=1):
        """u -> v  (u خامة، v منتج)"""
        self.add_vertex(u)
        self.add_vertex(v)
        if self.has_edge(u, v):
            self.remove_edge(u, v)
        self._adj[u].append([v, weight])
        self._rev[v].append([u, weight])

    def remove_edge(self, u, v):
        if u in self._adj:
            self._adj[u] = [e for e in self._adj[u] if e[0] != v]
        if v in self._rev:
            self._rev[v] = [e for e in self._rev[v] if e[0] != u]

    def has_edge(self, u, v):
        return u in self._adj and any(e[0] == v for e in self._adj[u])

    def get_weight(self, u, v):
        for n, w in self._adj.get(u, []):
            if n == v:
                return w
        return None

    def neighbors(self, v):
        """المنتجات اللي بتدخل فيها الخامة v."""
        return [(n, w) for n, w in self._adj.get(v, [])]

    def predecessors(self, v):
        """الخامات المطلوبة لعمل v."""
        return [(n, w) for n, w in self._rev.get(v, [])]

    # ---------- Traversals ----------
    def bfs(self, start):
        if start not in self._adj:
            return []
        visited, order, queue, head = {start}, [], [start], 0
        while head < len(queue):
            cur = queue[head]
            head += 1
            order.append(cur)
            for n, _ in self._adj[cur]:
                if n not in visited:
                    visited.add(n)
                    queue.append(n)
        return order

    def dfs(self, start):
        if start not in self._adj:
            return []
        visited, order, stack = set(), [], [start]
        while stack:
            cur = stack.pop()
            if cur in visited:
                continue
            visited.add(cur)
            order.append(cur)
            for n, _ in reversed(self._adj[cur]):
                if n not in visited:
                    stack.append(n)
        return order

    def ancestors(self, v):
        """كل الخامات (مباشرة وغير مباشرة) اللي v معتمد عليها."""
        if v not in self._rev:
            return []
        visited, stack, result = set(), [v], []
        while stack:
            cur = stack.pop()
            for n, _ in self._rev[cur]:
                if n not in visited:
                    visited.add(n)
                    result.append(n)
                    stack.append(n)
        return result

    # ---------- Topological sort / cycle ----------
    def topological_sort(self, subset=None):
        """
        Kahn's algorithm. بترجع ترتيب التصنيع (الخامات الأول).
        لو فيه Cycle بترجع None.
        subset: مجموعة رؤوس نشتغل عليها بس (اختياري).
        """
        nodes = set(subset) if subset is not None else set(self._adj)
        indeg = {v: 0 for v in nodes}
        for v in nodes:
            for n, _ in self._adj[v]:
                if n in nodes:
                    indeg[n] += 1
        queue = [v for v in nodes if indeg[v] == 0]
        head, order = 0, []
        while head < len(queue):
            cur = queue[head]
            head += 1
            order.append(cur)
            for n, _ in self._adj[cur]:
                if n in nodes:
                    indeg[n] -= 1
                    if indeg[n] == 0:
                        queue.append(n)
        return order if len(order) == len(nodes) else None

    def has_cycle(self):
        return self.topological_sort() is None

    def __repr__(self):
        lines = [f"{u} -> {[(n, w) for n, w in e]}" for u, e in self._adj.items()]
        return "Graph(\n  " + "\n  ".join(lines) + "\n)"
