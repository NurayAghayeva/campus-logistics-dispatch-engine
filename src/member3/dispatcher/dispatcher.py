from requests.emergency_heap import EmergencyHeap
# from requests.models import RequestState


class Dispatcher:
    def __init__(self, graph, request_manager, vehicles, capabilities):
        self.graph = graph
        self.request_manager = request_manager
        self.vehicles = vehicles
        self.capabilities = capabilities

    def _requests_in_order(self):
        emergency_copy = EmergencyHeap()
        emergency_copy.heap = self.request_manager.emergency_heap.get_all()

        while not emergency_copy.is_empty():
            request = emergency_copy.remove()
            if request is not None:
                yield request

        yield from self.request_manager.routine_queue.get_all()

    def _best_vehicle(self, request):
        best_vehicle = None
        best_path = []
        best_rank = None

        # Ali's vehicle roster is a linked list.
        node = self.vehicles.head

        while node is not None:
            vehicle = node.vehicle
            node = node.next

            allowed_types = self.capabilities.get(vehicle.vehicle_id, ())
            if vehicle.status != "AVAILABLE":
                continue
            if request.request_type.value not in allowed_types:
                continue

            path, cost = self.graph.shortest_path(
                vehicle.current_location, request.destination
            )

            if cost is None:
                continue

            # Python compares cost first, then vehicle ID if costs are equal.
            rank = (cost, vehicle.vehicle_id)
            if best_rank is None or rank < best_rank:
                best_vehicle = vehicle
                best_path = path
                best_rank = rank

        return best_vehicle, best_path, best_rank

    def dispatch(self):
        for request in self._requests_in_order():
            vehicle, path, rank = self._best_vehicle(request)

            if vehicle is None or rank is None:
                continue

            self.request_manager.mark_assigned(request.request_id, vehicle.vehicle_id)
            self.vehicles.update_status(vehicle.vehicle_id, "BUSY")

            print(f"Assigned {request.request_id} to {vehicle.vehicle_id}")
            print(f"Route: {' -> '.join(path)} | Cost: {rank[0]}")
            return request

        print("No assignment possible.")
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

        self.request_manager.complete(request_id)
        vehicle.current_location = request.destination
        self.vehicles.update_status(vehicle.vehicle_id, "AVAILABLE")

        print(f"Completed {request_id}. {vehicle.vehicle_id} is available at "
              f"{vehicle.current_location}.")
        return request