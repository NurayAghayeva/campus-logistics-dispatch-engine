
from audit_log import AuditLog


class LogisticsSystem:
    def __init__(self, package_tree, request_manager, audit_log=None):
        self.package_tree = package_tree
        self.request_manager = request_manager

        self.audit_log = audit_log if audit_log is not None else AuditLog()

    def add_package(self, package):
        result = self.package_tree.insert(package)

        if result:
            self.audit_log.append(
                "COMMAND",
                f"Package {package.package_id} added successfully"
            )
        else:
            self.audit_log.append(
                "ERROR",
                f"Failed to add package {package.package_id}"
            )

        return result

    def find_package(self, package_id):
        return self.package_tree.find(package_id)

    def delete_package(self, package_id):
        package = self.package_tree.find(package_id)

        if package is None:
            print("Package does not exist.")

            self.audit_log.append(
                "ERROR",
                f"Cannot delete package {package_id}: package does not exist"
            )
            return False

        for request in self.request_manager.get_all_requests():
            if (
                request.package_id == package_id
                and request.state.value in ("PENDING", "ASSIGNED")
            ):
                print("Cannot delete package: it has an active request.")

                self.audit_log.append(
                    "ERROR",
                    f"Cannot delete package {package_id}: active request exists"
                )
                return False

        result = self.package_tree.delete(package_id)

        if result:
            print("Package deleted successfully.")

            self.audit_log.append(
                "COMMAND",
                f"Package {package_id} deleted successfully"
            )

        return result

    def display_audit_log(self):
        self.audit_log.display()
