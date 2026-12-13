from src.min_heap import MinHeap
from typing import Dict, List, Optional, Set, Tuple

class GraphError(Exception):
    ...
class Graph:
    def __init__(self, directed: bool = False):
        self.directed = directed
        self._adj: Dict[str, List[Tuple[str, int]]] = {}
        self._closed_edges: Set[Tuple[str, str]] = set()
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
    
    def _has_edge(self, source: str, target: str) -> bool:
        if source not in self._adj or target not in self._adj:
            return False
        return any(neighbor == target for neighbor, _ in self._adj[source])

    def _is_edge_blocked(self, source: str, target: str) -> bool:
        return (source, target) in self._closed_edges

    def close_edge(self, source: str, target: str) -> None:
        if source not in self._adj:
            raise GraphError(f"Source vertex '{source}' does not exist.")
        if target not in self._adj:
            raise GraphError(f"Target vertex '{target}' does not exist.")
        if not self._has_edge(source, target):
            raise GraphError(f"Edge '{source} -> {target}' does not exist.")

        self._closed_edges.add((source, target))
        if not self.directed and self._has_edge(target, source):
            self._closed_edges.add((target, source))

    def reopen_edge(self, source: str, target: str) -> None:
        if source not in self._adj:
            raise GraphError(f"Source vertex '{source}' does not exist.")
        if target not in self._adj:
            raise GraphError(f"Target vertex '{target}' does not exist.")
        if not self._has_edge(source, target):
            raise GraphError(f"Edge '{source} -> {target}' does not exist.")

        self._closed_edges.discard((source, target))
        if not self.directed:
            self._closed_edges.discard((target, source))

    def is_edge_closed(self, source: str, target: str) -> bool:
        if not self._has_edge(source, target):
            raise GraphError(f"Edge '{source} -> {target}' does not exist.")
        return (source, target) in self._closed_edges

    def shortest_path(self, start: str, goal: str):
        if start not in self._adj:
            raise GraphError(f"Start vertex '{start}' does not exist.")
        if goal not in self._adj:
            raise GraphError(f"Goal vertex '{goal}' does not exist.")

        if start == goal:
            return ([start], 0)

        dist: Dict[str, int] = {v: float("inf") for v in self._adj}
        parent: Dict[str, Optional[str]] = {v: None for v in self._adj}
        dist[start] = 0

        pq = MinHeap()
        pq.push((0, start))

        while not pq.is_empty():
            current_dist, current_vertex = pq.pop()

            if current_vertex == goal:
                break

            if current_dist > dist[current_vertex]:
                continue

            for neighbor, weight in self._adj[current_vertex]:
                if self._is_edge_blocked(current_vertex, neighbor):
                    continue
                new_dist = current_dist + weight
                if new_dist < dist[neighbor]:
                    dist[neighbor] = new_dist
                    parent[neighbor] = current_vertex
                    pq.push((new_dist, neighbor))

        if dist[goal] == float("inf"):
            return None

        path: List[str] = []
        curr: Optional[str] = goal
        while curr is not None:
            path.append(curr)
            curr = parent[curr]
        path.reverse()

        return (path, dist[goal])

