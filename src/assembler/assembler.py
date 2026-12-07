import argparse
from collections.abc import Sequence
from pathlib import Path

from .code import Code
from .parser import A_COMMAND, C_COMMAND, L_COMMAND, Parser
from .symbol_table import SymbolTable


def _collect_labels(parser: Parser, symbols: SymbolTable) -> None:
    rom_address = 0
    while parser.has_more_commands():
        parser.advance()
        try:
            if parser.command_type() == L_COMMAND:
                symbols.add_entry(parser.symbol(), rom_address)
            else:
                if rom_address > Code.MAX_ADDRESS:
                    raise ValueError("Program exceeds Hack ROM capacity")
                rom_address += 1
        except ValueError as error:
            raise ValueError(f"{parser.path}:{parser.line_number}: {error}") from error


def _encode_program(parser: Parser, symbols: SymbolTable) -> list[str]:
    words = []
    while parser.has_more_commands():
        parser.advance()
        command_type = parser.command_type()
        if command_type == A_COMMAND:
            symbol = parser.symbol()
            try:
                if symbol.isdecimal():
                    address = int(symbol.lstrip("0") or "0")
                else:
                    address = symbols.resolve(symbol)
                words.append(Code.a_instruction(address))
            except ValueError as error:
                raise ValueError(f"{parser.path}:{parser.line_number}: {error}") from error
        elif command_type == C_COMMAND:
            words.append(Code.c_instruction(parser.dest(), parser.comp(), parser.jump()))
    return words


def assemble(input_file: str | Path) -> Path:
    """Assemble a single .asm file and return the generated .hack path."""
    source = Path(input_file)
    if source.suffix != ".asm":
        raise ValueError(f"Expected an .asm input file: {source}")

    parser = Parser(source)
    symbols = SymbolTable()
    _collect_labels(parser, symbols)
    parser.reset()
    words = _encode_program(parser, symbols)

    output = source.with_suffix(".hack")
    output.write_text("".join(word + "\n" for word in words), encoding="ascii", newline="\n")
    return output


def main(argv: Sequence[str] | None = None) -> None:
    args_parser = argparse.ArgumentParser(description="Assemble a Hack .asm file.")
    args_parser.add_argument("input_file", type=Path)
    args = args_parser.parse_args(argv)
    try:
        assemble(args.input_file)
    except (OSError, ValueError) as error:
        args_parser.exit(1, f"{args_parser.prog}: {error}\n")


if __name__ == "__main__":
    main()
