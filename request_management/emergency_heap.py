class EmergencyHeap:
    def __init__(self):
        self.heap = []

    def is_empty(self):
        return len(self.heap) == 0

    def _higher_priority(self, first, second):
        if first.urgency != second.urgency:
            return first.urgency > second.urgency

        return (
            first.arrival_sequence <
            second.arrival_sequence
        )

    def _swap(self, i, j):
        self.heap[i], self.heap[j] = (
            self.heap[j],
            self.heap[i]
        )

    def insert(self, request):
        if request is None or request.urgency is None:
            return False

        self.heap.append(request)

        current = len(self.heap) - 1

        while current > 0:
            parent = (current - 1) // 2

            if self._higher_priority(
                self.heap[current],
                self.heap[parent]
            ):
                self._swap(current, parent)
                current = parent
            else:
                break

        return True

    def peek(self):
        if self.is_empty():
            return None

        return self.heap[0]

    def remove(self):
        if self.is_empty():
            return None

        highest = self.heap[0]
        last = self.heap.pop()

        if not self.is_empty():
            self.heap[0] = last
            self._heapify_down(0)

        return highest

    def _heapify_down(self, index):
        size = len(self.heap)

        while True:
            left = 2 * index + 1
            right = 2 * index + 2
            highest = index

            if (
                left < size and
                self._higher_priority(
                    self.heap[left],
                    self.heap[highest]
                )
            ):
                highest = left

            if (
                right < size and
                self._higher_priority(
                    self.heap[right],
                    self.heap[highest]
                )
            ):
                highest = right

            if highest == index:
                break

            self._swap(index, highest)
            index = highest

    def remove_by_id(self, request_id):
        for index, request in enumerate(self.heap):
            if request.request_id == request_id:

                removed = self.heap[index]
                last = self.heap.pop()

                if index < len(self.heap):
                    self.heap[index] = last

                    parent = (index - 1) // 2

                    if (
                        index > 0 and
                        self._higher_priority(
                            self.heap[index],
                            self.heap[parent]
                        )
                    ):
                        self._heapify_up(index)
                    else:
                        self._heapify_down(index)

                return removed

        return None

    def _heapify_up(self, index):
        while index > 0:
            parent = (index - 1) // 2

            if self._higher_priority(
                self.heap[index],
                self.heap[parent]
            ):
                self._swap(index, parent)
                index = parent
            else:
                break

    def get_all(self):
        return list(self.heap)

    def get_size(self):
        return len(self.heap)

    def display(self):
        if self.is_empty():
            print("Emergency heap is empty.")
            return

        for request in self.heap:
            print(request)
