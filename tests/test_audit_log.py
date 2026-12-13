import os, sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import unittest
from src.audit_log import AuditLog

class TestAuditLog(unittest.TestCase):

    def setUp(self):
        self.log = AuditLog()

    def test_empty_audit_log(self):
        self.assertIsNone(self.log.head)
        self.assertIsNone(self.log.tail)
        self.assertEqual(self.log.event_counter, 0)

    def test_append_first_event(self):
        event_number = self.log.append(
            "Emergency E1 dispatched to vehicle V1"
        )
        self.assertEqual(event_number, 1)
        self.assertEqual(self.log.head.event_number, 1)
        self.assertEqual(
            self.log.head.description,
            "Emergency E1 dispatched to vehicle V1"
        )
        self.assertEqual(self.log.head, self.log.tail)

    def test_append_multiple_events(self):
        self.log.append("Emergency E1 dispatched to vehicle V1")
        self.log.append("Emergency E1 completed")
        self.assertEqual(self.log.head.event_number, 1)
        self.assertEqual(self.log.tail.event_number, 2)
        self.assertEqual(
            self.log.tail.description,
            "Emergency E1 completed"
        )

    def test_event_numbers_increase(self):
        first = self.log.append("Emergency E1 received")
        second = self.log.append("Emergency E1 dispatched")
        third = self.log.append("Emergency E1 completed")

        self.assertEqual(first, 1)
        self.assertEqual(second, 2)
        self.assertEqual(third, 3)

    def test_forward_links(self):
        self.log.append("Emergency E1 received")
        self.log.append("Emergency E1 dispatched")
        self.log.append("Emergency E1 completed")
        first = self.log.head
        second = first.next
        third = second.next
        self.assertEqual(first.event_number, 1)
        self.assertEqual(second.event_number, 2)
        self.assertEqual(third.event_number, 3)
        self.assertIsNone(third.next)

    def test_backward_links(self):
        self.log.append("Emergency E1 received")
        self.log.append("Emergency E1 dispatched")
        self.log.append("Emergency E1 completed")
        last = self.log.tail
        second = last.prev
        first = second.prev
        self.assertEqual(last.event_number, 3)
        self.assertEqual(second.event_number, 2)
        self.assertEqual(first.event_number, 1)
        self.assertIsNone(first.prev)

    def test_head_and_tail_after_one_event(self):
        self.log.append("Emergency E1 received")
        self.assertIs(self.log.head, self.log.tail)
        self.assertIsNone(self.log.head.prev)
        self.assertIsNone(self.log.head.next)

    def test_append_after_multiple_events(self):
        self.log.append("Emergency E1 received")
        self.log.append("Emergency E1 dispatched")
        self.log.append("Emergency E1 completed")
        self.assertEqual(self.log.tail.event_number, 3)
        self.assertEqual(
            self.log.tail.description,
            "Emergency E1 completed"
        )
        self.assertEqual(self.log.tail.prev.event_number, 2)

    def test_reject_empty_description(self):
        with self.assertRaises(ValueError):
            self.log.append("")
        self.assertEqual(self.log.event_counter, 0)

    def test_reject_none_description(self):
        with self.assertRaises(ValueError):
            self.log.append(None)
        self.assertEqual(self.log.event_counter, 0)

    def test_event_description_cannot_be_modified(self):
        self.log.append("Emergency E1 received")
        with self.assertRaises(AttributeError):
            self.log.head.description = "Changed description"

    def test_event_number_cannot_be_modified(self):
        self.log.append("Emergency E1 received")
        with self.assertRaises(AttributeError):
            self.log.head.event_number = 99

    def test_display_events_chronologically(self):
        self.log.append("Emergency E1 received")
        self.log.append("Emergency E1 dispatched")
        self.log.append("Emergency E1 completed")
        events = self.log.display_log()
        self.assertIn("Emergency E1 received", events[0])
        self.assertIn("Emergency E1 dispatched", events[1])
        self.assertIn("Emergency E1 completed", events[2])

if __name__ == "__main__":
    unittest.main()