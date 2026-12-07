import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from vm_translator.CodeWriter import CodeWriter

class TestCodeWriter(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.output_path = Path(directory.name) / "output.asm"

    def test_creates_output_file(self):
        output_path = self.output_path

        writer = CodeWriter(output_path)
        writer.close()

        with open(output_path, encoding="utf-8") as f:
            content = f.read()

        self.assertEqual(content, "")

    def test_writes_to_output_file(self):
        output_path = self.output_path

        writer = CodeWriter(output_path)
        writer.file.write("D=A\n")
        writer.close()

        with open(output_path, encoding="utf-8") as f:
            content = f.read()

        self.assertEqual(content, "D=A\n")

    def test_write_line(self):
        output_path = self.output_path
        writer = CodeWriter(output_path)
        writer.write_line("D=A")
        writer.close()

        with open(output_path, encoding="utf-8") as f:
            content = f.read()

        self.assertEqual(content, "D=A\n")

    def test_write_arithmetic_add(self):
        output_path = self.output_path
        writer = CodeWriter(output_path)

        writer.write_arithmetic("add")
        writer.close()

        with open(output_path, encoding="utf-8") as f:
            content = f.read()

        expected = "@SP\nAM=M-1\nD=M\nA=A-1\nM=D+M\n"
        self.assertEqual(content, expected)

    def test_write_arithmetic_sub(self):
        output_path = self.output_path
        writer = CodeWriter(output_path)

        writer.write_arithmetic("sub")
        writer.close()

        with open(output_path, encoding="utf-8") as f:
            content = f.read()

        expected = "@SP\nAM=M-1\nD=M\nA=A-1\nM=M-D\n"
        self.assertEqual(content, expected)

    def test_write_arithmetic_neg(self):
        output_path = self.output_path
        writer = CodeWriter(output_path)

        writer.write_arithmetic("neg")
        writer.close()

        with open(output_path, encoding="utf-8") as f:
            content = f.read()

        expected = "@SP\nA=M-1\nM=-M\n"
        self.assertEqual(content, expected)

    def test_write_arithmetic_eq(self):
        output_path = self.output_path
        writer = CodeWriter(output_path)

        writer.write_arithmetic("eq")
        writer.close()

        with open(output_path, encoding="utf-8") as f:
            content = f.read()

        expected = "@SP\nAM=M-1\nD=M\nA=A-1\nD=M-D\n@EQ_TRUE0\nD;JEQ\n@SP\nA=M-1\nM=0\n@EQ_END0\n0;JMP\n(EQ_TRUE0)\n@SP\nA=M-1\nM=-1\n(EQ_END0)\n"
        self.assertEqual(content, expected)

    def test_write_arithmetic_gt(self):
        output_path = self.output_path
        writer = CodeWriter(output_path)

        writer.write_arithmetic("gt")
        writer.close()

        with open(output_path, encoding="utf-8") as f:
            content = f.read()

        expected = "@SP\nAM=M-1\nD=M\nA=A-1\nD=M-D\n@GT_TRUE0\nD;JGT\n@SP\nA=M-1\nM=0\n@GT_END0\n0;JMP\n(GT_TRUE0)\n@SP\nA=M-1\nM=-1\n(GT_END0)\n"
        self.assertEqual(content, expected)

    def test_write_arithmetic_lt(self):
        output_path = self.output_path
        writer = CodeWriter(output_path)

        writer.write_arithmetic("lt")
        writer.close()

        with open(output_path, encoding="utf-8") as f:
            content = f.read()

        expected = "@SP\nAM=M-1\nD=M\nA=A-1\nD=M-D\n@LT_TRUE0\nD;JLT\n@SP\nA=M-1\nM=0\n@LT_END0\n0;JMP\n(LT_TRUE0)\n@SP\nA=M-1\nM=-1\n(LT_END0)\n"
        self.assertEqual(content, expected)

    def test_comparison_labels_are_unique_across_files(self):
        writer = CodeWriter(self.output_path)
        try:
            writer.set_file_name("First.vm")
            for command in ("eq", "gt", "lt"):
                writer.write_arithmetic(command)
            writer.set_file_name("Second.vm")
            for command in ("eq", "gt", "lt"):
                writer.write_arithmetic(command)
        finally:
            writer.close()

        lines = self.output_path.read_text(encoding="utf-8").splitlines()
        labels = [
            "EQ_TRUE0", "EQ_END0", "GT_TRUE1", "GT_END1", "LT_TRUE2", "LT_END2",
            "EQ_TRUE3", "EQ_END3", "GT_TRUE4", "GT_END4", "LT_TRUE5", "LT_END5",
        ]
        self.assertEqual(
            [line for line in lines if line.startswith("(")],
            [f"({label})" for label in labels],
        )
        self.assertEqual(
            [line for line in lines if line.startswith("@") and line != "@SP"],
            [f"@{label}" for label in labels],
        )

    def test_write_arithmetic_and(self):
        output_path = self.output_path
        writer = CodeWriter(output_path)

        writer.write_arithmetic("and")
        writer.close()

        with open(output_path, encoding="utf-8") as f:
            content = f.read()

        expected = "@SP\nAM=M-1\nD=M\nA=A-1\nM=M&D\n"
        self.assertEqual(content, expected)

    def test_write_arithmetic_or(self):
        output_path = self.output_path
        writer = CodeWriter(output_path)

        writer.write_arithmetic("or")
        writer.close()

        with open(output_path, encoding="utf-8") as f:
            content = f.read()

        expected = "@SP\nAM=M-1\nD=M\nA=A-1\nM=M|D\n"
        self.assertEqual(content, expected)

    def test_write_arithmetic_not(self):
        output_path = self.output_path
        writer = CodeWriter(output_path)

        writer.write_arithmetic("not")
        writer.close()

        with open(output_path, encoding="utf-8") as f:
            content = f.read()

        expected = "@SP\nA=M-1\nM=!M\n"
        self.assertEqual(content, expected)

    def test_write_push_constant(self):
        output_path = self.output_path
        writer = CodeWriter(output_path)

        writer.write_push_pop("C_PUSH", "constant", 7)
        writer.close()

        with open(output_path, encoding="utf-8") as f:
            content = f.read()

        expected = "@7\nD=A\n@SP\nA=M\nM=D\n@SP\nM=M+1\n"
        self.assertEqual(content, expected)

    def test_write_push_local(self):
        output_path = self.output_path
        writer = CodeWriter(output_path)

        writer.write_push_pop("C_PUSH", "local", 0)
        writer.close()

        with open(output_path, encoding="utf-8") as f:
            content = f.read()

        expected = "@LCL\nD=M\n@0\nA=D+A\nD=M\n@SP\nA=M\nM=D\n@SP\nM=M+1\n"
        self.assertEqual(content, expected)

    def test_write_push_argument(self):
        output_path = self.output_path
        writer = CodeWriter(output_path)

        writer.write_push_pop("C_PUSH", "argument", 2)
        writer.close()

        with open(output_path, encoding="utf-8") as f:
            content = f.read()

        expected = "@ARG\nD=M\n@2\nA=D+A\nD=M\n@SP\nA=M\nM=D\n@SP\nM=M+1\n"
        self.assertEqual(content, expected)

    def test_write_push_this(self):
        output_path = self.output_path
        writer = CodeWriter(output_path)

        writer.write_push_pop("C_PUSH", "this", 3)
        writer.close()

        with open(output_path, encoding="utf-8") as f:
            content = f.read()

        expected = "@THIS\nD=M\n@3\nA=D+A\nD=M\n@SP\nA=M\nM=D\n@SP\nM=M+1\n"
        self.assertEqual(content, expected)

    def test_write_push_that(self):
        output_path = self.output_path
        writer = CodeWriter(output_path)

        writer.write_push_pop("C_PUSH", "that", 4)
        writer.close()

        with open(output_path, encoding="utf-8") as f:
            content = f.read()

        expected = "@THAT\nD=M\n@4\nA=D+A\nD=M\n@SP\nA=M\nM=D\n@SP\nM=M+1\n"
        self.assertEqual(content, expected)

    def test_write_push_temp(self):
        output_path = self.output_path
        writer = CodeWriter(output_path)

        writer.write_push_pop("C_PUSH", "temp", 2)
        writer.close()

        with open(output_path, encoding="utf-8") as f:
            content = f.read()

        expected = "@7\nD=M\n@SP\nA=M\nM=D\n@SP\nM=M+1\n"
        self.assertEqual(content, expected)

    def test_write_pop_local(self):
        output_path = self.output_path
        writer = CodeWriter(output_path)

        writer.write_push_pop("C_POP", "local", 2)
        writer.close()

        with open(output_path, encoding="utf-8") as f:
            content = f.read()

        expected = "@LCL\nD=M\n@2\nD=D+A\n@R13\nM=D\n@SP\nAM=M-1\nD=M\n@R13\nA=M\nM=D\n"
        self.assertEqual(content, expected)

    def test_write_pop_base_segments(self):
        for segment, base in (("argument", "ARG"), ("this", "THIS"), ("that", "THAT")):
            with self.subTest(segment=segment):
                writer = CodeWriter(self.output_path)
                try:
                    writer.write_push_pop("C_POP", segment, 3)
                finally:
                    writer.close()
                self.assertEqual(
                    self.output_path.read_text(),
                    f"@{base}\nD=M\n@3\nD=D+A\n@R13\nM=D\n"
                    "@SP\nAM=M-1\nD=M\n@R13\nA=M\nM=D\n",
                )

    def test_write_push_pop_direct_segments(self):
        cases = (
            ("temp", 0, "5"), ("temp", 7, "12"),
            ("pointer", 0, "THIS"), ("pointer", 1, "THAT"),
            ("static", 3, "output.3"),
        )
        for segment, index, address in cases:
            with self.subTest(segment=segment, index=index):
                writer = CodeWriter(self.output_path)
                try:
                    writer.write_push_pop("C_PUSH", segment, index)
                    writer.write_push_pop("C_POP", segment, index)
                finally:
                    writer.close()
                self.assertEqual(
                    self.output_path.read_text(),
                    f"@{address}\nD=M\n@SP\nA=M\nM=D\n@SP\nM=M+1\n"
                    f"@SP\nAM=M-1\nD=M\n@{address}\nM=D\n",
                )

    def test_static_symbol_changes_with_input_file(self):
        writer = CodeWriter(self.output_path)
        try:
            writer.set_file_name("inputs/Foo.vm")
            writer.write_push_pop("C_POP", "static", 3)
            writer.set_file_name("inputs/Bar.vm")
            writer.write_push_pop("C_PUSH", "static", 3)
        finally:
            writer.close()
        self.assertEqual(
            self.output_path.read_text(),
            "@SP\nAM=M-1\nD=M\n@Foo.3\nM=D\n"
            "@Bar.3\nD=M\n@SP\nA=M\nM=D\n@SP\nM=M+1\n",
        )

    def test_invalid_memory_access_produces_no_output(self):
        invalid_indices = (("temp", -1), ("temp", 8), ("pointer", -1), ("pointer", 2))
        cases = [("C_POP", "constant", 0)]
        cases.extend(
            (command, segment, index)
            for command in ("C_PUSH", "C_POP")
            for segment, index in invalid_indices
        )
        for command, segment, index in cases:
            with self.subTest(command=command, segment=segment, index=index):
                writer = CodeWriter(self.output_path)
                try:
                    with self.assertRaises(ValueError):
                        writer.write_push_pop(command, segment, index)
                finally:
                    writer.close()
                self.assertEqual(self.output_path.read_text(), "")


if __name__ == "__main__":
    unittest.main()
