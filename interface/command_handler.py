from .command_parser import CommandParser


class CommandHandler:
    def __init__(
        self,
        request_manager,
        package_tree=None,
        dispatcher=None
    ):
        self.request_manager = request_manager
        self.package_tree = package_tree
        self.dispatcher = dispatcher
        self.parser = CommandParser()

    def execute(self, command):
        try:
            tokens = self.parser.parse(command)
            action = tokens[0].upper()

            if action == "HELP":
                if len(tokens) != 1:
                    raise ValueError("Usage: HELP")
                self.show_help()

            elif action == "ADD_ROUTINE":
                self._add_routine(tokens)

            elif action == "ADD_EMERGENCY":
                self._add_emergency(tokens)

            elif action == "CANCEL":
                self._cancel(tokens)

            elif action == "SHOW":
                self._show(tokens)

            elif action == "DISPATCH":
                self._dispatch(tokens)

            elif action == "COMPLETE":
                self._complete(tokens)

            elif action == "EXIT":
                if len(tokens) != 1:
                    raise ValueError("Usage: EXIT")
                print("Exiting application.")
                return False

            else:
                raise ValueError("Unknown command. Type HELP.")

        except (ValueError, TypeError) as error:
            print("Error:", error)

        return True

    def _add_routine(self, tokens):
        if len(tokens) != 3:
            raise ValueError(
                "Usage: ADD_ROUTINE <request_id> <package_id>"
            )

        if self.package_tree is None:
            raise ValueError("Package index is not connected.")

        request_id = tokens[1]
        package_id = tokens[2]

        package = self.package_tree.find(package_id)

        if package is None:
            raise ValueError("Package does not exist.")

        request = self.request_manager.add_routine(
            request_id,
            package
        )

        print("Routine request created successfully:")
        print(request)

    def _add_emergency(self, tokens):
        if len(tokens) != 4:
            raise ValueError(
                'Usage: ADD_EMERGENCY <id> "<destination>" <urgency>'
            )

        request_id = tokens[1]
        destination = tokens[2]

        try:
            urgency = int(tokens[3])
        except ValueError:
            raise ValueError("Urgency must be an integer.")

        request = self.request_manager.add_emergency(
            request_id,
            destination,
            urgency
        )

        print("Emergency request created successfully:")
        print(request)

    def _cancel(self, tokens):
        if len(tokens) != 2:
            raise ValueError("Usage: CANCEL <request_id>")

        request = self.request_manager.cancel(tokens[1])

        print("Request cancelled successfully:")
        print(request)

    def _show(self, tokens):
        if len(tokens) != 2:
            raise ValueError(
                "Usage: SHOW REQUESTS or SHOW PENDING"
            )

        option = tokens[1].upper()

        if option == "REQUESTS":
            self.request_manager.display_requests()

        elif option == "PENDING":
            self.request_manager.display_pending()

        else:
            raise ValueError(
                "Available options: REQUESTS, PENDING"
            )

    def _dispatch(self, tokens):
        if len(tokens) != 1:
            raise ValueError("Usage: DISPATCH")

        if self.dispatcher is None:
            raise ValueError("Dispatcher is not connected.")

        self.dispatcher.dispatch()

    def _complete(self, tokens):
        if len(tokens) != 2:
            raise ValueError("Usage: COMPLETE <request_id>")

        if self.dispatcher is None:
            raise ValueError("Dispatcher is not connected.")

        self.dispatcher.complete(tokens[1])

    def show_help(self):
        print("""
========== CAMPUS LOGISTICS COMMANDS ==========

ADD_ROUTINE <request_id> <package_id>

ADD_EMERGENCY <request_id> "<destination>" <urgency>

CANCEL <request_id>

SHOW REQUESTS
SHOW PENDING

DISPATCH

COMPLETE <request_id>

HELP

EXIT

================================================
""")

    def run(self):
        print("======================================")
        print("      CAMPUS LOGISTICS SYSTEM")
        print("======================================")

        self.show_help()

        running = True

        while running:
            try:
                command = input("\nEnter command: ")
                running = self.execute(command)

            except (EOFError, KeyboardInterrupt):
                print("\nApplication terminated.")
                break
