import os, sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import unittest

from src.routine_queue import RoutineQueue
from src.emergency_heap import EmergencyHeap


class Request:
    def __init__(self, request_id, arrival_number, urgency=None):
        self.request_id = request_id
        self.arrival_number = arrival_number
        self.urgency = urgency


class TestRoutineQueue(unittest.TestCase):

    def test_empty_queue(self):
        queue = RoutineQueue()
        self.assertIsNone(queue.front())
        self.assertIsNone(queue.dequeue())

    def test_fifo_order(self):
        queue = RoutineQueue()
        queue.enqueue(Request("R1", 1))
        queue.enqueue(Request("R2", 2))
        queue.enqueue(Request("R3", 3))
        self.assertEqual(queue.dequeue().request_id, "R1")
        self.assertEqual(queue.dequeue().request_id, "R2")

    def test_cancel_middle_request(self):
        queue = RoutineQueue()
        queue.enqueue(Request("R1", 1))
        queue.enqueue(Request("R2", 2))
        queue.enqueue(Request("R3", 3))
        self.assertTrue(queue.cancel("R2"))
        self.assertEqual(queue.dequeue().request_id, "R1")
        self.assertEqual(queue.dequeue().request_id, "R3")

    def test_front(self):
        queue = RoutineQueue()
        queue.enqueue(Request("R1", 1))
        self.assertEqual(queue.front().request_id, "R1")
        self.assertEqual(queue.size(), 1)

class TestEmergencyHeap(unittest.TestCase):

    def test_empty_heap(self):
        heap = EmergencyHeap()
        self.assertIsNone(heap.peek())
        self.assertIsNone(heap.remove())

    def test_higher_urgency_first(self):
        heap = EmergencyHeap()
        heap.insert(Request("E1", 1, 3))
        heap.insert(Request("E2", 2, 5))
        heap.insert(Request("E3", 3, 2))
        self.assertEqual(heap.remove().request_id, "E2")

    def test_equal_urgency_arrival_order(self):
        heap = EmergencyHeap()
        heap.insert(Request("E1", 1, 5))
        heap.insert(Request("E2", 2, 5))
        heap.insert(Request("E3", 3, 5))
        self.assertEqual(heap.remove().request_id, "E1")
        self.assertEqual(heap.remove().request_id, "E2")

    def test_remove_by_id(self):
        heap = EmergencyHeap()
        heap.insert(Request("E1", 1, 3))
        heap.insert(Request("E2", 2, 5))
        heap.insert(Request("E3", 3, 4))
        self.assertIsNotNone(heap.remove_by_id("E3"))
        self.assertEqual(heap.remove().request_id, "E2")
        self.assertEqual(heap.remove().request_id, "E1")

if __name__ == "__main__":
    unittest.main()
