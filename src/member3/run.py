from bst import PackageBST
from interface.command_handler import CommandHandler
from linked_list import VehicleLinkedList
from models import Package, Vehicle
from requests.request_manager import RequestManager

from src.member3.dispatcher.dispatcher import Dispatcher
from src.member3.graph.campus_graph import CampusGraph


def main():
    graph = CampusGraph(
        vertices=["A", "B", "C", "D", "X"],
        roads=[
            ("A", "B", 2),
            ("B", "C", 3),
            ("A", "C", 8),
            ("C", "D", 2),
            ("B", "D", 7),
        ],
    )

    packages = PackageBST()
    packages.insert(Package("P1", "C"))

    vehicles = VehicleLinkedList()
    vehicles.insert(Vehicle("V1", 1, "A"))
    capabilities = {"V1": {"ROUTINE", "EMERGENCY"}}

    requests = RequestManager()
    dispatcher = Dispatcher(graph, requests, vehicles, capabilities)
    handler = CommandHandler(requests, packages, dispatcher)

    print("Map loaded. V1 starts at A. Package P1 goes to C.")
    print("X is an isolated building for testing unreachable routes.")
    print("Extra commands: ROUTE <from> <to> and SHOW VEHICLES")

    while True:
        try:
            command = input("> ")
        except (EOFError, KeyboardInterrupt):
            break

        try:
            tokens = handler.parser.parse(command)
            action = tokens[0].upper()

            if action == "ROUTE":
                if len(tokens) != 3:
                    raise ValueError("Usage: ROUTE <from> <to>")
                path, cost = graph.shortest_path(tokens[1], tokens[2])
                if cost is None:
                    print("Destination is unreachable.")
                else:
                    print(f"{' -> '.join(path)} | Cost: {cost}")

            elif [word.upper() for word in tokens] == ["SHOW", "VEHICLES"]:
                vehicles.display_forward()

            elif action == "ADD_EMERGENCY" and len(tokens) == 4 and tokens[2] not in graph.neighbors:
                raise ValueError(f"Unknown destination: {tokens[2]}")

            elif not handler.execute(command):
                break

        except ValueError as error:
            print(f"Error: {error}")


if __name__ == "__main__":
    main()