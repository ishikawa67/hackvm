from pathlib import Path


class CodeWriter:
    def __init__(self, output_file):
        self.output_file = output_file
        self.set_file_name(output_file)
        self.file = open(output_file, 'w')

    def write_line(self, line):
        self.file.write(line + '\n')

    def write_arithmetic(self, command):
        if command == "add":
            self.write_line("@SP")
            self.write_line("AM=M-1")
            self.write_line("D=M")
            self.write_line("A=A-1")
            self.write_line("M=D+M")
        elif command == "sub":
            self.write_line("@SP")
            self.write_line("AM=M-1")
            self.write_line("D=M")
            self.write_line("A=A-1")
            self.write_line("M=M-D")
        elif command == "neg":
            self.write_line("@SP")
            self.write_line("A=M-1")
            self.write_line("M=-M")
        elif command == "eq":
            self.write_line("@SP")
            self.write_line("AM=M-1")
            self.write_line("D=M")
            self.write_line("A=A-1")
            self.write_line("D=M-D")
            self.write_line("@EQ_TRUE")
            self.write_line("D;JEQ")
            self.write_line("@SP")
            self.write_line("A=M-1")
            self.write_line("M=0")  # false
            self.write_line("@EQ_END")
            self.write_line("0;JMP")
            self.write_line("(EQ_TRUE)")
            self.write_line("@SP")
            self.write_line("A=M-1")
            self.write_line("M=-1")  # true
            self.write_line("(EQ_END)")
        elif command == "gt":
            self.write_line("@SP")
            self.write_line("AM=M-1")
            self.write_line("D=M")
            self.write_line("A=A-1")
            self.write_line("D=M-D")
            self.write_line("@GT_TRUE")
            self.write_line("D;JGT")
            self.write_line("@SP")
            self.write_line("A=M-1")
            self.write_line("M=0")
            self.write_line("@GT_END")
            self.write_line("0;JMP")
            self.write_line("(GT_TRUE)")
            self.write_line("@SP")
            self.write_line("A=M-1")
            self.write_line("M=-1")
            self.write_line("(GT_END)")
        elif command == "lt":
            self.write_line("@SP")
            self.write_line("AM=M-1")
            self.write_line("D=M")
            self.write_line("A=A-1")
            self.write_line("D=M-D")
            self.write_line("@LT_TRUE")
            self.write_line("D;JLT")
            self.write_line("@SP")
            self.write_line("A=M-1")
            self.write_line("M=0")
            self.write_line("@LT_END")
            self.write_line("0;JMP")
            self.write_line("(LT_TRUE)")
            self.write_line("@SP")
            self.write_line("A=M-1")
            self.write_line("M=-1")
            self.write_line("(LT_END)")
        elif command == "and":
            self.write_line("@SP")
            self.write_line("AM=M-1")
            self.write_line("D=M")
            self.write_line("A=A-1")
            self.write_line("M=M&D")
        elif command == "or":
            self.write_line("@SP")
            self.write_line("AM=M-1")
            self.write_line("D=M")
            self.write_line("A=A-1")
            self.write_line("M=M|D")
        elif command == "not":
            self.write_line("@SP")
            self.write_line("A=M-1")
            self.write_line("M=!M")

    def set_file_name(self, vm_file):
        self._file_name = Path(vm_file).stem

    def write_push_pop(self, command, segment, index):
        bases = {"local": "LCL", "argument": "ARG", "this": "THIS", "that": "THAT"}
        pop = ("@SP", "AM=M-1", "D=M")
        if command not in ("C_PUSH", "C_POP"):
            return
        if segment == "constant":
            if command == "C_POP":
                raise ValueError("Cannot pop to constant")
            lines = (f"@{index}", "D=A")
        elif segment in bases:
            lines = (f"@{bases[segment]}", "D=M", f"@{index}")
            if command == "C_PUSH":
                lines += ("A=D+A", "D=M")
            else:
                lines += ("D=D+A", "@R13", "M=D") + pop + ("@R13", "A=M", "M=D")
        else:
            if segment == "temp":
                if not 0 <= index <= 7:
                    raise ValueError("temp index must be between 0 and 7")
                address = 5 + index
            elif segment == "pointer":
                if not 0 <= index <= 1:
                    raise ValueError("pointer index must be 0 or 1")
                address = ("THIS", "THAT")[index]
            elif segment == "static":
                address = f"{self._file_name}.{index}"
            else:
                return
            if command == "C_PUSH":
                lines = (f"@{address}", "D=M")
            else:
                lines = pop + (f"@{address}", "M=D")

        if command == "C_PUSH":
            lines += ("@SP", "A=M", "M=D", "@SP", "M=M+1")
        for line in lines:
            self.write_line(line)

    def close(self):
        self.file.close()

