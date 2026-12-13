import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.graph import Graph, GraphError


def run_tests() -> None:
    g = Graph(directed=False)
    for v in ["A", "B", "C", "D"]:
        g.add_vertex(v)

    g.add_edge("A", "B", 2)
    g.add_edge("B", "C", 3)
    g.add_edge("A", "C", 8)
    g.add_edge("C", "D", 2)
    g.add_edge("B", "D", 7)

    # Vertices and neighbors
    assert g.has_vertex("A") is True
    assert g.has_vertex("Z") is False
    assert ("B", 2) in g.get_neighbors("A")

    # Shortest path from A to D 
    assert g.shortest_path("A", "D") == (["A", "B", "C", "D"], 7)

    # Same start and goal 
    assert g.shortest_path("B", "B") == (["B"], 0)

    # Unreachable destination 
    g.add_vertex("Isolated")
    assert g.shortest_path("A", "Isolated") is None

    # Negative weight 
    try:
        g.add_edge("A", "B", -1)
        assert False, "Expected GraphError for negative weight"
    except GraphError:
        pass

    try:
        g.shortest_path("A", "Missing")
        assert False, "Expected GraphError for unknown vertex"
    except GraphError:
        pass

    print("All graph tests passed!")

run_tests()
