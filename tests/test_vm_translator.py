from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from VMTranslator import translate
from unittest.mock import patch
from VMTranslator import main

class TestVMTranslator(unittest.TestCase):
    def test_translate_simple_add(self):
        input_file = "tests/SimpleAdd.vm"
        output_file = "tests/output.asm"

        translate(input_file, output_file)
        with open(output_file, 'r') as f:
            content = f.read()

        expected_content = ("@7\n"
            "D=A\n"
            "@SP\n"
            "A=M\n"
            "M=D\n"
            "@SP\n"
            "M=M+1\n"
            "@8\n"
            "D=A\n"
            "@SP\n"
            "A=M\n"
            "M=D\n"
            "@SP\n"
            "M=M+1\n"
            "@SP\n"
            "AM=M-1\n"
            "D=M\n"
            "A=A-1\n"
            "M=D+M\n"
        )
        self.assertEqual(content, expected_content)

    def test_translate_function_commands(self):
        with TemporaryDirectory() as directory:
            source = Path(directory) / "Main.vm"
            output = source.with_suffix(".asm")
            source.write_text(
                "function Main.run 1\ncall Main.work 0\nreturn\n"
            )
            translate(source, output)
            assembly = output.read_text()

        self.assertTrue(assembly.startswith("(Main.run)\n@0\nD=A\n"))
        self.assertIn("@Main.work\n0;JMP\n", assembly)
        self.assertTrue(assembly.endswith("@R14\nA=M\n0;JMP\n"))

    @patch("sys.argv", ["VMTranslator.py", "tests/SimpleAdd.vm"]) #テスト中だけ sys.argv を指定した値に置き換える unittest.mock の機能
    def test_main(self):
        main()
        with open("tests/SimpleAdd.asm") as f:
            content = f.read()
        self.assertIn("@7\n", content)
        self.assertIn("@8\n", content)

if __name__ == '__main__':
    unittest.main()