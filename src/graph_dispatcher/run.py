"""Application entry point and validation for startup campus data."""

import json
from pathlib import Path

from audit_log import AuditLog
from bst import PackageBST
from interface.command_handler import CommandHandler
from linked_list import VehicleLinkedList
from logistics_system import LogisticsSystem
from models import Package, Vehicle
from request_management.models import validate_identifier
from request_management.request_manager import RequestManager
from src.graph_dispatcher.dispatcher.dispatcher import Dispatcher
from src.graph_dispatcher.graph.campus_graph import CampusGraph


_ALLOWED_CAPABILITIES = {"ROUTINE", "EMERGENCY"}


def load_system_data():
    project_root = Path(__file__).resolve().parents[2]
    data_path = project_root / "data" / "campus_map.json"
    try:
        with data_path.open("r", encoding="utf-8") as source:
            data = json.load(source)
    except FileNotFoundError:
        raise ValueError(f"Startup data file was not found: {data_path}") from None
    except json.JSONDecodeError as error:
        raise ValueError(f"Startup data file contains invalid JSON: {error}") from None
    if not isinstance(data, dict):
        raise ValueError("Startup data must be a JSON object.")
    return data


def _require_list(data, key, required=False):
    if key not in data:
        if required:
            raise ValueError(f"Startup data is missing required field '{key}'.")
        return []
    value = data[key]
    if not isinstance(value, list):
        raise ValueError(f"Startup field '{key}' must be a list.")
    return value


def _required_field(record, field, record_type):
    if not isinstance(record, dict) or field not in record:
        raise ValueError(f"Each {record_type} record must contain '{field}'.")
    return record[field]


def _validate_startup_data(data):
    """Validate all external map records before constructing application objects."""
    vertices = _require_list(data, "vertices", required=True)
    roads = _require_list(data, "roads", required=True)
    packages = _require_list(data, "packages")
    vehicles = _require_list(data, "vehicles")

    if not vertices:
        raise ValueError("Startup field 'vertices' must contain at least one location.")
    if any(not isinstance(vertex, str) or not vertex.strip() for vertex in vertices):
        raise ValueError("Every map vertex must be a non-empty string.")
    if len(set(vertices)) != len(vertices):
        raise ValueError("Startup map contains duplicate vertices.")
    vertex_set = set(vertices)

    for index, road in enumerate(roads, start=1):
        if not isinstance(road, (list, tuple)) or len(road) != 3:
            raise ValueError(f"Road #{index} must contain start, end, and cost.")
        start, end, cost = road
        if not isinstance(start, str) or not isinstance(end, str):
            raise ValueError(f"Road #{index} endpoints must be location names.")
        if start not in vertex_set or end not in vertex_set:
            raise ValueError(f"Road #{index} references an unknown location: {start} - {end}.")
        if start == end:
            raise ValueError(f"Road #{index} must connect two different locations.")
        if type(cost) is not int or cost < 0:
            raise ValueError(f"Road #{index} cost must be a nonnegative integer.")

    seen_package_ids = set()
    for index, item in enumerate(packages, start=1):
        raw_package_id = _required_field(item, "package_id", f"package #{index}")
        package_id = validate_identifier(raw_package_id, "Package ID")
        if package_id != raw_package_id:
            raise ValueError(f"Package ID {raw_package_id!r} must not contain surrounding spaces.")
        destination = _required_field(item, "destination", f"package #{index}")
        if not isinstance(destination, str) or destination not in vertex_set:
            raise ValueError(
                f"Package {package_id} has unknown destination: {destination!r}."
            )
        if package_id in seen_package_ids:
            raise ValueError(f"Duplicate package ID in startup data: {package_id}.")
        seen_package_ids.add(package_id)

    seen_vehicle_ids = set()
    for index, item in enumerate(vehicles, start=1):
        raw_vehicle_id = _required_field(item, "vehicle_id", f"vehicle #{index}")
        vehicle_id = validate_identifier(raw_vehicle_id, "Vehicle ID")
        if vehicle_id != raw_vehicle_id:
            raise ValueError(f"Vehicle ID {raw_vehicle_id!r} must not contain surrounding spaces.")
        capacity = _required_field(item, "capacity", f"vehicle #{index}")
        location = _required_field(item, "location", f"vehicle #{index}")
        capabilities = _required_field(item, "capabilities", f"vehicle #{index}")
        if type(capacity) is not int or capacity <= 0:
            raise ValueError(f"Vehicle {vehicle_id} capacity must be a positive integer.")
        if not isinstance(location, str) or location not in vertex_set:
            raise ValueError(f"Vehicle {vehicle_id} has unknown location: {location!r}.")
        if not isinstance(capabilities, list) or not capabilities:
            raise ValueError(f"Vehicle {vehicle_id} must have a non-empty capabilities list.")
        if any(not isinstance(capability, str) or capability not in _ALLOWED_CAPABILITIES
               for capability in capabilities):
            raise ValueError(
                f"Vehicle {vehicle_id} capabilities must be uppercase values from "
                "ROUTINE and EMERGENCY."
            )
        if len(set(capabilities)) != len(capabilities):
            raise ValueError(f"Vehicle {vehicle_id} has duplicate capabilities.")
        if vehicle_id in seen_vehicle_ids:
            raise ValueError(f"Duplicate vehicle ID in startup data: {vehicle_id}.")
        seen_vehicle_ids.add(vehicle_id)

    return vertices, roads, packages, vehicles


def build_application():
    data = load_system_data()
    vertices, roads, package_data, vehicle_data = _validate_startup_data(data)
    graph = CampusGraph(vertices, [tuple(road) for road in roads])

    package_tree = PackageBST()
    for item in package_data:
        package_tree.insert(Package(item["package_id"], item["destination"]))

    vehicles = VehicleLinkedList()
    capabilities = {}
    for item in vehicle_data:
        vehicle = Vehicle(
            item["vehicle_id"], item["capacity"], item["location"],
            capabilities=set(item["capabilities"]),
        )
        vehicles.insert(vehicle)
        capabilities[vehicle.vehicle_id] = vehicle.capabilities

    audit_log = AuditLog()
    request_manager = RequestManager()
    dispatcher = Dispatcher(graph, request_manager, vehicles, capabilities)
    logistics_system = LogisticsSystem(package_tree, request_manager, audit_log)
    handler = CommandHandler(
        request_manager=request_manager,
        package_tree=package_tree,
        dispatcher=dispatcher,
        graph=graph,
        vehicles=vehicles,
        audit_log=audit_log,
        logistics_system=logistics_system,
    )
    return handler


def main():
    handler = build_application()
    print("Campus map and initial packages/vehicles loaded from data/campus_map.json.")
    handler.run()


if __name__ == "__main__":
    main()
