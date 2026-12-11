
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

    def find(self, package_id):
        current = self.root

        while current is not None:
            if package_id == current.package.package_id:
                return current.package

            elif package_id < current.package.package_id:
                current = current.left

            else:
                current = current.right

        return None

    def delete(self, package_id):
        """Delete a package without recursion, even for a highly skewed tree."""
        parent = None
        current = self.root

        while current is not None and current.package.package_id != package_id:
            parent = current
            if package_id < current.package.package_id:
                current = current.left
            else:
                current = current.right

        if current is None:
            return False

        if current.left is not None and current.right is not None:
            successor_parent = current
            successor = current.right
            while successor.left is not None:
                successor_parent = successor
                successor = successor.left
            current.package = successor.package
            child = successor.right
            if successor_parent.left is successor:
                successor_parent.left = child
            else:
                successor_parent.right = child
            return True

        child = current.left if current.left is not None else current.right
        if parent is None:
            self.root = child
        elif parent.left is current:
            parent.left = child
        else:
            parent.right = child
        return True

    def _find_min(self, node):
        current = node

        while current.left is not None:
            current = current.left

        return current
