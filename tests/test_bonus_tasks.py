import contextlib
import io
import unittest

from interface.command_handler import CommandHandler
from request_management.request_manager import RequestManager
from src.graph_dispatcher.graph.campus_graph import CampusGraph
from service_windows import GreedyServiceScheduler


class DynamicRoadClosureTests(unittest.TestCase):
    def setUp(self):
        self.graph = CampusGraph(
            ["A", "B", "C", "D", "X"],
            [("A", "B", 1), ("B", "D", 1), ("A", "C", 2), ("C", "D", 2)]
        )

    def test_closing_edge_changes_route_and_reopening_restores_original_route(self):
        self.assertEqual(self.graph.shortest_path("A", "D"), (["A", "B", "D"], 2))
        self.assertTrue(self.graph.close_road("A", "B"))
        self.assertEqual(self.graph.shortest_path("A", "D"), (["A", "C", "D"], 4))
        self.assertTrue(self.graph.is_road_closed("B", "A"))
        self.assertTrue(self.graph.reopen_road("B", "A"))
        self.assertEqual(self.graph.shortest_path("A", "D"), (["A", "B", "D"], 2))

    def test_closing_all_access_edges_makes_destination_unreachable(self):
        self.graph.close_road("A", "B")
        self.graph.close_road("A", "C")
        self.assertEqual(self.graph.shortest_path("A", "D"), ([], None))

    def test_unknown_or_repeated_road_operations_are_rejected(self):
        with self.assertRaises(ValueError):
            self.graph.close_road("A", "X")
        self.assertTrue(self.graph.close_road("A", "B"))
        self.assertFalse(self.graph.close_road("A", "B"))
        self.assertTrue(self.graph.reopen_road("A", "B"))
        self.assertFalse(self.graph.reopen_road("A", "B"))

    def test_commands_close_open_and_route_on_demand(self):
        handler = CommandHandler(RequestManager(), graph=self.graph)
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            handler.execute("CLOSE_ROAD A B")
            handler.execute("ROUTE A D")
            handler.execute("OPEN_ROAD A B")
            handler.execute("ROUTE A D")
        self.assertIn("A -> C -> D | Cost: 4", output.getvalue())
        self.assertIn("A -> B -> D | Cost: 2", output.getvalue())


class GreedyServiceWindowTests(unittest.TestCase):
    def setUp(self):
        self.scheduler = GreedyServiceScheduler()

    def test_selects_maximum_number_using_earliest_finish(self):
        for args in [
            ("W1", 1, 4), ("W2", 3, 5), ("W3", 0, 6),
            ("W4", 5, 7), ("W5", 8, 9), ("W6", 5, 9)
        ]:
            self.scheduler.add_window(*args)
        selected = self.scheduler.select_maximum()
        self.assertEqual([w.window_id for w in selected], ["W1", "W4", "W5"])

    def test_endpoint_rule_allows_back_to_back_windows(self):
        self.scheduler.add_window("FIRST", 10, 20)
        self.scheduler.add_window("SECOND", 20, 30)
        self.scheduler.add_window("OVERLAP", 19, 25)
        self.assertEqual(
            [w.window_id for w in self.scheduler.select_maximum()],
            ["FIRST", "SECOND"]
        )

    def test_ties_use_earlier_start_then_lexical_id(self):
        self.scheduler.add_window("Z", 2, 5)
        self.scheduler.add_window("B", 1, 5)
        self.scheduler.add_window("A", 1, 5)
        selected = self.scheduler.select_maximum()
        self.assertEqual([w.window_id for w in selected], ["A"])

    def test_validation_duplicate_and_removal(self):
        with self.assertRaises(ValueError):
            self.scheduler.add_window("BAD", 5, 5)
        with self.assertRaises(ValueError):
            self.scheduler.add_window("BAD", -1, 5)
        self.scheduler.add_window("W1", 1, 3)
        with self.assertRaises(ValueError):
            self.scheduler.add_window("W1", 4, 6)
        self.assertIsNotNone(self.scheduler.remove_window("W1"))
        self.assertIsNone(self.scheduler.remove_window("missing"))

    def test_commands_add_and_schedule_windows(self):
        handler = CommandHandler(RequestManager())
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            handler.execute("ADD_WINDOW W1 0 5")
            handler.execute("ADD_WINDOW W2 5 10")
            handler.execute("SCHEDULE_WINDOWS")
        self.assertIn("W1: [0, 5)", output.getvalue())
        self.assertIn("W2: [5, 10)", output.getvalue())
        self.assertIn("Maximum number selected: 2", output.getvalue())


if __name__ == "__main__":
    unittest.main()
