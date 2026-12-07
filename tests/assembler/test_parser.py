from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from assembler.parser import Parser


class TestParser(unittest.TestCase):
    def make_parser(self, source):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        path = Path(directory.name) / "Program.asm"
        path.write_text(source, encoding="utf-8")
        return Parser(path)

    def test_parses_all_command_types_and_ignores_comments_and_whitespace(self):
        parser = self.make_parser("""
            // Comment
            @ 21 // Inline comment
            ( Main.loop$:1 )
            @ Main.loop$:1
            MD = D + 1 ; JGE
            D = M
            0 ; JMP
            D
        """)
        expected = [
            ("A_COMMAND", "21"),
            ("L_COMMAND", "Main.loop$:1"),
            ("A_COMMAND", "Main.loop$:1"),
            ("C_COMMAND", "MD", "D+1", "JGE"),
            ("C_COMMAND", "D", "M", ""),
            ("C_COMMAND", "", "0", "JMP"),
            ("C_COMMAND", "", "D", ""),
        ]
        for command_type, *fields in expected:
            self.assertTrue(parser.has_more_commands())
            parser.advance()
            self.assertEqual(parser.command_type(), command_type)
            if command_type == "C_COMMAND":
                self.assertEqual([parser.dest(), parser.comp(), parser.jump()], fields)
            else:
                self.assertEqual([parser.symbol()], fields)
        self.assertFalse(parser.has_more_commands())

    def test_comment_only_input_has_no_commands(self):
        self.assertFalse(self.make_parser(" \n // Comment\n").has_more_commands())

    def test_invalid_instructions_report_source_line(self):
        invalid = (
            "@", "@-1", "@32768", "@1x", "@é", "(1label)", "(LOOP", "(X))",
            "=D", "D=", "D;", "D==A", "D;JMP;JEQ", "X=D", "D=Q", "D;JXX",
        )
        for command in invalid:
            with self.subTest(command=command):
                parser = self.make_parser(f"// Comment\n{command}\n")
                with self.assertRaisesRegex(ValueError, r"Program\.asm:2:"):
                    parser.advance()

    def test_wrong_accessor_raises_value_error(self):
        parser = self.make_parser("@0\nD=A")
        with self.assertRaises(ValueError):
            parser.command_type()
        parser.advance()
        with self.assertRaises(ValueError):
            parser.dest()
        parser.advance()
        with self.assertRaises(ValueError):
            parser.symbol()
