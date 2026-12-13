import os, sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import unittest
from src.package_bst import PackageBST

class TestPackageBST(unittest.TestCase):

    def setUp(self):
        self.bst = PackageBST()

    def test_insert_first_package(self):
        result = self.bst.insert("P1", "C")
        self.assertTrue(result)
        self.assertEqual(self.bst.root.pack_id, "P1")
        self.assertEqual(self.bst.root.destination, "C")

    def test_insert_multiple_packages(self):
        self.bst.insert("P2", "D")
        self.bst.insert("P1", "C")
        self.bst.insert("P3", "B")
        self.assertEqual(self.bst.root.pack_id, "P2")
        self.assertEqual(self.bst.root.left.pack_id, "P1")
        self.assertEqual(self.bst.root.right.pack_id, "P3")

    def test_duplicate_package(self):
        self.bst.insert("P1", "C")
        result = self.bst.insert("P1", "D")
        self.assertFalse(result)
        self.assertEqual(self.bst.find("P1").destination, "C")

    def test_find_existing_package(self):
        self.bst.insert("P1", "C")
        result = self.bst.find("P1")
        self.assertIsNotNone(result)
        self.assertEqual(result.destination, "C")

    def test_find_nonexistent_package(self):
        result = self.bst.find("P999")
        self.assertIsNone(result)

    def test_delete_leaf_node(self):
        self.bst.insert("P1", "C")
        self.bst.insert("P2", "D")
        result = self.bst.delete("P2", lambda pack_id: False)
        self.assertTrue(result)
        self.assertIsNone(self.bst.find("P2"))

    def test_delete_node_with_one_child(self):
        self.bst.insert("P1", "C")
        self.bst.insert("P2", "D")
        self.bst.insert("P3", "B")
        result = self.bst.delete("P2", lambda pack_id: False)
        self.assertTrue(result)
        self.assertIsNone(self.bst.find("P2"))
        self.assertIsNotNone(self.bst.find("P3"))

    def test_delete_node_with_two_children(self):
        self.bst.insert("P2", "D")
        self.bst.insert("P1", "C")
        self.bst.insert("P3", "B")
        result = self.bst.delete("P2", lambda pack_id: False)
        self.assertTrue(result)
        self.assertIsNone(self.bst.find("P2"))
        self.assertIsNotNone(self.bst.find("P1"))
        self.assertIsNotNone(self.bst.find("P3"))

    def test_delete_nonexistent_package(self):
        result = self.bst.delete("P999", lambda pack_id: False)
        self.assertFalse(result)

    def test_delete_from_empty_tree(self):
        result = self.bst.delete("P1", lambda pack_id: False)
        self.assertFalse(result)
        self.assertIsNone(self.bst.root)

    def test_prevent_deletion_of_assigned_package(self):
        self.bst.insert("P1", "C")
        result = self.bst.delete("P1", lambda pack_id: True)
        self.assertFalse(result)
        self.assertIsNotNone(self.bst.find("P1"))

    def test_prevent_deletion_of_referenced_package(self):
        self.bst.insert("P1", "C")
        result = self.bst.delete("P1", lambda pack_id: True)
        self.assertFalse(result)
        self.assertIsNotNone(self.bst.find("P1"))

    def test_delete_root_node(self):
        self.bst.insert("P1", "C")
        result = self.bst.delete("P1", lambda pack_id: False)
        self.assertTrue(result)
        self.assertIsNone(self.bst.root)

if __name__ == "__main__":
    unittest.main()