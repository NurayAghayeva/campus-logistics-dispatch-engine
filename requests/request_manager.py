from .models import Request, RequestType, RequestState
from .routine_queue import RoutineQueue
from .emergency_heap import EmergencyHeap


class RequestManager:
    def __init__(self):
        self.routine_queue = RoutineQueue()
        self.emergency_heap = EmergencyHeap()

        self.requests = {}
        self.arrival_counter = 0

    def _next_arrival(self):
        self.arrival_counter += 1
        return self.arrival_counter

    def find(self, request_id):
        return self.requests.get(request_id)

    def add_routine(self, request_id, package):
        if not request_id:
            raise ValueError("Request ID cannot be empty.")

        if request_id in self.requests:
            raise ValueError("Duplicate request ID.")

        if package is None:
            raise ValueError("Package does not exist.")

        request = Request(
            request_id=request_id,
            destination=package.destination,
            arrival_sequence=self._next_arrival(),
            request_type=RequestType.ROUTINE,
            package_id=package.package_id
        )

        self.routine_queue.enqueue(request)
        self.requests[request_id] = request

        return request

    def add_emergency(self, request_id, destination, urgency):
        if not request_id:
            raise ValueError("Request ID cannot be empty.")

        if request_id in self.requests:
            raise ValueError("Duplicate request ID.")

        if not destination:
            raise ValueError("Destination cannot be empty.")

        if not isinstance(urgency, int) or isinstance(urgency, bool):
            raise ValueError("Urgency must be an integer.")

        if urgency < 1 or urgency > 5:
            raise ValueError("Urgency must be between 1 and 5.")

        request = Request(
            request_id=request_id,
            destination=destination,
            arrival_sequence=self._next_arrival(),
            request_type=RequestType.EMERGENCY,
            urgency=urgency
        )

        self.emergency_heap.insert(request)
        self.requests[request_id] = request

        return request

    def cancel(self, request_id):
        request = self.find(request_id)

        if request is None:
            raise ValueError("Request does not exist.")

        if request.state != RequestState.PENDING:
            raise ValueError("Only pending requests can be cancelled.")

        if request.request_type == RequestType.ROUTINE:
            self.routine_queue.remove(request_id)
        else:
            self.emergency_heap.remove_by_id(request_id)

        request.cancel()

        return request

    def mark_assigned(self, request_id, vehicle_id):
        request = self.find(request_id)

        if request is None:
            raise ValueError("Request does not exist.")

        if request.state != RequestState.PENDING:
            raise ValueError("Request is not pending.")

        if request.request_type == RequestType.ROUTINE:
            removed = self.routine_queue.remove(request_id)
        else:
            removed = self.emergency_heap.remove_by_id(request_id)

        if removed is None:
            raise ValueError("Request is not in its pending structure.")

        try:
            request.assign(vehicle_id)
        except ValueError:
            if request.request_type == RequestType.ROUTINE:
                self.routine_queue.enqueue(request)
            else:
                self.emergency_heap.insert(request)
            raise

        return request

    def complete(self, request_id):
        request = self.find(request_id)

        if request is None:
            raise ValueError("Request does not exist.")

        request.complete()

        return request

    def get_all_requests(self):
        return list(self.requests.values())

    def get_pending_requests(self):
        return [
            request
            for request in self.requests.values()
            if request.state == RequestState.PENDING
        ]

    def display_requests(self):
        if not self.requests:
            print("No requests available.")
            return

        for request in self.requests.values():
            print(request)

    def display_pending(self):
        pending = self.get_pending_requests()

        if not pending:
            print("No pending requests.")
            return

        for request in pending:
            print(request)