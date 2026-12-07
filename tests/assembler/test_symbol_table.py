import unittest

from assembler.symbol_table import SymbolTable


class TestSymbolTable(unittest.TestCase):
    def test_predefined_symbols(self):
        table = SymbolTable()
        expected = {
            "SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4,
            "SCREEN": 16384, "KBD": 24576,
        }
        expected.update({f"R{index}": index for index in range(16)})
        for symbol, address in expected.items():
            with self.subTest(symbol=symbol):
                self.assertTrue(table.contains(symbol))
                self.assertEqual(table.get_address(symbol), address)

    def test_add_entry_and_lookup(self):
        table = SymbolTable()
        self.assertFalse(table.contains("LOOP"))
        with self.assertRaises(KeyError):
            table.get_address("LOOP")
        table.add_entry("LOOP", 23)
        self.assertTrue(table.contains("LOOP"))
        self.assertEqual(table.get_address("LOOP"), 23)

    def test_first_use_allocates_variables_and_preserves_existing_symbols(self):
        table = SymbolTable()
        table.add_entry("LOOP", 42)
        self.assertEqual(table.resolve("LOOP"), 42)
        self.assertEqual(table.resolve("SCREEN"), 16384)
        self.assertEqual(table.resolve("counter"), 16)
        self.assertEqual(table.resolve("sum"), 17)
        self.assertEqual(table.resolve("counter"), 16)
        self.assertEqual(table.get_address("sum"), 17)
        self.assertEqual(SymbolTable().resolve("new"), 16)

    def test_cannot_redefine_predefined_or_user_symbol(self):
        table = SymbolTable()
        table.add_entry("LOOP", 0)
        for symbol in ("SP", "LOOP"):
            with self.subTest(symbol=symbol):
                with self.assertRaises(ValueError):
                    table.add_entry(symbol, 4)
                self.assertEqual(table.get_address(symbol), 0)
