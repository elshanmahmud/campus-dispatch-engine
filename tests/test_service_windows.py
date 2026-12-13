import os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import unittest
from src.service_windows import select_service_windows


class TestServiceWindows(unittest.TestCase):

    def test_select_intervals(self):
        intervals = [
            {"id": "S1", "start": 1, "end": 4},
            {"id": "S2", "start": 3, "end": 5},
            {"id": "S3", "start": 0, "end": 6},
            {"id": "S4", "start": 5, "end": 7},
            {"id": "S5", "start": 8, "end": 9}
        ]

        result = select_service_windows(intervals)

        self.assertEqual(
            [x["id"] for x in result],
            ["S1", "S4", "S5"]
        )

    def test_empty_list(self):
        self.assertEqual(select_service_windows([]), [])

    def test_touching_intervals(self):
        intervals = [
            {"id": "S1", "start": 1, "end": 3},
            {"id": "S2", "start": 3, "end": 5}
        ]

        result = select_service_windows(intervals)

        self.assertEqual(len(result), 2)

    def test_overlapping_intervals(self):
        intervals = [
            {"id": "S1", "start": 1, "end": 5},
            {"id": "S2", "start": 2, "end": 4}
        ]

        result = select_service_windows(intervals)

        self.assertEqual(len(result), 1)


if __name__ == "__main__":
    unittest.main()