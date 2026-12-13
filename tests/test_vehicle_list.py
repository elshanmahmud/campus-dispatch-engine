import os, sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import unittest
from src.vehicle_list import VehicleList

class TestVehicleList(unittest.TestCase):

    def setUp(self):
        self.vehicles = VehicleList()

    def test_insert_first_vehicle(self):
        result = self.vehicles.insert("V1", "A", True, True)
        self.assertTrue(result)
        vehicle = self.vehicles.find("V1")
        self.assertIsNotNone(vehicle)
        self.assertEqual(vehicle.location, "A")
        self.assertTrue(vehicle.routine_capable)
        self.assertTrue(vehicle.emergency_capable)
        self.assertEqual(vehicle.status, "available")

    def test_insert_multiple_vehicles(self):
        self.vehicles.insert("V1", "A", True, True)
        self.vehicles.insert("V2", "B", True, False)
        self.assertIsNotNone(self.vehicles.find("V1"))
        self.assertIsNotNone(self.vehicles.find("V2"))

    def test_duplicate_vehicle(self):
        self.vehicles.insert("V1", "A", True, True)
        result = self.vehicles.insert("V1", "B", False, True)
        self.assertFalse(result)
        self.assertEqual(self.vehicles.find("V1").location, "A")

    def test_find_existing_vehicle(self):
        self.vehicles.insert("V1", "A", True, True)
        result = self.vehicles.find("V1")
        self.assertIsNotNone(result)
        self.assertEqual(result.vehicle_id, "V1")

    def test_find_nonexistent_vehicle(self):
        result = self.vehicles.find("V999")
        self.assertIsNone(result)

    def test_update_vehicle_status_to_busy(self):
        self.vehicles.insert("V1", "A", True, True)
        result = self.vehicles.update("V1", "busy")
        self.assertTrue(result)
        self.assertEqual(self.vehicles.find("V1").status, "busy")

    def test_update_vehicle_status_to_available(self):
        self.vehicles.insert("V1", "A", True, True)
        self.vehicles.update("V1", "busy")
        result = self.vehicles.update("V1", "available")
        self.assertTrue(result)
        self.assertEqual(self.vehicles.find("V1").status, "available")

    def test_invalid_status(self):
        self.vehicles.insert("V1", "A", True, True)
        result = self.vehicles.update("V1", "unavailable")
        self.assertFalse(result)
        self.assertEqual(self.vehicles.find("V1").status, "available")

    def test_update_nonexistent_vehicle(self):
        result = self.vehicles.update("V999", "busy")
        self.assertFalse(result)

    def test_delete_first_vehicle(self):
        self.vehicles.insert("V1", "A", True, True)
        result = self.vehicles.delete("V1")
        self.assertTrue(result)
        self.assertIsNone(self.vehicles.find("V1"))

    def test_delete_middle_vehicle(self):
        self.vehicles.insert("V1", "A", True, True)
        self.vehicles.insert("V2", "B", True, False)
        self.vehicles.insert("V3", "C", False, True)
        result = self.vehicles.delete("V2")
        self.assertTrue(result)
        self.assertIsNone(self.vehicles.find("V2"))
        self.assertIsNotNone(self.vehicles.find("V1"))
        self.assertIsNotNone(self.vehicles.find("V3"))


    def test_delete_last_vehicle(self):
        self.vehicles.insert("V1", "A", True, True)
        self.vehicles.insert("V2", "B", True, False)
        self.vehicles.insert("V3", "C", False, True)
        result = self.vehicles.delete("V3")
        self.assertTrue(result)
        self.assertIsNone(self.vehicles.find("V3"))
        self.assertIsNotNone(self.vehicles.find("V1"))
        self.assertIsNotNone(self.vehicles.find("V2"))

    def test_prevent_deleting_busy_vehicle(self):
        self.vehicles.insert("V1", "A", True, True)
        self.vehicles.update("V1", "busy")
        result = self.vehicles.delete("V1")
        self.assertFalse(result)
        self.assertIsNotNone(self.vehicles.find("V1"))

    def test_delete_nonexistent_vehicle(self):
        result = self.vehicles.delete("V999")
        self.assertFalse(result)

    def test_delete_from_empty_list(self):
        result = self.vehicles.delete("V1")
        self.assertFalse(result)

if __name__ == "__main__":
    unittest.main()