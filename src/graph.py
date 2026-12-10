# will be replaced by our implemented heap later
import heapq
from typing import Dict, List, Optional, Tuple

class GraphError:
    pass

class Graph:
    def __init__(self,directed: bool = False):
        self.directed = directed
        self._adj: Dict[str, List[Tuple[str, int]]] = {}
        # self._adj non-empty example 
        #{ "A": [("B", 2), ("C", 8)],
        #"B": [("A", 2), ("C", 3), ("D", 7)],
        #"C": [("B", 3), ("A", 8), ("D", 2)] }
    def add_vertex(self, vertex_id: str) -> None:
        if not vertex_id or not isinstance(vertex_id, str):
            raise ValueError("Invalid Vertex ID")
        if vertex_id in self._adj:
            raise ValueError("That Vertex already exists")
        else:
            self._adj[vertex_id] = []

    def add_edge(self, source: str, target: str, weight: int) -> None:
        if not isinstance(weight, int) or isinstance(weight, bool) or weight < 0:
            raise GraphError(f"Edge weight must be a non-negative integer, got: {weight}")
        if source not in self._adj:
            raise GraphError(f"Source vertex '{source}' does not exist.")
        if target not in self._adj:
            raise GraphError(f"Target vertex '{target}' does not exist.")

        self._adj[source].append((target, weight))
        if not self.directed:
            self._adj[target].append((source, weight))

    def has_vertex(self, vertex_id: str) -> bool:
        return vertex_id in self._adj

    def get_neighbors(self, vertex_id: str) -> List[Tuple[str, int]]:
        if vertex_id not in self._adj:
            raise GraphError(f"Vertex '{vertex_id}' does not exist.")
        return list(self._adj[vertex_id])
    
    def shortest_path(self, start: str, goal: str):
        pass

