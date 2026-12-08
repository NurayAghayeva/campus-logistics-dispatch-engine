class LogisticsSystem:
    def __init__(self, package_tree, request_manager):
        self.package_tree = package_tree
        self.request_manager = request_manager

    def add_package(self, package):
        return self.package_tree.insert(package)

    def find_package(self, package_id):
        return self.package_tree.find(package_id)

    def delete_package(self, package_id):
        package = self.package_tree.find(package_id)

        if package is None:
            print("Package does not exist.")
            return False

        for request in self.request_manager.get_all_requests():
            if (
                request.package_id == package_id
                and request.state.value in ("PENDING", "ASSIGNED")
            ):
                print("Cannot delete package: it has an active request.")
                return False

        result = self.package_tree.delete(package_id)

        if result:
            print("Package deleted successfully.")

        return result