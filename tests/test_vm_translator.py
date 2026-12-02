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

    @patch("sys.argv", ["VMTranslator.py", "tests/SimpleAdd.vm"]) #テスト中だけ sys.argv を指定した値に置き換える unittest.mock の機能
    def test_main(self):
        main()
        with open("tests/SimpleAdd.asm") as f:
            content = f.read()
        self.assertIn("@7\n", content)
        self.assertIn("@8\n", content)

if __name__ == '__main__':
    unittest.main()