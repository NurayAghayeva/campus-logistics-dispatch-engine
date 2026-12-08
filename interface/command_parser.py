import shlex


class CommandParser:

    def parse(self, command):
        if not isinstance(command, str):
            raise ValueError("Command must be text.")

        command = command.strip()

        if not command:
            raise ValueError("Command cannot be empty.")

        try:
            tokens = shlex.split(command)
        except ValueError:
            raise ValueError("Invalid command syntax.")

        if not tokens:
            raise ValueError("Command cannot be empty.")

        return tokens
