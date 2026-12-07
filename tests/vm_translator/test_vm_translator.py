from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from vm_translator.VMTranslator import translate
from unittest.mock import patch
from vm_translator.VMTranslator import main


FIXTURE_DIR = Path(__file__).resolve().parent


class TestVMTranslator(unittest.TestCase):
    def test_translate_simple_add(self):
        input_file = FIXTURE_DIR / "SimpleAdd.vm"
        with TemporaryDirectory() as directory:
            output_file = Path(directory) / "output.asm"
            translate(input_file, output_file)
            content = output_file.read_text(encoding="utf-8")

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

    def test_main(self):
        with TemporaryDirectory() as directory:
            source = Path(directory) / "SimpleAdd.vm"
            source.write_bytes((FIXTURE_DIR / source.name).read_bytes())
            with patch("sys.argv", ["VMTranslator.py", str(source)]):
                main()
            content = source.with_suffix(".asm").read_text(encoding="utf-8")

        self.assertIn("@7\n", content)
        self.assertIn("@8\n", content)

if __name__ == '__main__':
    unittest.main()
