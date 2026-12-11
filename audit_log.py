"""Append-only chronological audit log implemented as a doubly linked list."""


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
        if not isinstance(event_type, str) or not event_type.strip():
            raise ValueError("Event type cannot be empty.")
        if not isinstance(description, str) or not description.strip():
            raise ValueError("Event description cannot be empty.")

        self.event_count += 1
        node = AuditLogNode(self.event_count, event_type.strip().upper(), description.strip())
        if self.tail is None:
            self.head = self.tail = node
        else:
            node.prev = self.tail
            self.tail.next = node
            self.tail = node
        return node

    def get_all(self):
        events = []
        current = self.head
        while current is not None:
            events.append(current)
            current = current.next
        return events

    def get_size(self):
        return self.event_count

    def validate_integrity(self):
        """Return True when forward/backward links and event numbers are consistent."""
        count = 0
        previous = None
        current = self.head
        while current is not None:
            if current.prev is not previous:
                return False
            count += 1
            if current.event_number != count:
                return False
            previous = current
            current = current.next
        return previous is self.tail and count == self.event_count

    def display(self):
        print("\n========== AUDIT LOG ==========")
        if self.head is None:
            print("Audit log is empty.")
        else:
            for event in self.get_all():
                print(f"Event #{event.event_number} | {event.event_type} | {event.description}")
        print("========== END OF LOG ==========")
