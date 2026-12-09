
class AuditLogNode:
    def __init__(self, event_number, event_type, description):
        self.event_number = event_number
        self.event_type = event_type
        self.description = description
        self.prev = None
        self.next = None


class AuditLog:
    def __init__(self):
        self.head = None
        self.tail = None
        self.event_count = 0

    def append(self, event_type, description):
        self.event_count += 1

        new_node = AuditLogNode(
            self.event_count,
            event_type,
            description
        )

        if self.head is None:
            self.head = new_node
            self.tail = new_node
        else:
            new_node.prev = self.tail
            self.tail.next = new_node
            self.tail = new_node

        return new_node

    def display(self):
        print("\n========== AUDIT LOG ==========")

        if self.head is None:
            print("Audit log is empty.")
            return

        current = self.head

        while current is not None:
            print(
                f"Event #{current.event_number} | "
                f"{current.event_type} | "
                f"{current.description}"
            )
            current = current.next

        print("========== END OF LOG ==========")

    def get_size(self):
        return self.event_count
