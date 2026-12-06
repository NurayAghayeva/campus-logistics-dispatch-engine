from dataclasses import dataclass
from enum import Enum


class RequestType(Enum):
    ROUTINE = "ROUTINE"
    EMERGENCY = "EMERGENCY"


class RequestState(Enum):
    PENDING = "PENDING"
    ASSIGNED = "ASSIGNED"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"


@dataclass
class Request:
    request_id: str
    destination: str
    arrival_sequence: int
    request_type: RequestType
    package_id: str = None
    urgency: int = None
    state: RequestState = RequestState.PENDING
    assigned_vehicle_id: str = None

    def __post_init__(self):
        if not self.request_id:
            raise ValueError("Request ID cannot be empty.")

        if not self.destination:
            raise ValueError("Destination cannot be empty.")

        if self.arrival_sequence < 1:
            raise ValueError("Arrival sequence must be positive.")

        if self.request_type == RequestType.ROUTINE:
            if not self.package_id:
                raise ValueError(
                    "Routine requests must reference a package."
                )
            if self.urgency is not None:
                raise ValueError(
                    "Routine requests cannot have urgency."
                )

        elif self.request_type == RequestType.EMERGENCY:
            if self.urgency not in range(1, 6):
                raise ValueError(
                    "Emergency urgency must be between 1 and 5."
                )
            if self.package_id is not None:
                raise ValueError(
                    "Emergency requests cannot reference packages."
                )
        else:
            raise ValueError("Invalid request type.")

    def assign(self, vehicle_id):
        if self.state != RequestState.PENDING:
            raise ValueError(
                "Only pending requests can be assigned."
            )

        if not vehicle_id:
            raise ValueError("Vehicle ID cannot be empty.")

        self.state = RequestState.ASSIGNED
        self.assigned_vehicle_id = vehicle_id

    def complete(self):
        if self.state != RequestState.ASSIGNED:
            raise ValueError(
                "Only assigned requests can be completed."
            )

        self.state = RequestState.COMPLETED

    def cancel(self):
        if self.state != RequestState.PENDING:
            raise ValueError(
                "Only pending requests can be cancelled."
            )

        self.state = RequestState.CANCELLED

    def __str__(self):
        return (
            f"ID: {self.request_id} | "
            f"Type: {self.request_type.value} | "
            f"Destination: {self.destination} | "
            f"State: {self.state.value} | "
            f"Arrival: {self.arrival_sequence}"
        )