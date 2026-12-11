import contextlib
import io
import unittest

from audit_log import AuditLog
from bst import PackageBST
from linked_list import VehicleLinkedList
from logistics_system import LogisticsSystem
from interface.command_handler import CommandHandler
from models import Package, Vehicle
from request_management.emergency_heap import EmergencyHeap
from request_management.models import Request, RequestType, RequestState
from request_management.request_manager import RequestManager
from request_management.routine_queue import RoutineQueue
from src.graph_dispatcher.dispatcher.dispatcher import Dispatcher
from src.graph_dispatcher.graph.campus_graph import CampusGraph
from src.graph_dispatcher.run import build_application


class PackageBSTTests(unittest.TestCase):
    def test_insert_find_duplicate_and_delete_leaf_one_child_two_children(self):
        tree = PackageBST()
        packages = [Package("M", "A"), Package("C", "B"), Package("T", "C"),
                    Package("A", "D"), Package("E", "E"), Package("D", "F")]
        for package in packages:
            self.assertTrue(tree.insert(package))
        self.assertFalse(tree.insert(Package("M", "duplicate")))
        self.assertEqual(tree.find("E").destination, "E")
        self.assertTrue(tree.delete("A"))
        self.assertTrue(tree.delete("C"))
        self.assertTrue(tree.delete("M"))
        self.assertIsNone(tree.find("M"))
        self.assertFalse(tree.delete("M"))
        self.assertEqual(tree.find("T").destination, "C")

    def test_empty_tree(self):
        tree = PackageBST()
        self.assertIsNone(tree.find("missing"))
        self.assertFalse(tree.delete("missing"))

    def test_skewed_tree_with_1500_packages_can_be_displayed_and_deleted(self):
        tree = PackageBST()
        for index in range(1500):
            self.assertTrue(tree.insert(Package(f"P{index:04d}", "A")))

        handler = CommandHandler(RequestManager(), package_tree=tree)
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            handler.execute("SHOW PACKAGES")

        self.assertIn("P0000 | Destination: A", output.getvalue())
        self.assertIn("P1499 | Destination: A", output.getvalue())
        self.assertTrue(tree.delete("P1499"))
        self.assertIsNone(tree.find("P1499"))


class VehicleLinkedListTests(unittest.TestCase):
    def test_insert_lookup_update_delete_and_bidirectional_links(self):
        roster = VehicleLinkedList()
        v1, v2, v3 = Vehicle("V1", 2, "A"), Vehicle("V2", 4, "B"), Vehicle("V3", 3, "C")
        self.assertTrue(roster.insert(v1))
        self.assertTrue(roster.insert(v2))
        self.assertTrue(roster.insert(v3))
        self.assertFalse(roster.insert(Vehicle("V2", 9, "X")))
        self.assertIs(roster.find("V2"), v2)
        self.assertTrue(roster.update_status("V2", "BUSY"))
        self.assertEqual(v2.status, "BUSY")
        self.assertTrue(roster.delete("V2"))
        self.assertIsNone(roster.find("V2"))
        self.assertEqual(roster.head.vehicle.vehicle_id, "V1")
        self.assertEqual(roster.tail.vehicle.vehicle_id, "V3")
        self.assertIs(roster.tail.previous, roster.head)
        self.assertEqual(roster.get_size(), 2)

    def test_empty_operations(self):
        roster = VehicleLinkedList()
        self.assertIsNone(roster.find("V1"))
        self.assertFalse(roster.delete("V1"))
        self.assertEqual(roster.get_size(), 0)


class QueueAndHeapTests(unittest.TestCase):
    def make_request(self, request_id, urgency=None, arrival=1):
        request_type = RequestType.EMERGENCY if urgency is not None else RequestType.ROUTINE
        return Request(request_id, "A", arrival, request_type,
                       package_id=("P" + request_id if request_type is RequestType.ROUTINE else None),
                       urgency=urgency)

    def test_routine_queue_fifo_and_empty_operations(self):
        queue = RoutineQueue()
        self.assertIsNone(queue.peek())
        self.assertIsNone(queue.dequeue())
        a = self.make_request("R1", arrival=1)
        b = self.make_request("R2", arrival=2)
        queue.enqueue(a)
        queue.enqueue(b)
        self.assertIs(queue.peek(), a)
        self.assertIs(queue.dequeue(), a)
        self.assertIs(queue.remove("R2"), b)
        self.assertIsNone(queue.dequeue())
        self.assertEqual(queue.get_size(), 0)

    def test_emergency_heap_urgency_then_arrival_and_remove(self):
        heap = EmergencyHeap()
        self.assertIsNone(heap.peek())
        self.assertIsNone(heap.remove())
        low = self.make_request("E1", urgency=2, arrival=1)
        high_late = self.make_request("E2", urgency=5, arrival=3)
        high_early = self.make_request("E3", urgency=5, arrival=2)
        heap.insert(low)
        heap.insert(high_late)
        heap.insert(high_early)
        self.assertIs(heap.peek(), high_early)
        self.assertIs(heap.remove_by_id("E2"), high_late)
        self.assertIs(heap.remove(), high_early)
        self.assertIs(heap.remove(), low)
        self.assertIsNone(heap.remove())


class GraphTests(unittest.TestCase):
    def test_shortest_path_and_same_vertex(self):
        graph = CampusGraph(["A", "B", "C"], [("A", "B", 2), ("B", "C", 3), ("A", "C", 9)])
        self.assertEqual(graph.shortest_path("A", "C"), (["A", "B", "C"], 5))
        self.assertEqual(graph.shortest_path("A", "A"), (["A"], 0))

    def test_unreachable_unknown_and_negative_edges(self):
        graph = CampusGraph(["A", "X"], [])
        self.assertEqual(graph.shortest_path("A", "X"), ([], None))
        with self.assertRaises(ValueError):
            graph.shortest_path("A", "missing")
        with self.assertRaises(ValueError):
            CampusGraph(["A", "B"], [("A", "B", -1)])


class AuditAndPackageProtectionTests(unittest.TestCase):
    def test_audit_log_is_chronological_and_doubly_linked(self):
        log = AuditLog()
        first = log.append("command", "first")
        second = log.append("error", "second")
        third = log.append("dispatch", "third")
        self.assertEqual([e.event_number for e in log.get_all()], [1, 2, 3])
        self.assertIs(second.prev, first)
        self.assertIs(first.next, second)
        self.assertIs(second.next, third)
        self.assertIs(third.prev, second)
        self.assertTrue(log.validate_integrity())

    def test_active_request_protects_package_until_terminal(self):
        tree = PackageBST()
        package = Package("P1", "B")
        tree.insert(package)
        manager = RequestManager()
        log = AuditLog()
        system = LogisticsSystem(tree, manager, log)
        manager.add_routine("R1", package)
        self.assertFalse(system.delete_package("P1"))
        manager.mark_assigned("R1", "V1")
        self.assertFalse(system.delete_package("P1"))
        manager.complete("R1")
        self.assertTrue(system.delete_package("P1"))
        self.assertIsNone(tree.find("P1"))


class DispatcherIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.graph = CampusGraph(["A", "B", "C", "X"], [("A", "B", 1), ("B", "C", 1)])
        self.manager = RequestManager()
        self.vehicles = VehicleLinkedList()
        self.vehicles.insert(Vehicle("V2", 5, "A"))
        self.vehicles.insert(Vehicle("V1", 5, "A"))
        self.capabilities = {"V1": {"ROUTINE", "EMERGENCY"}, "V2": {"ROUTINE", "EMERGENCY"}}
        self.dispatcher = Dispatcher(self.graph, self.manager, self.vehicles, self.capabilities)

    def test_skips_unserviceable_emergency_then_uses_priority_and_vehicle_tie_break(self):
        self.manager.add_emergency("E_BAD", "X", 5)
        self.manager.add_emergency("E_GOOD", "C", 4)
        self.manager.add_routine("R1", Package("P1", "B"))
        with contextlib.redirect_stdout(io.StringIO()):
            assigned = self.dispatcher.dispatch()
        self.assertEqual(assigned.request_id, "E_GOOD")
        self.assertEqual(assigned.assigned_vehicle_id, "V1")
        self.assertEqual(assigned.state, RequestState.ASSIGNED)
        self.assertEqual(self.manager.find("E_BAD").state, RequestState.PENDING)
        with contextlib.redirect_stdout(io.StringIO()):
            self.dispatcher.complete("E_GOOD")
            next_assigned = self.dispatcher.dispatch()
        self.assertEqual(next_assigned.request_id, "R1")
        self.assertEqual(self.vehicles.find("V1").current_location, "C")


    def test_dispatcher_selects_nearer_vehicle_not_first_vehicle(self):
        graph = CampusGraph(
            ["A", "B", "D"],
            [("A", "B", 2), ("B", "D", 3), ("A", "D", 9)],
        )
        manager = RequestManager()
        vehicles = VehicleLinkedList()
        vehicles.insert(Vehicle("V1", 5, "A", capabilities={"EMERGENCY"}))
        vehicles.insert(Vehicle("V2", 5, "B", capabilities={"EMERGENCY"}))
        dispatcher = Dispatcher(graph, manager, vehicles, {})
        manager.add_emergency("E_NEAR", "D", 5)

        with contextlib.redirect_stdout(io.StringIO()):
            assigned = dispatcher.dispatch()

        self.assertEqual(assigned.assigned_vehicle_id, "V2")
        self.assertEqual(vehicles.find("V2").status, "BUSY")

    def test_section_4_reference_scenario(self):
        handler = build_application()
        output = io.StringIO()

        with contextlib.redirect_stdout(output):
            handler.execute("ADD_ROUTINE R1 P1")
            handler.execute("ADD_EMERGENCY E1 D 5")
            handler.execute("DISPATCH")

        routine = handler.request_manager.find("R1")
        emergency = handler.request_manager.find("E1")
        vehicle = handler.vehicles.find("V1")

        self.assertEqual(routine.state, RequestState.PENDING)
        self.assertEqual(emergency.state, RequestState.ASSIGNED)
        self.assertEqual(emergency.assigned_vehicle_id, "V1")
        self.assertEqual(vehicle.status, "BUSY")
        self.assertIn("Route: A -> B -> C -> D | Cost: 7", output.getvalue())

        with contextlib.redirect_stdout(output):
            handler.execute("COMPLETE E1")

        self.assertEqual(emergency.state, RequestState.COMPLETED)

    def test_no_serviceable_requests_stay_pending(self):
        self.manager.add_emergency("E1", "X", 5)
        with contextlib.redirect_stdout(io.StringIO()):
            result = self.dispatcher.dispatch()
        self.assertIsNone(result)
        self.assertEqual(self.manager.find("E1").state, RequestState.PENDING)


class CommandAuditIntegrationTests(unittest.TestCase):
    def test_dispatch_with_no_pending_requests_has_clear_message_and_audit_event(self):
        graph = CampusGraph(["A"], [])
        manager = RequestManager()
        vehicles = VehicleLinkedList()
        log = AuditLog()
        dispatcher = Dispatcher(graph, manager, vehicles, {})
        handler = CommandHandler(manager, dispatcher=dispatcher, graph=graph,
                                 vehicles=vehicles, audit_log=log)
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            handler.execute("DISPATCH")

        self.assertIn("No pending requests to dispatch.", output.getvalue())
        event = log.get_all()[-1]
        self.assertEqual(event.event_type, "DISPATCH_FAILED")
        self.assertIn("No pending requests", event.description)

    def test_real_command_path_records_commands_dispatch_completion_cancel_and_errors(self):
        graph = CampusGraph(["A", "B"], [("A", "B", 1)])
        tree = PackageBST()
        tree.insert(Package("P1", "B"))
        vehicles = VehicleLinkedList()
        vehicles.insert(Vehicle("V1", 5, "A"))
        manager = RequestManager()
        log = AuditLog()
        dispatcher = Dispatcher(graph, manager, vehicles, {"V1": {"ROUTINE", "EMERGENCY"}})
        system = LogisticsSystem(tree, manager, log)
        handler = CommandHandler(manager, tree, dispatcher, graph, vehicles, log, system)
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            handler.execute("ADD_ROUTINE R1 P1")
            handler.execute('ADD_EMERGENCY E1 "B" 5')
            handler.execute("DISPATCH")
            handler.execute("COMPLETE E1")
            handler.execute("CANCEL R1")
            handler.execute("CANCEL R1")
        types = [event.event_type for event in log.get_all()]
        self.assertIn("COMMAND", types)
        self.assertIn("DISPATCH", types)
        self.assertIn("COMPLETION", types)
        self.assertIn("CANCELLATION", types)
        self.assertIn("ERROR", types)
        dispatch_event = next(event for event in log.get_all() if event.event_type == "DISPATCH")
        self.assertIn("E1", dispatch_event.description)
        self.assertIn("V1", dispatch_event.description)
        self.assertTrue(log.validate_integrity())
        self.assertEqual([event.event_number for event in log.get_all()], list(range(1, log.get_size() + 1)))


class StartupDataValidationTests(unittest.TestCase):
    def _valid_data(self):
        return {
            "vertices": ["A", "B"],
            "roads": [["A", "B", 2]],
            "packages": [{"package_id": "P1", "destination": "B"}],
            "vehicles": [{
                "vehicle_id": "V1", "capacity": 3, "location": "A",
                "capabilities": ["ROUTINE", "EMERGENCY"],
            }],
        }

    def _assert_invalid_startup(self, data, expected_message):
        from unittest.mock import patch
        from src.graph_dispatcher import run as app_run

        with patch.object(app_run, "load_system_data", return_value=data):
            with self.assertRaisesRegex(ValueError, expected_message):
                app_run.build_application()

    def test_missing_roads_field_has_clear_error(self):
        data = self._valid_data()
        del data["roads"]
        self._assert_invalid_startup(data, "missing required field 'roads'")

    def test_unknown_vehicle_location_is_rejected(self):
        data = self._valid_data()
        data["vehicles"][0]["location"] = "ZZ"
        self._assert_invalid_startup(data, "unknown location")

    def test_unknown_package_destination_is_rejected(self):
        data = self._valid_data()
        data["packages"][0]["destination"] = "ZZ"
        self._assert_invalid_startup(data, "unknown destination")

    def test_lowercase_vehicle_capability_is_rejected(self):
        data = self._valid_data()
        data["vehicles"][0]["capabilities"] = ["routine"]
        self._assert_invalid_startup(data, "uppercase values")


if __name__ == "__main__":
    unittest.main(verbosity=2)
