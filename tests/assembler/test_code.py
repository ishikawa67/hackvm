import unittest

from assembler.code import Code


class TestCode(unittest.TestCase):
    def test_all_comp_mnemonics(self):
        expected = {
            "0": "0101010", "1": "0111111", "-1": "0111010",
            "D": "0001100", "A": "0110000", "!D": "0001101", "!A": "0110001",
            "-D": "0001111", "-A": "0110011", "D+1": "0011111", "A+1": "0110111",
            "D-1": "0001110", "A-1": "0110010", "D+A": "0000010", "D-A": "0010011",
            "A-D": "0000111", "D&A": "0000000", "D|A": "0010101",
            "M": "1110000", "!M": "1110001", "-M": "1110011",
            "M+1": "1110111", "M-1": "1110010", "D+M": "1000010",
            "D-M": "1010011", "M-D": "1000111", "D&M": "1000000", "D|M": "1010101",
        }
        for mnemonic, bits in expected.items():
            with self.subTest(mnemonic=mnemonic):
                self.assertEqual(Code.comp(mnemonic), bits)

    def test_all_dest_mnemonics(self):
        for index, mnemonic in enumerate(("", "M", "D", "MD", "A", "AM", "AD", "AMD")):
            with self.subTest(mnemonic=mnemonic):
                self.assertEqual(Code.dest(mnemonic), f"{index:03b}")

    def test_all_jump_mnemonics(self):
        for index, mnemonic in enumerate(("", "JGT", "JEQ", "JGE", "JLT", "JNE", "JLE", "JMP")):
            with self.subTest(mnemonic=mnemonic):
                self.assertEqual(Code.jump(mnemonic), f"{index:03b}")

    def test_invalid_mnemonics(self):
        for encode, mnemonic in ((Code.comp, "A+M"), (Code.dest, "MM"), (Code.jump, "JXX")):
            with self.subTest(mnemonic=mnemonic):
                with self.assertRaises(ValueError):
                    encode(mnemonic)

    def test_a_instruction_boundaries(self):
        self.assertEqual(Code.a_instruction(0), "0000000000000000")
        self.assertEqual(Code.a_instruction(32767), "0111111111111111")
        for address in (-1, 32768):
            with self.subTest(address=address):
                with self.assertRaises(ValueError):
                    Code.a_instruction(address)

    def test_comp_m_or_d(self):
        self.assertEqual(Code.comp("M|D"), "1010101")

    def test_comp_m_and_d(self):
        self.assertEqual(Code.comp("M&D"), "1000000")