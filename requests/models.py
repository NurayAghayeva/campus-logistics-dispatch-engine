from dataclasses import dataclass
from enum import Enum
import re


class RequestType(Enum):
    ROUTINE = "ROUTINE"
    EMERGENCY = "EMERGENCY"


class RequestState(Enum):
    PENDING = "PENDING"
    ASSIGNED = "ASSIGNED"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"


_ID_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]*$")


def validate_identifier(value, label="ID"):
    if not isinstance(value, str) or not _ID_PATTERN.fullmatch(value.strip()):
        raise ValueError(
            f"{label} must start with a letter or digit and contain only "
            "letters, digits, '.', '_' or '-'."
        )
    return value.strip()


def validate_destination(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Destination cannot be empty.")
    if any(character in value for character in "\r\n\t"):
        raise ValueError("Destination contains invalid whitespace.")
    return value.strip()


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
        self.request_id = validate_identifier(self.request_id, "Request ID")
        self.destination = validate_destination(self.destination)

        if (not isinstance(self.arrival_sequence, int)
                or isinstance(self.arrival_sequence, bool)
                or self.arrival_sequence < 1):
            raise ValueError("Arrival sequence must be a positive integer.")

        if not isinstance(self.request_type, RequestType):
            raise ValueError("Invalid request type.")
        if self.state is not RequestState.PENDING:
            raise ValueError("A new request must start in PENDING state.")

        if self.request_type == RequestType.ROUTINE:
            self.package_id = validate_identifier(self.package_id, "Package ID")
            if self.urgency is not None:
                raise ValueError("Routine requests cannot have urgency.")
        else:
            if (not isinstance(self.urgency, int)
                    or isinstance(self.urgency, bool)
                    or not 1 <= self.urgency <= 5):
                raise ValueError("Emergency urgency must be an integer from 1 to 5.")
            if self.package_id is not None:
                raise ValueError("Emergency requests cannot reference packages.")

    def assign(self, vehicle_id):
        if self.state is not RequestState.PENDING:
            raise ValueError("Only PENDING requests can be assigned.")
        vehicle_id = validate_identifier(vehicle_id, "Vehicle ID")
        self.state = RequestState.ASSIGNED
        self.assigned_vehicle_id = vehicle_id

    def complete(self):
        if self.state is not RequestState.ASSIGNED:
            raise ValueError("Only ASSIGNED requests can be completed.")
        self.state = RequestState.COMPLETED

    def cancel(self):
        if self.state is not RequestState.PENDING:
            raise ValueError("Only PENDING requests can be cancelled.")
        self.state = RequestState.CANCELLED

    def __str__(self):
        return (
            f"ID: {self.request_id} | "
            f"Type: {self.request_type.value} | "
            f"Destination: {self.destination} | "
            f"State: {self.state.value} | "
            f"Arrival: {self.arrival_sequence}"
            + (f" | Package: {self.package_id}" if self.package_id else "")
            + (f" | Urgency: {self.urgency}" if self.urgency is not None else "")
            + (f" | Vehicle: {self.assigned_vehicle_id}" if self.assigned_vehicle_id else "")
        )
