from pathlib import Path


class CodeWriter:
    def __init__(self, output_file):
        self.output_file = output_file
        self._return_index = 0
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
        self._function_name = None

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

    def _write_lines(self, *lines):
        for line in lines:
            self.write_line(line)

    def _scoped_label(self, label):
        return f"{self._function_name or self._file_name}${label}"

    def writeInit(self):
        self._write_lines("@256", "D=A", "@SP", "M=D")
        self.writeCall("Sys.init", 0)

    def writeLabel(self, label):
        self.write_line(f"({self._scoped_label(label)})")

    def writeGoto(self, label):
        self._write_lines(f"@{self._scoped_label(label)}", "0;JMP")

    def writeIf(self, label):
        self._write_lines("@SP", "AM=M-1", "D=M",
                          f"@{self._scoped_label(label)}", "D;JNE")

    def writeCall(self, function_name, num_args):
        return_label = f"__VM_RETURN.{self._return_index}"
        self._return_index += 1
        self._write_lines(f"@{return_label}", "D=A")
        self._write_lines("@SP", "A=M", "M=D", "@SP", "M=M+1")
        for register in ("LCL", "ARG", "THIS", "THAT"):
            self._write_lines(f"@{register}", "D=M",
                              "@SP", "A=M", "M=D", "@SP", "M=M+1")

        # ARG = SP - 5 - num_args; LCL = SP.
        self._write_lines("@SP", "D=M", "@5", "D=D-A", f"@{num_args}",
                          "D=D-A", "@ARG", "M=D", "@SP", "D=M", "@LCL", "M=D",
                          f"@{function_name}", "0;JMP", f"({return_label})")

    def writeReturn(self):
        # Save the return address before writing to ARG[0].
        self._write_lines("@LCL", "D=M", "@R13", "M=D",
                          "@5", "A=D-A", "D=M", "@R14", "M=D")
        self._write_lines("@SP", "AM=M-1", "D=M", "@ARG", "A=M", "M=D",
                          "@ARG", "D=M+1", "@SP", "M=D")
        for register in ("THAT", "THIS", "ARG", "LCL"):
            self._write_lines("@R13", "AM=M-1", "D=M", f"@{register}", "M=D")
        self._write_lines("@R14", "A=M", "0;JMP")

    def writeFunction(self, function_name, num_locals):
        self._function_name = function_name
        self.write_line(f"({function_name})")
        for _ in range(num_locals):
            self.write_push_pop("C_PUSH", "constant", 0)

    def close(self):
        self.file.close()

