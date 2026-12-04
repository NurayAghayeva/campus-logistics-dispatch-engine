
class BSTNode:
    def __init__(self, package):
        self.package = package
        self.left = None
        self.right = None


class PackageBST:
    def __init__(self):
        self.root = None

    def insert(self, package):
        new_node = BSTNode(package)

        if self.root is None:
            self.root = new_node
            return True

        current = self.root

        while True:
            if package.package_id < current.package.package_id:
                if current.left is None:
                    current.left = new_node
                    return True
                current = current.left

            elif package.package_id > current.package.package_id:
                if current.right is None:
                    current.right = new_node
                    return True
                current = current.right

            else:
                print("Error: Duplicate package ID!")
                return False
