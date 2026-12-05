
from bst import PackageBST
from models import Package


def main():
    print("==============================")
    print(" CAMPUS LOGISTICS DISPATCH")
    print("==============================")

    package_tree = PackageBST()

    print("\n--- TEST 1: EMPTY TREE ---")
    print("Delete from empty tree:", package_tree.delete("P10"))

    print("\n--- INSERT PACKAGES ---")

    package_tree.insert(Package("P50", "Building A"))
    package_tree.insert(Package("P30", "Building B"))
    package_tree.insert(Package("P70", "Building C"))
    package_tree.insert(Package("P20", "Building D"))
    package_tree.insert(Package("P40", "Building E"))
    package_tree.insert(Package("P60", "Building F"))
    package_tree.insert(Package("P80", "Building G"))

    print("Packages inserted successfully!")

    print("\n--- FIND TEST ---")

    result = package_tree.find("P30")

    if result:
        print("Package found:", result.package_id)
        print("Destination:", result.destination)

    print("\n--- LEAF NODE DELETION ---")

    print("Delete P20:", package_tree.delete("P20"))
    print("P20 still exists:", package_tree.find("P20") is not None)

    print("\n--- ONE CHILD DELETION ---")

    package_tree.insert(Package("P65", "Building H"))

    print("Delete P60:", package_tree.delete("P60"))
    print("P65 still exists:", package_tree.find("P65") is not None)

    print("\n--- TWO CHILDREN DELETION ---")

    print("Delete P70:", package_tree.delete("P70"))
    print("P70 still exists:", package_tree.find("P70") is not None)

    print("\n--- DUPLICATE TEST ---")

    print(
        "Insert duplicate P50:",
        package_tree.insert(Package("P50", "Another Building"))
    )

    print("\nAll BST tests completed!")


if __name__ == "__main__":
    main()
