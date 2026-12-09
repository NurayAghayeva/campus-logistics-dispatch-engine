
class DispatchEngine:
    def __init__(self, request_manager, vehicles):
        self.request_manager = request_manager
        self.vehicles = vehicles

    def dispatch_next(self):
        print("\n========== AUTOMATIC DISPATCH ==========")

        if not self.request_manager.emergency_heap.is_empty():
            request = self.request_manager.emergency_heap.peek()

        elif not self.request_manager.routine_queue.is_empty():
            request = self.request_manager.routine_queue.peek()

        else:
            print("No pending requests to dispatch.")
            return None

        vehicle = self.vehicles.find_available(required_capacity=1)

        if vehicle is None:
            print("No suitable available vehicle.")
            print("Request remains pending:", request.request_id)
            return None

        self.request_manager.mark_assigned(
            request.request_id,
            vehicle.vehicle_id
        )

        self.vehicles.update_status(
            vehicle.vehicle_id,
            "BUSY"
        )

        print("Request dispatched successfully!")
        print("Request ID:", request.request_id)
        print("Request type:", request.request_type.value)
        print("Destination:", request.destination)
        print("Vehicle ID:", vehicle.vehicle_id)
        print("Vehicle status:", vehicle.status)

        return request

    def complete_request(self, request_id):
        request = self.request_manager.find(request_id)

        if request is None:
            print("Request does not exist.")
            return False

        if request.assigned_vehicle_id is None:
            print("Request has no assigned vehicle.")
            return False

        vehicle = self.vehicles.find(request.assigned_vehicle_id)

        if vehicle is None:
            print("Assigned vehicle does not exist.")
            return False

        self.request_manager.complete(request_id)

        vehicle.current_location = request.destination

        self.vehicles.update_status(
            vehicle.vehicle_id,
            "AVAILABLE"
        )

        print("Request completed successfully!")
        print("Request ID:", request_id)
        print("Vehicle:", vehicle.vehicle_id)
        print("New vehicle location:", vehicle.current_location)
        print("Vehicle status:", vehicle.status)

        return True
