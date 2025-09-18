from typing import Dict, List, Tuple, Any

class Graph:
    def __init__(self):
        self.adj: Dict[Any, List[Tuple[Any, float]]] = {}

    def add_node(self, node):
        if node not in self.adj:
            self.adj[node] = []

    def add_edge(self, u, v, weight: float, undirected: bool = True):
        self.add_node(u); self.add_node(v)
        self.adj[u].append((v, weight))
        if undirected:
            self.adj[v].append((u, weight))

    def get_nodes(self):
        return list(self.adj.keys())

    def get_neighbors(self, node):
        return self.adj[node]
