"""Integrates priority queues, vehicle roster, capabilities, and campus routing."""

from request_management.emergency_heap import EmergencyHeap


class Dispatcher:
    def __init__(self, graph, request_manager, vehicles, capabilities):
        self.graph = graph
        self.request_manager = request_manager
        self.vehicles = vehicles
        self.capabilities = capabilities

    def _requests_in_order(self):
        """Yield service candidates without mutating either pending structure."""
        emergency_copy = EmergencyHeap()
        emergency_copy.heap = list(self.request_manager.emergency_heap.get_all())
        while not emergency_copy.is_empty():
            yield emergency_copy.remove()
        yield from self.request_manager.routine_queue.get_all()

    def _best_vehicle(self, request):
        best_vehicle = None
        best_path = None
        best_rank = None
        node = self.vehicles.head
        while node is not None:
            vehicle = node.vehicle
            node = node.next
            allowed_types = vehicle.capabilities or self.capabilities.get(vehicle.vehicle_id, set())
            if vehicle.status != "AVAILABLE" or request.request_type.value not in allowed_types:
                continue
            try:
                path, cost = self.graph.shortest_path(vehicle.current_location, request.destination)
            except ValueError:
                continue
            if cost is None:
                continue
            rank = (cost, vehicle.vehicle_id)
            if best_rank is None or rank < best_rank:
                best_vehicle, best_path, best_rank = vehicle, path, rank
        return best_vehicle, best_path, best_rank

    def dispatch(self):
        for request in self._requests_in_order():
            vehicle, path, rank = self._best_vehicle(request)
            if vehicle is None:
                continue
            if not self.vehicles.update_status(vehicle.vehicle_id, "BUSY"):
                raise RuntimeError(f"Could not update vehicle {vehicle.vehicle_id} status.")
            try:
                self.request_manager.mark_assigned(request.request_id, vehicle.vehicle_id)
            except Exception:
                self.vehicles.update_status(vehicle.vehicle_id, "AVAILABLE")
                raise
            print(f"Assigned {request.request_id} to {vehicle.vehicle_id}")
            print(f"Route: {' -> '.join(path)} | Cost: {rank[0]}")
            return request
        if not self.request_manager.get_pending_requests():
            print("No pending requests to dispatch.")
        else:
            print("No assignment possible. Pending requests remain unserviceable.")
        return None

    def complete(self, request_id):
        request = self.request_manager.find(request_id)
        if request is None:
            raise ValueError(f"Unknown request: {request_id}")
        if request.state.value != "ASSIGNED":
            raise ValueError("Only an assigned request can be completed.")
        vehicle = self.vehicles.find(request.assigned_vehicle_id)
        if vehicle is None:
            raise ValueError("Assigned vehicle could not be found.")
        if request.destination not in self.graph.neighbors:
            raise ValueError(f"Unknown destination: {request.destination}")
        self.request_manager.complete(request_id)
        vehicle.current_location = request.destination
        if not self.vehicles.update_status(vehicle.vehicle_id, "AVAILABLE"):
            raise RuntimeError(f"Could not release vehicle {vehicle.vehicle_id}.")
        print(f"Completed {request_id}. {vehicle.vehicle_id} is available at {vehicle.current_location}.")
        return request
