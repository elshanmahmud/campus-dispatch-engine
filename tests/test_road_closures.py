import os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import io
from pathlib import Path
import unittest

from src.cli import CommandInterface, run_commands


EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "road_closures.txt"


class RoadClosureTests(unittest.TestCase):
    def setUp(self):
        self.engine = CommandInterface()

    def run_setup(self, *commands):
        for command in commands:
            with self.subTest(command=command):
                self.assertIn("OK", self.engine.run(command))

    def test_demo_changes_the_route_blocks_both_directions_and_reopens(self):
        output = io.StringIO()
        with EXAMPLE.open(encoding="utf-8") as commands:
            run_commands(commands, output)
        self.assertEqual(
            [line for line in output.getvalue().splitlines() if ": ROUTE:" in line],
            [
                "8: ROUTE: A -> B -> C | cost 4",
                "10: ROUTE: A -> C | cost 9",
                "12: ROUTE: C unreachable from A",
                "13: ROUTE: A unreachable from C",
                "15: ROUTE: C -> B -> A | cost 4",
            ],
        )

    def test_dispatch_recalculates_after_closure_and_reopening(self):
        self.run_setup(
            "ADD_VERTEX A", "ADD_VERTEX B", "ADD_VERTEX C",
            "ADD_EDGE A C 1", "ADD_EDGE B C 4",
            "ADD_VEHICLE V1 A emergency", "ADD_VEHICLE V2 B emergency",
            "ADD_EMERGENCY E1 C 5", "CLOSE_EDGE A C",
        )
        self.assertIn("assigned E1 to V2 | ROUTE: B -> C | cost 4", self.engine.run("DISPATCH"))
        self.run_setup("COMPLETE E1", "DELETE_VEHICLE V2", "ADD_EMERGENCY E2 C 4")
        self.assertIn("No assignment possible", self.engine.run("DISPATCH"))
        self.assertIn("E2:pending", self.engine.run("SHOW_REQUESTS"))
        self.run_setup("REOPEN_EDGE C A")
        self.assertIn("assigned E2 to V1 | ROUTE: A -> C | cost 1", self.engine.run("DISPATCH"))

    def test_road_commands_validate_edges_and_preserve_active_assignments(self):
        self.run_setup(
            "ADD_VERTEX A", "ADD_VERTEX B", "ADD_VERTEX Z", "ADD_EDGE A B 2",
            "ADD_VEHICLE V1 A both", "ADD_EMERGENCY E1 B 3", "DISPATCH",
        )
        self.assertIn("does not exist", self.engine.run("CLOSE_EDGE A Z"))
        self.assertIn("does not exist", self.engine.run("REOPEN_EDGE Q B"))
        self.assertIn("Invalid vertex ID", self.engine.run("CLOSE_EDGE A bad/id"))
        self.run_setup("CLOSE_EDGE A B")
        self.assertIn("B unreachable from A", self.engine.run("ROUTE A B"))
        self.assertIn("E1:assigned", self.engine.run("SHOW_REQUESTS"))
        self.assertIn("V1 available at B", self.engine.run("COMPLETE E1"))
        self.assertIn("CLOSE_EDGE A B | OK closed road A to B", self.engine.run("SHOW_LOG"))