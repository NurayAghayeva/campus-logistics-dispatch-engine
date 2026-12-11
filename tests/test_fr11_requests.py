import contextlib
import io
import unittest

from bst import PackageBST
from interface.command_handler import CommandHandler
from models import Package
from request_management.models import RequestState
from request_management.request_manager import RequestManager
from src.graph_dispatcher.graph.campus_graph import CampusGraph


class RequestCommandTests(unittest.TestCase):
    def setUp(self):
        self.graph = CampusGraph(
            vertices=["A", "B", "C"],
            roads=[("A", "B", 2), ("B", "C", 3)],
        )
        self.packages = PackageBST()
        self.packages.insert(Package("P1", "B"))
        self.manager = RequestManager()
        self.handler = CommandHandler(self.manager, self.packages, graph=self.graph)

    def run_command(self, command):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            keep_running = self.handler.execute(command)
        return keep_running, output.getvalue()

    def test_add_routine_and_emergency(self):
        self.run_command("ADD_ROUTINE R1 P1")
        self.run_command('ADD_EMERGENCY E1 "C" 5')
        routine = self.manager.find("R1")
        emergency = self.manager.find("E1")
        self.assertEqual(routine.state, RequestState.PENDING)
        self.assertEqual(routine.destination, "B")
        self.assertEqual(routine.arrival_sequence, 1)
        self.assertEqual(emergency.state, RequestState.PENDING)
        self.assertEqual(emergency.urgency, 5)
        self.assertEqual(emergency.arrival_sequence, 2)

    def test_duplicate_id_is_rejected_even_after_cancellation(self):
        self.run_command("ADD_ROUTINE R1 P1")
        self.run_command("CANCEL R1")
        _, output = self.run_command('ADD_EMERGENCY R1 "C" 3')
        self.assertIn("Duplicate request ID", output)
        self.assertEqual(self.manager.find("R1").state, RequestState.CANCELLED)
        self.assertEqual(self.manager.arrival_counter, 1)

    def test_unknown_package_and_unknown_destination_are_rejected(self):
        _, output1 = self.run_command("ADD_ROUTINE R1 MISSING")
        _, output2 = self.run_command('ADD_EMERGENCY E1 "Z" 4')
        self.assertIn("Package does not exist", output1)
        self.assertIn("Unknown destination", output2)
        self.assertEqual(self.manager.get_all_requests(), [])
        self.assertEqual(self.manager.arrival_counter, 0)

    def test_routine_package_with_unknown_destination_is_rejected(self):
        self.packages.insert(Package("P_BAD", "Z"))
        _, output = self.run_command("ADD_ROUTINE R_BAD P_BAD")
        self.assertIn("Unknown destination", output)
        self.assertIsNone(self.manager.find("R_BAD"))
        self.assertEqual(self.manager.arrival_counter, 0)

    def test_invalid_urgency_and_malformed_commands_are_rejected(self):
        cases = [
            ('ADD_EMERGENCY E1 "C" 0', "Urgency must be between 1 and 5"),
            ('ADD_EMERGENCY E1 "C" five', "Urgency must be an integer"),
            ('ADD_EMERGENCY E1 "C 5', "Invalid command syntax"),
            ('ADD_ROUTINE R1', "Usage: ADD_ROUTINE"),
            ('ADD_EMERGENCY "bad id" "C" 3', "Request ID must start"),
            ('ADD_EMERGENCY E1 "" 3', "Destination cannot be empty"),
            ('CANCEL', "Usage: CANCEL"),
            ('SHOW UNKNOWN', "Available options"),
            ('NOT_A_COMMAND', "Unknown command"),
            ('EXIT now', "Usage: EXIT"),
            ('   ', "Command cannot be empty"),
        ]
        for command, expected in cases:
            with self.subTest(command=command):
                _, output = self.run_command(command)
                self.assertIn(expected, output)
        self.assertEqual(self.manager.get_all_requests(), [])

    def test_cancel_only_pending_requests(self):
        self.manager.add_emergency("E1", "C", 4)
        self.manager.mark_assigned("E1", "V1")
        with self.assertRaisesRegex(ValueError, "Only PENDING"):
            self.manager.cancel("E1")
        self.assertEqual(self.manager.find("E1").state, RequestState.ASSIGNED)

    def test_complete_only_assigned_requests(self):
        self.manager.add_emergency("E1", "C", 4)
        with self.assertRaisesRegex(ValueError, "Only ASSIGNED"):
            self.manager.complete("E1")
        self.manager.mark_assigned("E1", "V1")
        self.manager.complete("E1")
        self.assertEqual(self.manager.find("E1").state, RequestState.COMPLETED)
        with self.assertRaisesRegex(ValueError, "Only ASSIGNED"):
            self.manager.complete("E1")

    def test_cancelled_and_completed_requests_are_terminal(self):
        self.manager.add_emergency("E1", "C", 4)
        self.manager.cancel("E1")
        with self.assertRaisesRegex(ValueError, "Only PENDING"):
            self.manager.mark_assigned("E1", "V1")

        self.manager.add_emergency("E2", "B", 2)
        self.manager.mark_assigned("E2", "V1")
        self.manager.complete("E2")
        with self.assertRaisesRegex(ValueError, "Only PENDING"):
            self.manager.cancel("E2")
        with self.assertRaisesRegex(ValueError, "Only PENDING"):
            self.manager.mark_assigned("E2", "V2")

    def test_failed_operations_do_not_consume_arrival_numbers(self):
        with self.assertRaises(ValueError):
            self.manager.add_emergency("bad id", "C", 3)
        with self.assertRaises(ValueError):
            self.manager.add_emergency("E1", "C", True)
        self.assertEqual(self.manager.arrival_counter, 0)
        request = self.manager.add_emergency("E2", "C", 3)
        self.assertEqual(request.arrival_sequence, 1)

    def test_exit_returns_false_only_for_valid_exit_command(self):
        keep_running, _ = self.run_command("EXIT")
        self.assertFalse(keep_running)
        keep_running, output = self.run_command("EXIT extra")
        self.assertTrue(keep_running)
        self.assertIn("Usage: EXIT", output)


if __name__ == "__main__":
    unittest.main(verbosity=2)
