import sys
from Parser import Parser
from CodeWriter import CodeWriter
from pathlib import Path

def _translate_file(parser, code_writer):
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
        elif command_type == "C_LABEL":
            code_writer.writeLabel(parser.arg1())
        elif command_type == "C_GOTO":
            code_writer.writeGoto(parser.arg1())
        elif command_type == "C_IF":
            code_writer.writeIf(parser.arg1())
        elif command_type == "C_FUNCTION":
            code_writer.writeFunction(parser.arg1(), parser.arg2())
        elif command_type == "C_RETURN":
            code_writer.writeReturn()
        elif command_type == "C_CALL":
            code_writer.writeCall(parser.arg1(), parser.arg2())


def translate(input_file, output_file):
    source = Path(input_file)
    is_directory = source.is_dir()
    if is_directory:
        inputs = sorted(path for path in source.glob("*.vm") if path.is_file())
        if not inputs:
            raise ValueError(f"No .vm files found in {source}")
    else:
        inputs = [source]

    sources = [(path, Parser(path)) for path in inputs]
    code_writer = CodeWriter(output_file)
    try:
        if is_directory:
            code_writer.writeInit()
        for path, parser in sources:
            code_writer.set_file_name(path)
            _translate_file(parser, code_writer)
    finally:
        code_writer.close()


def main():
    source = Path(sys.argv[1])
    if source.is_dir():
        output = source / f"{source.resolve().name}.asm"
    else:
        output = source.with_suffix(".asm")
    translate(source, output)


if __name__ == "__main__":
    main()
