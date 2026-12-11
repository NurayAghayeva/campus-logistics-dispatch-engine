class RoutineNode:
    def __init__(self, request):
        self.request = request
        self.next = None


class RoutineQueue:
    def __init__(self):
        self.front_node = None
        self.rear_node = None
        self.size = 0

    def is_empty(self):
        return self.front_node is None

    def enqueue(self, request):
        if request is None:
            return False

        new_node = RoutineNode(request)

        if self.is_empty():
            self.front_node = new_node
            self.rear_node = new_node
        else:
            self.rear_node.next = new_node
            self.rear_node = new_node

        self.size += 1
        return True

    def dequeue(self):
        if self.is_empty():
            return None

        removed_request = self.front_node.request
        self.front_node = self.front_node.next

        if self.front_node is None:
            self.rear_node = None

        self.size -= 1
        return removed_request

    def peek(self):
        if self.is_empty():
            return None
        return self.front_node.request

    def front(self):
        """Return the first queued request without removing it."""
        return self.peek()

    def remove(self, request_id):
        current = self.front_node
        previous = None

        while current is not None:
            if current.request.request_id == request_id:

                if previous is None:
                    self.front_node = current.next
                else:
                    previous.next = current.next

                if current == self.rear_node:
                    self.rear_node = previous

                self.size -= 1
                return current.request

            previous = current
            current = current.next

        return None

    def get_all(self):
        requests = []
        current = self.front_node

        while current is not None:
            requests.append(current.request)
            current = current.next

        return requests

    def get_size(self):
        return self.size

    def display(self):
        if self.is_empty():
            print("Routine queue is empty.")
            return

        current = self.front_node

        while current is not None:
            print(current.request)
            current = current.next
