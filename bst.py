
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
        if self.find(package_id) is None:
            return False

        self.root = self._delete_recursive(self.root, package_id)
        return True

    def _delete_recursive(self, node, package_id):
        if node is None:
            return None

        if package_id < node.package.package_id:
            node.left = self._delete_recursive(node.left, package_id)

        elif package_id > node.package.package_id:
            node.right = self._delete_recursive(node.right, package_id)

        else:
      
            if node.left is None and node.right is None:
                return None


            elif node.left is None:
                return node.right

            elif node.right is None:
                return node.left

            successor = self._find_min(node.right)
            node.package = successor.package
            node.right = self._delete_recursive(
                node.right, successor.package.package_id
            )

        return node

    def _find_min(self, node):
        current = node

        while current.left is not None:
            current = current.left

        return current
