import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from vm_translator.Parser import Parser


FIXTURE_DIR = Path(__file__).resolve().parent


class TestParser(unittest.TestCase):
    def test_has_more_commands(self):
        parser = Parser(FIXTURE_DIR / "SimpleAdd.vm")
        
        self.assertTrue(parser.has_more_commands())
        parser.advance()
        self.assertTrue(parser.has_more_commands())
        parser.advance()
        self.assertTrue(parser.has_more_commands())
        parser.advance()
        self.assertFalse(parser.has_more_commands())

    def test_advance(self):
        parser = Parser(FIXTURE_DIR / "SimpleAdd.vm")
        
        parser.advance()
        self.assertEqual(parser._current_command, "push constant 7")
        parser.advance()
        self.assertEqual(parser._current_command, "push constant 8")
        parser.advance()
        self.assertEqual(parser._current_command, "add")

    def test_command_type_push(self):
        parser = Parser(FIXTURE_DIR / "SimpleAdd.vm")
        parser.advance()
        self.assertEqual(parser.command_type(), "C_PUSH")
        parser.advance()
        self.assertEqual(parser.command_type(), "C_PUSH")
        parser.advance()
        self.assertEqual(parser.command_type(), "C_ARITHMETIC")

    def test_arg1_push(self):
        parser = Parser(FIXTURE_DIR / "SimpleAdd.vm")
        parser.advance()
        self.assertEqual(parser.arg1(), "constant")

    def test_arg1_pop(self):
        parser = Parser(FIXTURE_DIR / "MemoryAccess.vm")
        parser.advance()  # push constant 10
        parser.advance()  # pop local 0
        self.assertEqual(parser.command_type(), "C_POP")
        self.assertEqual(parser.arg1(), "local")

    def test_arg2_push(self):
        parser = Parser(FIXTURE_DIR / "MemoryAccess.vm")
        parser.advance()  # push constant 10
        self.assertEqual(parser.arg2(), 10)

    def test_arg2_pop(self):
        parser = Parser(FIXTURE_DIR / "MemoryAccess.vm")
        parser.advance()  # push constant 10
        parser.advance()  # pop local 0
        self.assertEqual(parser.arg2(), 0)

    def test_arg1_arithmetic(self):
        parser = Parser(FIXTURE_DIR / "SimpleAdd.vm")
        parser.advance()  # push constant 7
        parser.advance()  # push constant 8
        parser.advance()  # add
        self.assertEqual(parser.command_type(), "C_ARITHMETIC")
        self.assertEqual(parser.arg1(), "add")

    def test_ignores_comments_and_blank_lines(self):
        parser = Parser(FIXTURE_DIR / "Comments.vm")
        self.assertTrue(parser.has_more_commands())
        parser.advance()
        self.assertEqual(parser._current_command, "push constant 10")
        parser.advance()
        self.assertEqual(parser._current_command, "pop local 0")

    def test_ignores_whitespace(self):
        parser = Parser(FIXTURE_DIR / "Whitespace.vm")
        self.assertTrue(parser.has_more_commands())
        parser.advance()
        self.assertEqual(parser._current_command, "push constant 10")
        parser.advance()
        self.assertEqual(parser._current_command, "pop local 0")

    def test_rejects_unknown_command(self):
        with TemporaryDirectory() as directory:
            source = Path(directory) / "Unknown.vm"
            source.write_text("ad\n", encoding="utf-8")
            parser = Parser(source)
            parser.advance()

            with self.assertRaisesRegex(ValueError, r"^Unknown VM command: ad$"):
                parser.command_type()
