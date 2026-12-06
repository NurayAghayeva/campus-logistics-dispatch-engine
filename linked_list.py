
class VehicleNode:
    def __init__(self, vehicle):
        self.vehicle = vehicle
        self.next = None
        self.previous = None


class VehicleLinkedList:
    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0

    def insert(self, vehicle):
        if self.find(vehicle.vehicle_id) is not None:
            print("Error: Vehicle ID already exists!")
            return False

        new_node = VehicleNode(vehicle)

        if self.head is None:
            self.head = new_node
            self.tail = new_node
        else:
            new_node.previous = self.tail
            self.tail.next = new_node
            self.tail = new_node

        self.size += 1
        return True

    def find(self, vehicle_id):
        current = self.head

        while current is not None:
            if current.vehicle.vehicle_id == vehicle_id:
                return current.vehicle

            current = current.next

        return None

    def find_available(self, required_capacity=1):
        current = self.head

        while current is not None:
            vehicle = current.vehicle

            if (
                vehicle.status == "AVAILABLE"
                and vehicle.capacity >= required_capacity
            ):
                return vehicle

            current = current.next

        return None

    def update_status(self, vehicle_id, new_status):
        vehicle = self.find(vehicle_id)

        if vehicle is None:
            return False

        valid_statuses = [
            "AVAILABLE",
            "BUSY",
            "MAINTENANCE"
        ]

        if new_status not in valid_statuses:
            return False

        vehicle.status = new_status
        return True

    def delete(self, vehicle_id):
        current = self.head

        while current is not None:
            if current.vehicle.vehicle_id == vehicle_id:

                if current.previous is not None:
                    current.previous.next = current.next
                else:
                    self.head = current.next

                if current.next is not None:
                    current.next.previous = current.previous
                else:
                    self.tail = current.previous

                self.size -= 1
                return True

            current = current.next

        return False

    def display_forward(self):
        current = self.head

        if current is None:
            print("Vehicle list is empty!")
            return

        while current is not None:
            vehicle = current.vehicle

            print(
                vehicle.vehicle_id,
                "| Capacity:", vehicle.capacity,
                "| Location:", vehicle.current_location,
                "| Status:", vehicle.status
            )

            current = current.next

    def display_backward(self):
        current = self.tail

        if current is None:
            print("Vehicle list is empty!")
            return

        while current is not None:
            print(current.vehicle.vehicle_id)
            current = current.previous

    def get_size(self):
        return self.size
