
from bst import PackageBST
from linked_list import VehicleLinkedList
from models import Package, Vehicle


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


def main():
    print("==============================")
    print(" CAMPUS LOGISTICS DISPATCH")
    print("==============================")

    test_bst()
    test_vehicle_list()

    print("\nAll tests completed!")


if __name__ == "__main__":
    main()
