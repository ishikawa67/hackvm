from pyparsing import line


class Parser:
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
        if command =="push":
            return "C_PUSH"
        elif command =="pop":
            return "C_POP"
        else:
            # TODO 未知のコマンドがすべてC_ARITHMETICとして扱われてしまう。
            return "C_ARITHMETIC"

    def arg1(self):
        tokens = self._current_command.split()
        if self.command_type() == "C_ARITHMETIC":
            return tokens[0]
        else:
            return tokens[1]

    def arg2(self):
        tokens = self._current_command.split()
        return int(tokens[2])