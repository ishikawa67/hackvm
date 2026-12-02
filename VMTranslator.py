import sys
from Parser import Parser
from CodeWriter import CodeWriter
from pathlib import Path

def translate(input_file, output_file):
    parser = Parser(input_file)
    code_writer = CodeWriter(output_file)

    try:
        while parser.has_more_commands():
            parser.advance()
            command_type = parser.command_type()
            if command_type == "C_ARITHMETIC":
                command = parser.arg1()
                code_writer.write_arithmetic(command)
            elif command_type in ("C_PUSH", "C_POP"):
                segment = parser.arg1()
                index = parser.arg2()
                code_writer.write_push_pop(command_type, segment, index)
    finally:
        code_writer.close()

def main():
    input_file = sys.argv[1]
    output_file = Path(input_file).with_suffix(".asm")
    translate(input_file, output_file)