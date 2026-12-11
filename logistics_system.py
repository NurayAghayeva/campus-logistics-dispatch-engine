"""Coordinates package-index operations and protects packages in active use."""

from audit_log import AuditLog
from request_management.models import validate_identifier


class LogisticsSystem:
    def __init__(self, package_tree, request_manager, audit_log=None):
        self.package_tree = package_tree
        self.request_manager = request_manager
        self.audit_log = audit_log if audit_log is not None else AuditLog()

    def add_package(self, package):
        package_id = validate_identifier(package.package_id, "Package ID")
        if not isinstance(package.destination, str) or not package.destination.strip():
            raise ValueError("Package destination cannot be empty.")
        result = self.package_tree.insert(package)
        if result:
            self.audit_log.append("COMMAND", f"Package {package_id} added")
        else:
            self.audit_log.append("ERROR", f"Duplicate package ID: {package_id}")
        return result

    def find_package(self, package_id):
        return self.package_tree.find(package_id)

    def delete_package(self, package_id):
        package_id = validate_identifier(package_id, "Package ID")
        package = self.package_tree.find(package_id)
        if package is None:
            self.audit_log.append("ERROR", f"Cannot delete missing package {package_id}")
            return False

        active_states = {"PENDING", "ASSIGNED"}
        for request in self.request_manager.get_all_requests():
            if request.package_id == package_id and request.state.value in active_states:
                self.audit_log.append(
                    "ERROR", f"Cannot delete package {package_id}: active request {request.request_id} exists"
                )
                return False

        result = self.package_tree.delete(package_id)
        if result:
            self.audit_log.append("COMMAND", f"Package {package_id} deleted")
        return result

    def display_audit_log(self):
        self.audit_log.display()
