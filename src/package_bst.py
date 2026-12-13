class Package:
    def __init__(self, pack_id, destination):
        self.pack_id = pack_id
        self.destination = destination
        self.left=None
        self.right=None

class PackageBST:
    def __init__(self):
        self.root=None #it is none rn since the tree is empty

    def insert(self, pack_id, destination):
        new_node=Package(pack_id, destination)
        if self.root is None:
            self.root=new_node
            return True
        current = self.root
        while True:
            if pack_id==current.pack_id:
                return False
            elif pack_id < current.pack_id:
                if current.left is None:
                    current.left=new_node
                    return True
                current=current.left
            else:
                if current.right is None:
                    current.right=new_node
                    return True
                current=current.right

    def find(self, pack_id):
        current=self.root
        while current is not None:
            if pack_id==current.pack_id:
                return current
            elif pack_id<current.pack_id:
                current=current.left
            else:
                current=current.right
        return None

    def _delete(self, pack_id, node):
        if node is None:
            return None, False

        if pack_id < node.pack_id:
            node.left, deleted = self._delete(pack_id, node.left)
        elif pack_id > node.pack_id:
            node.right, deleted = self._delete(pack_id, node.right)
        else:
            if node.left is None and node.right is None:
                return None, True #remove connection to the node and successful deletion
            elif node.left is None:
                return node.right, True
            elif node.right is None:
                return node.left, True
            else:
                successor = self._find_min(node.right)
                node.pack_id=successor.pack_id
                node.destination=successor.destination
                node.right,_=self._delete(successor.pack_id, node.right)
                return node, True
        return node, deleted

    def _find_min(self, node):
        while node.left is not None:
            node = node.left
        return node

    def delete(self, pack_id, is_referenced):
        if is_referenced(pack_id):
            return False
        self.root, deleted = self._delete(pack_id, self.root)
        return deleted

    def display(self):
        if self.root is None:
            print("Package index is empty")
        else:
            self._traverse(self.root)

    def _traverse(self, node):
        if node is None:
            return False
        self._traverse(node.left)
        print("Package ID: ", node.pack_id)
        print("Destination: ", node.destination)
        self._traverse(node.right)
