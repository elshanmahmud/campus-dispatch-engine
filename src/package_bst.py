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