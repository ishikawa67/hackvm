import re
from pathlib import Path

from .code import Code


A_COMMAND = "A_COMMAND"
C_COMMAND = "C_COMMAND"
L_COMMAND = "L_COMMAND"

_SYMBOL = re.compile(r"[A-Za-z_.$:][A-Za-z0-9_.$:]*")
_DECIMAL = re.compile(r"[0-9]+")


class Parser:
    """Read assembly commands while retaining their source line numbers."""

    def __init__(self, file_path: str | Path):
        self.path = Path(file_path)
        self._commands: list[tuple[int, str]] = []
        with self.path.open(encoding="utf-8") as source:
            for line_number, line in enumerate(source, 1):
                command = "".join(line.partition("//")[0].split())
                if command:
                    self._commands.append((line_number, command))
        self.reset()

    def reset(self) -> None:
        self._cursor = 0
        self._type: str | None = None
        self._fields: tuple[str, ...] = ()
        self.line_number = 0

    def has_more_commands(self) -> bool:
        return self._cursor < len(self._commands)

    def advance(self) -> None:
        if not self.has_more_commands():
            return
        self.line_number, command = self._commands[self._cursor]
        self._cursor += 1
        self._type = None
        try:
            self._type, self._fields = self._parse(command)
        except ValueError as error:
            raise ValueError(f"{self.path}:{self.line_number}: {error}") from error

    @staticmethod
    def _parse(command: str) -> tuple[str, tuple[str, ...]]:
        if command.startswith("@"):
            value = command[1:]
            if _DECIMAL.fullmatch(value):
                # Ignore leading zeroes before converting even very long literals.
                Code.a_instruction(int(value.lstrip("0") or "0"))
            elif not _SYMBOL.fullmatch(value):
                raise ValueError(f"Invalid A-instruction: {command!r}")
            return A_COMMAND, (value,)

        if command.startswith("("):
            label = command[1:-1]
            if not command.endswith(")") or not _SYMBOL.fullmatch(label):
                raise ValueError(f"Invalid label declaration: {command!r}")
            return L_COMMAND, (label,)

        dest, equals, expression = command.partition("=")
        if not equals:
            dest, expression = "", dest
        comp, semicolon, jump = expression.partition(";")
        if (equals and not dest) or (semicolon and not jump):
            raise ValueError(f"Invalid C-instruction: {command!r}")
        Code.dest(dest)
        Code.comp(comp)
        Code.jump(jump)
        return C_COMMAND, (dest, comp, jump)

    def command_type(self) -> str:
        if self._type is None:
            raise ValueError("No current command")
        return self._type

    def symbol(self) -> str:
        if self.command_type() not in (A_COMMAND, L_COMMAND):
            raise ValueError("Current command has no symbol")
        return self._fields[0]

    def _c_field(self, index: int) -> str:
        if self.command_type() != C_COMMAND:
            raise ValueError("Current command is not a C-instruction")
        return self._fields[index]

    def dest(self) -> str:
        return self._c_field(0)

    def comp(self) -> str:
        return self._c_field(1)

    def jump(self) -> str:
        return self._c_field(2)
