from dataclasses import dataclass, field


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
    capabilities: set = field(default_factory=set)
