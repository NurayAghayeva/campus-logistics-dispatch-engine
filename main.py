
from bst import PackageBST
from models import Package


def main():
    print("==============================")
    print(" CAMPUS LOGISTICS DISPATCH")
    print("==============================")

    package_tree = PackageBST()

    package_tree.insert(Package("P50", "Building A"))
    package_tree.insert(Package("P30", "Building B"))
    package_tree.insert(Package("P70", "Building C"))

    print("System initialized successfully!")


if __name__ == "__main__":
    main()
