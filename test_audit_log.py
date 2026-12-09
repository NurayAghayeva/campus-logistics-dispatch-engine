
def test_logistics_system():
    print("\n========== LOGISTICS SYSTEM TESTS ==========")

    package_tree = PackageBST()
    manager = RequestManager()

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
