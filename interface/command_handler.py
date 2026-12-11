"""Validated command interface for the Campus Logistics Dispatch Engine."""

from models import Package
from logistics_system import LogisticsSystem
from .command_parser import CommandParser
from service_windows import GreedyServiceScheduler
from request_management.models import validate_identifier


class CommandHandler:
    def __init__(self, request_manager, package_tree=None, dispatcher=None,
                 graph=None, vehicles=None, audit_log=None, logistics_system=None):
        self.request_manager = request_manager
        self.package_tree = package_tree
        self.dispatcher = dispatcher
        self.graph = graph
        self.vehicles = vehicles
        self.audit_log = audit_log
        self.logistics_system = logistics_system or (
            LogisticsSystem(package_tree, request_manager, audit_log)
            if package_tree is not None and audit_log is not None else None
        )
        self.parser = CommandParser()
        self.service_scheduler = GreedyServiceScheduler()

    def _validate_destination(self, destination):
        if not isinstance(destination, str) or not destination.strip():
            raise ValueError("Destination cannot be empty.")
        if self.graph is not None and destination not in self.graph.neighbors:
            raise ValueError(f"Unknown destination: {destination}")

    def execute(self, command):
        self._last_event_type = "COMMAND"
        self._last_event_description = command.strip() if isinstance(command, str) else repr(command)
        audit_size_before = self.audit_log.get_size() if self.audit_log is not None else 0
        try:
            tokens = self.parser.parse(command)
            action = tokens[0].upper()
            commands = {
                "HELP": self._help,
                "ADD_ROUTINE": self._add_routine,
                "ADD_EMERGENCY": self._add_emergency,
                "CANCEL": self._cancel,
                "COMPLETE": self._complete,
                "ADD_PACKAGE": self._add_package,
                "DELETE_PACKAGE": self._delete_package,
                "SHOW": self._show,
                "ROUTE": self._route,
                "CLOSE_ROAD": self._close_road,
                "OPEN_ROAD": self._open_road,
                "ADD_WINDOW": self._add_window,
                "REMOVE_WINDOW": self._remove_window,
                "SCHEDULE_WINDOWS": self._schedule_windows,
                "SHOW_WINDOWS": self._show_windows,
                "DISPATCH": self._dispatch,
                "EXIT": self._exit,
            }
            handler = commands.get(action)
            if handler is None:
                raise ValueError(f"Unknown command '{tokens[0]}'. Type HELP.")
            keep_running = handler(tokens)
            if self.audit_log is not None:
                if self.audit_log.get_size() == audit_size_before:
                    self.audit_log.append(self._last_event_type, self._last_event_description)
                if action == "SHOW" and len(tokens) == 2 and tokens[1].upper() == "LOG":
                    self.audit_log.display()
            return keep_running
        except (ValueError, TypeError) as error:
            if self.audit_log is not None and self.audit_log.get_size() == audit_size_before:
                self.audit_log.append("ERROR", f"{command!r}: {error}")
            print(f"Error: {error}")
            return True

    def _help(self, tokens):
        if len(tokens) != 1:
            raise ValueError("Usage: HELP")
        self.show_help()
        return True

    def _add_routine(self, tokens):
        if len(tokens) != 3:
            raise ValueError("Usage: ADD_ROUTINE <request_id> <package_id>")
        if self.package_tree is None:
            raise ValueError("Package index is not connected.")
        package_id = validate_identifier(tokens[2], "Package ID")
        package = self.package_tree.find(package_id)
        if package is None:
            raise ValueError(f"Package does not exist: {package_id}")
        self._validate_destination(package.destination)
        request = self.request_manager.add_routine(tokens[1], package)
        print("Routine request created successfully:")
        print(request)
        return True

    def _add_emergency(self, tokens):
        if len(tokens) != 4:
            raise ValueError('Usage: ADD_EMERGENCY <request_id> "<destination>" <urgency>')
        destination = tokens[2]
        self._validate_destination(destination)
        try:
            urgency = int(tokens[3])
        except ValueError:
            raise ValueError("Urgency must be an integer from 1 to 5.") from None
        request = self.request_manager.add_emergency(tokens[1], destination, urgency)
        print("Emergency request created successfully:")
        print(request)
        return True

    def _cancel(self, tokens):
        if len(tokens) != 2:
            raise ValueError("Usage: CANCEL <request_id>")
        request = self.request_manager.cancel(tokens[1])
        self._last_event_type = "CANCELLATION"
        print(f"Request {request.request_id} cancelled.")
        return True

    def _complete(self, tokens):
        if len(tokens) != 2:
            raise ValueError("Usage: COMPLETE <request_id>")
        if self.dispatcher is None:
            raise ValueError("Dispatcher is not connected.")
        self.dispatcher.complete(tokens[1])
        self._last_event_type = "COMPLETION"
        return True

    def _dispatch(self, tokens):
        if len(tokens) != 1:
            raise ValueError("Usage: DISPATCH")
        if self.dispatcher is None:
            raise ValueError("Dispatcher is not connected.")
        pending_before = self.request_manager.get_pending_requests()
        assigned = self.dispatcher.dispatch()
        if assigned is not None:
            self._last_event_type = "DISPATCH"
            self._last_event_description = (
                f"Request {assigned.request_id} assigned to vehicle "
                f"{assigned.assigned_vehicle_id} for destination {assigned.destination}."
            )
        else:
            self._last_event_type = "DISPATCH_FAILED"
            if not pending_before:
                self._last_event_description = "No pending requests were available to dispatch."
            else:
                self._last_event_description = (
                    "No pending request could be assigned: no suitable available vehicle "
                    "or route was found."
                )
        return True

    def _add_package(self, tokens):
        if len(tokens) != 3:
            raise ValueError('Usage: ADD_PACKAGE <package_id> "<destination>"')
        if self.logistics_system is None:
            raise ValueError("Package management is not connected.")
        package_id = validate_identifier(tokens[1], "Package ID")
        self._validate_destination(tokens[2])
        if not self.logistics_system.add_package(Package(package_id, tokens[2])):
            raise ValueError(f"Package ID already exists: {tokens[1]}")
        print(f"Package {tokens[1]} added for {tokens[2]}.")
        return True

    def _delete_package(self, tokens):
        if len(tokens) != 2:
            raise ValueError("Usage: DELETE_PACKAGE <package_id>")
        if self.logistics_system is None:
            raise ValueError("Package management is not connected.")
        if not self.logistics_system.delete_package(tokens[1]):
            raise ValueError(f"Package {tokens[1]} could not be deleted (missing or used by an active request).")
        print(f"Package {tokens[1]} deleted.")
        return True

    def _show(self, tokens):
        if len(tokens) != 2:
            raise ValueError("Usage: SHOW REQUESTS, SHOW PENDING, SHOW VEHICLES, SHOW PACKAGES, or SHOW LOG")
        option = tokens[1].upper()
        if option == "REQUESTS":
            self.request_manager.display_requests()
        elif option == "PENDING":
            self.request_manager.display_pending()
        elif option == "VEHICLES":
            if self.vehicles is None:
                raise ValueError("Vehicle roster is not connected.")
            self.vehicles.display_forward()
        elif option == "PACKAGES":
            if self.package_tree is None:
                raise ValueError("Package index is not connected.")
            self._display_packages()
        elif option == "LOG":
            if self.audit_log is None:
                raise ValueError("Audit log is not connected.")
        else:
            raise ValueError("Available options: REQUESTS, PENDING, VEHICLES, PACKAGES, LOG")
        return True

    def _display_packages(self):
        if self.package_tree.root is None:
            print("No packages available.")
            return
        stack = []
        current = self.package_tree.root
        while stack or current is not None:
            while current is not None:
                stack.append(current)
                current = current.left
            current = stack.pop()
            print(f"{current.package.package_id} | Destination: {current.package.destination}")
            current = current.right

    def _route(self, tokens):
        if len(tokens) != 3:
            raise ValueError("Usage: ROUTE <from> <to>")
        if self.graph is None:
            raise ValueError("Campus map is not connected.")
        path, cost = self.graph.shortest_path(tokens[1], tokens[2])
        if cost is None:
            print("Destination is unreachable.")
        else:
            print(f"{' -> '.join(path)} | Cost: {cost}")
        return True

    def _close_road(self, tokens):
        if len(tokens) != 3:
            raise ValueError("Usage: CLOSE_ROAD <vertex1> <vertex2>")
        if self.graph is None:
            raise ValueError("Campus map is not connected.")
        if not self.graph.close_road(tokens[1], tokens[2]):
            raise ValueError(f"Road is already closed: {tokens[1]} - {tokens[2]}")
        self._last_event_type = "ROAD_CLOSURE"
        print(f"Road closed: {tokens[1]} - {tokens[2]}. Routes will be recalculated on demand.")
        return True

    def _open_road(self, tokens):
        if len(tokens) != 3:
            raise ValueError("Usage: OPEN_ROAD <vertex1> <vertex2>")
        if self.graph is None:
            raise ValueError("Campus map is not connected.")
        if not self.graph.reopen_road(tokens[1], tokens[2]):
            raise ValueError(f"Road is already open: {tokens[1]} - {tokens[2]}")
        self._last_event_type = "ROAD_REOPEN"
        print(f"Road reopened: {tokens[1]} - {tokens[2]}.")
        return True

    def _add_window(self, tokens):
        if len(tokens) != 4:
            raise ValueError("Usage: ADD_WINDOW <window_id> <start_minute> <finish_minute>")
        try:
            start, finish = int(tokens[2]), int(tokens[3])
        except ValueError:
            raise ValueError("Window start and finish must be integer time units.") from None
        window = self.service_scheduler.add_window(tokens[1], start, finish)
        self._last_event_type = "SERVICE_WINDOW"
        print(f"Added service window {window.window_id}: [{window.start}, {window.finish}).")
        return True

    def _remove_window(self, tokens):
        if len(tokens) != 2:
            raise ValueError("Usage: REMOVE_WINDOW <window_id>")
        window = self.service_scheduler.remove_window(tokens[1])
        if window is None:
            raise ValueError(f"Unknown service window: {tokens[1]}")
        self._last_event_type = "SERVICE_WINDOW"
        print(f"Removed service window {tokens[1]}.")
        return True

    def _show_windows(self, tokens):
        if len(tokens) != 1:
            raise ValueError("Usage: SHOW_WINDOWS")
        windows = self.service_scheduler.get_windows()
        if not windows:
            print("No service windows available.")
        for w in windows:
            print(f"{w.window_id}: [{w.start}, {w.finish})")
        return True

    def _schedule_windows(self, tokens):
        if len(tokens) != 1:
            raise ValueError("Usage: SCHEDULE_WINDOWS")
        selected = self.service_scheduler.select_maximum()
        print("Selected service windows (one vehicle):")
        if not selected:
            print("No service windows available.")
        else:
            for w in selected:
                print(f"{w.window_id}: [{w.start}, {w.finish})")
        print(f"Maximum number selected: {len(selected)}")
        self._last_event_type = "SCHEDULE_WINDOWS"
        return True

    def _exit(self, tokens):
        if len(tokens) != 1:
            raise ValueError("Usage: EXIT")
        print("Exiting application.")
        return False

    def show_help(self):
        print("""
========== CAMPUS LOGISTICS COMMANDS ==========
ADD_PACKAGE <package_id> "<destination>"
DELETE_PACKAGE <package_id>
ADD_ROUTINE <request_id> <package_id>
ADD_EMERGENCY <request_id> "<destination>" <urgency>
CANCEL <request_id>
SHOW REQUESTS | SHOW PENDING | SHOW VEHICLES | SHOW PACKAGES | SHOW LOG
ROUTE <from> <to>
CLOSE_ROAD <vertex1> <vertex2>
OPEN_ROAD <vertex1> <vertex2>
ADD_WINDOW <id> <start_minute> <finish_minute>
REMOVE_WINDOW <id>
SHOW_WINDOWS
SCHEDULE_WINDOWS
DISPATCH
COMPLETE <request_id>
HELP
EXIT

Road closure commands affect subsequent route calculations.
Service windows are scheduled for one vehicle using earliest-finish-time greedy selection.
States: PENDING -> ASSIGNED -> COMPLETED; PENDING -> CANCELLED.
Only PENDING requests can be assigned/cancelled; only ASSIGNED can be completed.
Emergency priority: urgency descending, then arrival order. Routine priority: FIFO.
================================================
""")

    def run(self):
        print("Campus Logistics Dispatch Engine")
        self.show_help()
        while True:
            try:
                if not self.execute(input("\n> ")):
                    break
            except (EOFError, KeyboardInterrupt):
                print("\nApplication closed.")
                break
