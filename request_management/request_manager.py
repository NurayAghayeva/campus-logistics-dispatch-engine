from .models import (
    Request, RequestType, RequestState,
    validate_identifier, validate_destination,
)
from .routine_queue import RoutineQueue
from .emergency_heap import EmergencyHeap


class RequestManager:
    """Owns request identity, arrival order, and legal state transitions."""

    def __init__(self):
        self.routine_queue = RoutineQueue()
        self.emergency_heap = EmergencyHeap()
        self.requests = {}
        self.arrival_counter = 0

    def _validate_new_id(self, request_id):
        request_id = validate_identifier(request_id, "Request ID")
        if request_id in self.requests:
            raise ValueError(f"Duplicate request ID: {request_id}")
        return request_id

    def find(self, request_id):
        if not isinstance(request_id, str):
            return None
        return self.requests.get(request_id.strip())

    def add_routine(self, request_id, package):
        request_id = self._validate_new_id(request_id)
        if package is None:
            raise ValueError("Package does not exist.")
        package_id = validate_identifier(getattr(package, "package_id", None), "Package ID")
        destination = validate_destination(getattr(package, "destination", None))

        request = Request(
            request_id=request_id,
            destination=destination,
            arrival_sequence=self.arrival_counter + 1,
            request_type=RequestType.ROUTINE,
            package_id=package_id,
        )
        self.routine_queue.enqueue(request)
        self.requests[request_id] = request
        self.arrival_counter += 1
        return request

    def add_emergency(self, request_id, destination, urgency):
        request_id = self._validate_new_id(request_id)
        destination = validate_destination(destination)
        if not isinstance(urgency, int) or isinstance(urgency, bool):
            raise ValueError("Urgency must be an integer.")
        if not 1 <= urgency <= 5:
            raise ValueError("Urgency must be between 1 and 5.")

        request = Request(
            request_id=request_id,
            destination=destination,
            arrival_sequence=self.arrival_counter + 1,
            request_type=RequestType.EMERGENCY,
            urgency=urgency,
        )
        self.emergency_heap.insert(request)
        self.requests[request_id] = request
        self.arrival_counter += 1
        return request

    def _remove_from_pending_structure(self, request):
        if request.request_type is RequestType.ROUTINE:
            removed = self.routine_queue.remove(request.request_id)
        else:
            removed = self.emergency_heap.remove_by_id(request.request_id)
        if removed is None:
            raise RuntimeError(
                f"Request {request.request_id} is PENDING but missing from its queue."
            )

    def cancel(self, request_id):
        request = self.find(request_id)
        if request is None:
            raise ValueError(f"Request does not exist: {request_id}")
        if request.state is not RequestState.PENDING:
            raise ValueError("Only PENDING requests can be cancelled.")
        self._remove_from_pending_structure(request)
        request.cancel()
        return request

    def mark_assigned(self, request_id, vehicle_id):
        request = self.find(request_id)
        if request is None:
            raise ValueError(f"Request does not exist: {request_id}")
        if request.state is not RequestState.PENDING:
            raise ValueError("Only PENDING requests can be assigned.")
        validate_identifier(vehicle_id, "Vehicle ID")
        self._remove_from_pending_structure(request)
        request.assign(vehicle_id)
        return request

    def complete(self, request_id):
        request = self.find(request_id)
        if request is None:
            raise ValueError(f"Request does not exist: {request_id}")
        request.complete()
        return request

    def get_all_requests(self):
        return list(self.requests.values())

    def get_pending_requests(self):
        return [r for r in self.requests.values() if r.state is RequestState.PENDING]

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
