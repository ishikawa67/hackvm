from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from assembler.assembler import assemble, main


class TestAssembler(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.source = Path(directory.name) / "Program.asm"
        self.output = self.source.with_suffix(".hack")

    def write_source(self, contents):
        self.source.write_text(contents, encoding="utf-8")

    def test_cli_outputs_machine_code_next_to_input(self):
        self.write_source("@2\nD=A\n@32767\nMD=D+M;JNE\n")
        main([str(self.source)])
        self.assertEqual(
            self.output.read_bytes(),
            b"0000000000000010\n1110110000010000\n0111111111111111\n1111000010011101\n",
        )

    def test_two_passes_resolve_forward_and_backward_labels_and_variables(self):
        self.write_source("""
            // These labels both refer to ROM 0.
            (START)
            (AGAIN)
            @END
            0;JMP
            @counter
            M=1
            @total
            @counter
            (END) // Every label consumes zero words.
            @END
            @AGAIN
            @R15
            @SCREEN
        """)
        self.assertEqual(assemble(self.source), self.output)
        self.assertEqual(self.output.read_text(encoding="ascii").splitlines(), [
            "0000000000000110", "1110101010000111", "0000000000010000",
            "1110111111001000", "0000000000010001", "0000000000010000",
            "0000000000000110", "0000000000000000", "0000000000001111",
            "0100000000000000",
        ])

    def test_invalid_input_does_not_overwrite_output(self):
        self.output.write_text("previous\n", encoding="ascii")
        for command in ("@32768", "D=Q", "(SP)", "(LOOP)\n(LOOP)"):
            with self.subTest(command=command):
                self.write_source(f"@0\n{command}\n")
                with self.assertRaisesRegex(ValueError, r"Program\.asm:[23]:"):
                    assemble(self.source)
                self.assertEqual(self.output.read_text(encoding="ascii"), "previous\n")

    def test_empty_program_produces_empty_output(self):
        self.write_source("// comment\n\n")
        assemble(self.source)
        self.assertEqual(self.output.read_bytes(), b"")
