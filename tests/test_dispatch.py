import io
from pathlib import Path
import subprocess
import sys, os
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.cli import CommandInterface, run_commands


ROOT = Path(__file__).resolve().parents[1]
REFERENCE_INPUT = ROOT / "examples" / "reference.txt"


class DispatchTests(unittest.TestCase):
    def setUp(self):
        self.engine = CommandInterface()

    def setup_commands(self, *commands):
        for command in commands:
            with self.subTest(command=command):
                self.assertIn("OK", self.engine.run(command))

    def test_reference_scenario_as_a_command_file(self):
        result = subprocess.run(
            [sys.executable, "-m", "src.cli", str(REFERENCE_INPUT)],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual(result.stderr, "")
        self.assertEqual(result.stdout.splitlines()[-4:], [
            "15: OK assigned E1 to V1 | ROUTE: A -> B -> C -> D | cost 7",
            "16: OK completed E1 | V1 available at D",
            "17: VEHICLES: V1:available@D both",
            "18: REQUESTS: R1:pending routine to C package=P1, "
            "E1:completed emergency to D urgency=5 vehicle=V1",
        ])

    def test_same_input_has_same_output(self):
        commands = REFERENCE_INPUT.read_text(encoding="utf-8").splitlines()
        commands += ["SHOW_LOG", "COMPLETE E1", "SHOW_LOG"]
        first = io.StringIO()
        second = io.StringIO()
        run_commands(commands, first)
        run_commands(commands, second)
        self.assertEqual(first.getvalue(), second.getvalue())

    def test_vehicle_selection_uses_cost_id_capability_and_availability(self):
        self.setup_commands(
            "ADD_VERTEX A", "ADD_VERTEX B", "ADD_VERTEX D",
            "ADD_EDGE A D 8", "ADD_EDGE B D 3",
            "ADD_VEHICLE V00 D routine", "ADD_VEHICLE V0 A both",
            "ADD_VEHICLE V2 B emergency", "ADD_VEHICLE V1 B both",
            "ADD_EMERGENCY E1 D 5", "ADD_EMERGENCY E2 D 5",
            "ADD_EMERGENCY E3 D 5",
        )
        self.assertIn("assigned E1 to V1 | ROUTE: B -> D | cost 3", self.engine.run("DISPATCH"))
        self.assertIn("assigned E2 to V2", self.engine.run("DISPATCH"))
        self.assertIn("assigned E3 to V0 | ROUTE: A -> D | cost 8", self.engine.run("DISPATCH"))

    def test_emergency_priority_does_not_interrupt_a_busy_vehicle(self):
        self.setup_commands(
            "ADD_VERTEX A", "ADD_VEHICLE V1 A both", "ADD_PACKAGE P1 A",
            "ADD_ROUTINE R1 A P1", "DISPATCH",
            "ADD_EMERGENCY E1 A 2", "ADD_EMERGENCY E2 A 5", "ADD_EMERGENCY E3 A 5",
        )
        self.assertIn("No assignment possible", self.engine.run("DISPATCH"))
        self.assertIn("R1:assigned", self.engine.run("SHOW_REQUESTS"))
        self.setup_commands("COMPLETE R1")
        for request in ("E2", "E3", "E1"):
            self.assertIn(f"assigned {request} to V1", self.engine.run("DISPATCH"))
            self.setup_commands(f"COMPLETE {request}")

    def test_unreachable_emergencies_keep_their_order_and_allow_routine_work(self):
        self.setup_commands(
            "ADD_VERTEX A", "ADD_VERTEX Z", "ADD_VEHICLE V1 A both",
            "ADD_PACKAGE P1 A", "ADD_ROUTINE R1 A P1",
            "ADD_EMERGENCY E1 Z 5", "ADD_EMERGENCY E2 Z 5", "ADD_EMERGENCY E3 A 1",
        )
        self.assertIn("Z unreachable from A", self.engine.run("ROUTE A Z"))
        self.assertIn("assigned E3 to V1", self.engine.run("DISPATCH"))
        self.setup_commands("COMPLETE E3")
        self.assertIn("assigned R1 to V1", self.engine.run("DISPATCH"))
        self.assertIn("E1:pending", self.engine.run("SHOW_REQUESTS"))
        self.setup_commands("ADD_VEHICLE V2 Z emergency")
        self.assertIn("assigned E1 to V2", self.engine.run("DISPATCH"))
        self.setup_commands("COMPLETE E1")
        self.assertIn("assigned E2 to V2", self.engine.run("DISPATCH"))

    def test_unreachable_routine_keeps_its_place(self):
        self.setup_commands(
            "ADD_VERTEX A", "ADD_VERTEX Z", "ADD_VEHICLE V1 A routine",
            "ADD_PACKAGE P1 Z", "ADD_PACKAGE P2 A",
            "ADD_ROUTINE R1 Z P1", "ADD_ROUTINE R2 Z P1",
            "ADD_ROUTINE R3 A P2", "ADD_ROUTINE R4 A P2",
        )
        self.assertIn("assigned R3 to V1", self.engine.run("DISPATCH"))
        self.setup_commands("ADD_VEHICLE V2 Z routine")
        self.assertIn("assigned R1 to V2", self.engine.run("DISPATCH"))
        self.setup_commands("COMPLETE R1", "COMPLETE R3")
        self.assertIn("assigned R2 to V2", self.engine.run("DISPATCH"))
        self.assertIn("assigned R4 to V1", self.engine.run("DISPATCH"))

    def test_cancellation_removes_requests_from_both_queues(self):
        self.setup_commands(
            "ADD_VERTEX A", "ADD_VEHICLE V1 A both", "ADD_PACKAGE P1 A",
            "ADD_ROUTINE R1 A P1", "ADD_ROUTINE R2 A P1", "ADD_ROUTINE R3 A P1",
            "ADD_EMERGENCY E1 A 1", "ADD_EMERGENCY E2 A 5", "ADD_EMERGENCY E3 A 2",
            "CANCEL R2", "CANCEL E2",
        )
        for request in ("E3", "E1", "R1", "R3"):
            self.assertIn(f"assigned {request} to V1", self.engine.run("DISPATCH"))
            self.setup_commands(f"COMPLETE {request}")
        self.assertIn("No assignment possible", self.engine.run("DISPATCH"))
        self.assertIn("E2:cancelled", self.engine.run("SHOW_REQUESTS"))
        self.assertIn("R2:cancelled", self.engine.run("SHOW_REQUESTS"))

    def test_state_and_deletion_guards(self):
        self.setup_commands(
            "ADD_VERTEX A", "ADD_VERTEX B", "ADD_EDGE A B 2",
            "ADD_VEHICLE V1 A both", "ADD_PACKAGE P1 B", "ADD_ROUTINE R1 B P1",
        )
        self.assertIn("ERROR", self.engine.run("COMPLETE R1"))
        self.assertIn("ERROR", self.engine.run("DELETE_PACKAGE P1"))
        self.assertIn("assigned R1 to V1", self.engine.run("DISPATCH"))
        self.assertIn("ERROR", self.engine.run("CANCEL R1"))
        self.assertIn("ERROR", self.engine.run("DELETE_VEHICLE V1"))
        self.assertIn("ERROR", self.engine.run("DELETE_PACKAGE P1"))
        self.assertIn("V1:busy@A", self.engine.run("SHOW_VEHICLES"))
        self.assertIn("V1 available at B", self.engine.run("COMPLETE R1"))
        self.assertIn("ERROR", self.engine.run("COMPLETE R1"))
        self.assertIn("ERROR", self.engine.run("CANCEL R1"))
        self.setup_commands("DELETE_VEHICLE V1", "DELETE_PACKAGE P1")
        self.assertIn("R1:completed", self.engine.run("SHOW_REQUESTS"))

    def test_input_errors_do_not_alter_the_map_or_sequence(self):
        self.setup_commands("ADD_VERTEX A", "ADD_VERTEX B", "ADD_VEHICLE V1 A both")
        for command in (
            "ADD_VERTEX A", "ADD_VERTEX bad/id", "ADD_EDGE A B",
            "ADD_EDGE A B -1", "ADD_EDGE A B junk", "ADD_EDGE A B 1_0", "ADD_EDGE A Z 1",
            "ADD_PACKAGE P0 Z", "ADD_VEHICLE V1 B both", "ADD_VEHICLE V2 A flying",
            "ADD_EMERGENCY E1 B 6", "ADD_EMERGENCY E2 Z 5", "UNKNOWN",
        ):
            with self.subTest(command=command):
                self.assertIn("ERROR", self.engine.run(command))
        self.assertIn("B unreachable from A", self.engine.run("ROUTE A B"))
        self.assertEqual(self.engine.seq, 0)
        self.setup_commands("ADD_EDGE A B 1", "ADD_PACKAGE P1 B", "ADD_EMERGENCY E1 B 5")
        self.assertIn("Duplicate request ID", self.engine.run("ADD_ROUTINE E1 B P1"))
        self.assertIn("Campus map is locked", self.engine.run("ADD_VERTEX C"))
        self.assertEqual(self.engine.seq, 1)

    def test_explicit_map_lock_and_empty_dispatch(self):
        self.assertIn("No assignment possible", self.engine.run("DISPATCH"))
        self.setup_commands("ADD_VERTEX A", "ADD_VERTEX B", "LOCK_MAP")
        self.assertIn("Campus map is locked", self.engine.run("ADD_EDGE A B 1"))
        self.assertIn("B unreachable from A", self.engine.run("ROUTE A B"))

    def test_manual_assignment_uses_the_pending_queue_and_real_routes(self):
        self.setup_commands(
            "ADD_VERTEX A", "ADD_VERTEX Z",
            "ADD_VEHICLE V1 A both", "ADD_VEHICLE V2 Z routine",
            "ADD_EMERGENCY E1 Z 1", "ADD_EMERGENCY E2 A 5",
        )
        self.assertIn("cannot reach", self.engine.run("ASSIGN E1 V1"))
        self.assertIn("cannot do emergency", self.engine.run("ASSIGN E1 V2"))
        self.assertIn("assigned E2 to V1", self.engine.run("ASSIGN E2 V1"))
        self.setup_commands("COMPLETE E2")
        self.assertIn("No assignment possible", self.engine.run("DISPATCH"))
        self.assertIn("E1:pending", self.engine.run("SHOW_REQUESTS"))

    def test_empty_operations_and_audit_event_order(self):
        self.assertIsNone(self.engine.run("   "))
        self.assertEqual(self.engine.run("DISPATCH"), "1: No assignment possible")
        self.assertIn("REQUESTS: none", self.engine.run("SHOW_REQUESTS"))
        self.assertIn("VEHICLES: none", self.engine.run("SHOW_VEHICLES"))
        self.assertIn("ERROR", self.engine.run("CANCEL missing"))
        self.assertEqual(self.engine.run("SHOW_LOG").splitlines(), [
            "LOG:",
            "Event 1: DISPATCH | No assignment possible",
            "Event 2: SHOW_REQUESTS | REQUESTS: none",
            "Event 3: SHOW_VEHICLES | VEHICLES: none",
            "Event 4: CANCEL missing | ERROR: Unknown request",
            "Event 5: SHOW_LOG",
        ])
        self.assertIn("Event 1: DISPATCH | No assignment possible", self.engine.run("SHOW_LOG"))
        self.assertEqual(self.engine.audit.head.event_number, 1)
        self.assertEqual(self.engine.audit.tail.event_number, 6)

    def test_audit_records_cancellation_dispatch_and_completion(self):
        self.setup_commands(
            "ADD_VERTEX A", "ADD_VEHICLE V1 A both", "ADD_PACKAGE P1 A",
            "ADD_ROUTINE R1 A P1", "CANCEL R1", "ADD_EMERGENCY E1 A 1",
            "DISPATCH", "COMPLETE E1", "DELETE_PACKAGE P1",
        )
        log = self.engine.run("SHOW_LOG")
        self.assertIn("Event 5: CANCEL R1 | OK cancelled R1", log)
        self.assertIn("Event 7: DISPATCH | OK assigned E1 to V1", log)
        self.assertIn("Event 8: COMPLETE E1 | OK completed E1", log)