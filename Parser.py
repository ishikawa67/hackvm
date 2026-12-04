from pyparsing import line


class Parser:
    _COMMAND_TYPES = {
        "push": "C_PUSH",
        "pop": "C_POP",
        "label": "C_LABEL",
        "goto": "C_GOTO",
        "if-goto": "C_IF",
        "function": "C_FUNCTION",
        "return": "C_RETURN",
        "call": "C_CALL",
    }

    _ARITHMETIC_COMMANDS = {"add", "sub", "neg", "eq", "gt", "lt", "and", "or", "not"}

    def __init__(self, file_path):
        with open(file_path, encoding='utf-8') as f:
            self._commands = [" ".join(line.split()) for line in f if line.strip() and not line.strip().startswith("//")]
            self._cursor = -1
            self._current_command = None

    def has_more_commands(self):
        return self._cursor +1 < len(self._commands)
    
    def advance(self):
        if self.has_more_commands():
            self._cursor += 1
            self._current_command = self._commands[self._cursor]

    def command_type(self):
        command = self._current_command.split()[0]
        if command in self._ARITHMETIC_COMMANDS:
            return "C_ARITHMETIC"
        if command in self._COMMAND_TYPES:
            return self._COMMAND_TYPES[command]
        raise ValueError(f"Unknown VM command: {command}")

    def arg1(self):
        tokens = self._current_command.split()
        command_type = self.command_type()
        if command_type == "C_RETURN":
            raise ValueError("return has no first argument")
        if command_type == "C_ARITHMETIC":
            return tokens[0]
        return tokens[1]

    def arg2(self):
        if self.command_type() not in ("C_PUSH", "C_POP", "C_FUNCTION", "C_CALL"):
            raise ValueError("Current command has no second argument")
        tokens = self._current_command.split()
        return int(tokens[2])
