
from dataclasses import dataclass


@dataclass
class Package:
    package_id: str
    destination: str


@dataclass
class Vehicle:
    vehicle_id: str
    capacity: int
    current_location: str
    status: str = "AVAILABLE"
