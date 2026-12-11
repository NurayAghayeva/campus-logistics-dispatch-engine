import shlex


class CommandParser:
    """Tokenizes one command line while respecting quoted destinations."""

    def parse(self, command):
        if not isinstance(command, str):
            raise ValueError("Command must be text.")
        command = command.strip()
        if not command:
            raise ValueError("Command cannot be empty.")
        try:
            tokens = shlex.split(command, comments=False, posix=True)
        except ValueError as error:
            raise ValueError(f"Invalid command syntax: {error}") from None
        if not tokens:
            raise ValueError("Command cannot be empty.")
        return tokens
