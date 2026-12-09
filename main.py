
from audit_log import AuditLog
from bst import PackageBST
from linked_list import VehicleLinkedList
from models import Package, Vehicle
from requests.request_manager import RequestManager
from dispatch_engine import DispatchEngine
from logistics_system import LogisticsSystem


def test_bst():
    print("\n========== BST TESTS ==========")

    package_tree = PackageBST()

    print("\n1. Empty tree:")
    print("Delete from empty tree:", package_tree.delete("P10"))

    print("\n2. Insert packages:")

    package_tree.insert(Package("P50", "Building A"))
    package_tree.insert(Package("P30", "Building B"))
    package_tree.insert(Package("P70", "Building C"))
    package_tree.insert(Package("P20", "Building D"))
    package_tree.insert(Package("P40", "Building E"))
    package_tree.insert(Package("P60", "Building F"))
    package_tree.insert(Package("P80", "Building G"))

    print("Packages inserted successfully!")

    print("\n3. Find package:")

    result = package_tree.find("P30")

    if result:
        print("Package found:", result.package_id)
        print("Destination:", result.destination)

    print("\n4. Delete leaf node:")
    print("Delete P20:", package_tree.delete("P20"))

    print("\n5. Delete node with one child:")
    package_tree.insert(Package("P65", "Building H"))
    print("Delete P60:", package_tree.delete("P60"))
    print("P65 still exists:", package_tree.find("P65") is not None)

    print("\n6. Delete node with two children:")
    print("Delete P70:", package_tree.delete("P70"))

    print("\n7. Duplicate test:")
    print(
        "Duplicate insertion:",
        package_tree.insert(Package("P50", "Another Building"))
    )


def test_vehicle_list():
    print("\n========== VEHICLE LINKED LIST TESTS ==========")

    vehicles = VehicleLinkedList()

    print("\n1. Insert vehicles:")

    vehicles.insert(Vehicle("V01", 5, "Building A"))
    vehicles.insert(Vehicle("V02", 3, "Building B"))
    vehicles.insert(Vehicle("V03", 4, "Building C"))

    print("Vehicles inserted:", vehicles.get_size())

    print("\n2. Display vehicles:")
    vehicles.display_forward()

    print("\n3. Find vehicle:")

    result = vehicles.find("V02")

    if result:
        print("Vehicle found:", result.vehicle_id)
        print("Capacity:", result.capacity)

    print("\n4. Update vehicle status:")

    print("Update V02:", vehicles.update_status("V02", "BUSY"))

    result = vehicles.find("V02")

    if result:
        print("New status:", result.status)

    print("\n5. Delete vehicle:")

    print("Delete V02:", vehicles.delete("V02"))
    print("V02 still exists:", vehicles.find("V02") is not None)

    print("\n6. Remaining vehicles:")
    vehicles.display_forward()

    print("\n7. Backward traversal:")
    vehicles.display_backward()

    print("\n8. Final list size:")
    print(vehicles.get_size())

    print("\nVehicle Linked List tests completed!")


def test_request_manager():
    print("\n========== REQUEST MANAGER TESTS ==========")

    manager = RequestManager()

    package1 = Package("P101", "Building A")
    package2 = Package("P102", "Building B")

    print("\n1. Add routine requests:")

    manager.add_routine("R01", package1)
    manager.add_routine("R02", package2)

    print("Routine requests added!")

    print("\n2. Add emergency requests:")

    manager.add_emergency("E01", "Hospital", 5)
    manager.add_emergency("E02", "Library", 3)

    print("Emergency requests added!")

    print("\n3. Display all requests:")
    manager.display_requests()

    print("\n4. Find a request:")

    result = manager.find("R01")

    if result:
        print("Request found:", result.request_id)
        print("Destination:", result.destination)

    print("\n5. Cancel a pending request:")

    cancelled = manager.cancel("R02")
    print("Cancelled:", cancelled.request_id)
    print("New state:", cancelled.state)

    print("\n6. Assign an emergency request:")

    assigned = manager.mark_assigned("E01", "V01")
    print("Assigned request:", assigned.request_id)
    print("Assigned vehicle:", assigned.assigned_vehicle_id)
    print("New state:", assigned.state)

    print("\n7. Complete the assigned request:")

    completed = manager.complete("E01")
    print("Completed request:", completed.request_id)
    print("New state:", completed.state)

    print("\n8. Display pending requests:")
    manager.display_pending()

    print("\n9. Display all requests:")
    manager.display_requests()

    print("\nRequest Manager tests completed!")


def test_automatic_dispatch():
    print("\n========== AUTOMATIC DISPATCH TESTS ==========")

    manager = RequestManager()
    vehicles = VehicleLinkedList()

    vehicles.insert(Vehicle("V01", 5, "Building A"))
    vehicles.insert(Vehicle("V02", 3, "Building B"))

    package1 = Package("P301", "Building C")
    package2 = Package("P302", "Building D")

    manager.add_routine("R01", package1)
    manager.add_routine("R02", package2)

    manager.add_emergency("E01", "Hospital", 5)
    manager.add_emergency("E02", "Library", 3)

    engine = DispatchEngine(manager, vehicles)

    print("\n1. Dispatch highest-priority emergency:")
    engine.dispatch_next()

    print("\n2. Dispatch second emergency:")
    engine.dispatch_next()

    print("\n3. Try dispatching when all vehicles are busy:")
    engine.dispatch_next()

    print("\n4. Complete the first emergency:")
    engine.complete_request("E01")

    print("\n5. Dispatch first routine request:")
    engine.dispatch_next()

    print("\n6. Complete the first routine request:")
    engine.complete_request("R01")

    print("\n7. Dispatch second routine request:")
    engine.dispatch_next()

    print("\n8. Final request statuses:")
    manager.display_requests()

    print("\n9. Final vehicle information:")
    vehicles.display_forward()

    print("\nAutomatic Dispatch tests completed!")


def test_logistics_system():
    print("\n========== LOGISTICS SYSTEM TESTS ==========")

    package_tree = PackageBST()
    manager = RequestManager()

    # Create one shared audit log
    audit_log = AuditLog()

    system = LogisticsSystem(package_tree, manager, audit_log)

    package1 = Package("P201", "Building A")
    package2 = Package("P202", "Building B")

    print("\n1. Add packages:")

    system.add_package(package1)
    system.add_package(package2)

    print("Packages added successfully!")

    print("\n2. Create a routine request:")

    manager.add_routine("R201", package1)
    audit_log.append("COMMAND", "Created routine request R201")

    print("Request R201 created.")

    print("\n3. Try deleting a package with a pending request:")

    print("Delete P201:", system.delete_package("P201"))

    print("\n4. Delete a package without an active request:")

    print("Delete P202:", system.delete_package("P202"))

    print("\n5. Assign the pending request:")

    manager.mark_assigned("R201", "V01")
    audit_log.append("DISPATCH", "Request R201 assigned to vehicle V01")

    print("\n6. Try deleting a package with an assigned request:")

    print("Delete P201:", system.delete_package("P201"))

    print("\n7. Complete the request:")

    manager.complete("R201")
    audit_log.append("COMPLETION", "Request R201 completed")

    print("\n8. Delete the package after request completion:")

    print("Delete P201:", system.delete_package("P201"))

    print("\n9. Display audit log:")

    system.display_audit_log()

    print("\nTotal recorded events:", audit_log.get_size())

    print("\nLogistics System tests completed!")


def main():
    print("==============================")
    print(" CAMPUS LOGISTICS DISPATCH")
    print("==============================")

    test_bst()
    test_vehicle_list()
    test_request_manager()
    test_automatic_dispatch()
    test_logistics_system()

    print("\nAll tests completed!")


if __name__ == "__main__":
    main()
