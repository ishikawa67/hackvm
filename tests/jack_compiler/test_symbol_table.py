import unittest

from jack_compiler.symbol_table import SymbolTable


class TestSymbolTable(unittest.TestCase):

    def test_var_count_returns_zero_initially(self):
        symbol_table = SymbolTable()

        self.assertEqual(symbol_table.var_count("static"), 0)
        self.assertEqual(symbol_table.var_count("field"), 0)
        self.assertEqual(symbol_table.var_count("arg"), 0)
        self.assertEqual(symbol_table.var_count("var"), 0)

    def test_define_field_variable(self):
        symbol_table = SymbolTable()

        symbol_table.define("count", "int", "field")

        self.assertEqual(symbol_table.var_count("field"), 1)

    def test_define_multiple_field_variables(self):
        symbol_table = SymbolTable()

        symbol_table.define("width", "int", "field")
        symbol_table.define("height", "int", "field")
        symbol_table.define("visible", "boolean", "field")

        self.assertEqual(symbol_table.var_count("field"), 3)

    def test_index_of_returns_variable_index(self):
        symbol_table = SymbolTable()

        symbol_table.define("width", "int", "field")
        symbol_table.define("height", "int", "field")

        self.assertEqual(symbol_table.index_of("height"), 1)

    def test_kind_of_returns_variable_kind(self):
        symbol_table = SymbolTable()

        symbol_table.define("count", "int", "field")

        self.assertEqual(symbol_table.kind_of("count"), "field")

    def test_type_of_returns_variable_type(self):
        symbol_table = SymbolTable()

        symbol_table.define("count", "int", "field")

        self.assertEqual(symbol_table.type_of("count"), "int")

    def test_start_subroutine_resets_arg_and_var_counts(self):
        symbol_table = SymbolTable()

        symbol_table.define("count", "int", "field")
        symbol_table.define("arg1", "int", "arg")
        symbol_table.define("local1", "int", "var")

        symbol_table.start_subroutine()

        self.assertEqual(symbol_table.var_count("static"), 0)
        self.assertEqual(symbol_table.var_count("field"), 1)
        self.assertEqual(symbol_table.var_count("arg"), 0)
        self.assertEqual(symbol_table.var_count("var"), 0)

    def test_subroutine_scope_takes_precedence_over_class_scope(self):
        symbol_table = SymbolTable()

        symbol_table.define("count", "int", "field")
        symbol_table.start_subroutine()
        symbol_table.define("count", "boolean", "var")

        self.assertEqual(symbol_table.type_of("count"), "boolean")
        self.assertEqual(symbol_table.kind_of("count"), "var")
        self.assertEqual(symbol_table.index_of("count"), 0)

    def test_lookup_undefined_variable_raises_key_error(self):
        symbol_table = SymbolTable()

        with self.assertRaises(KeyError):
            symbol_table.type_of("unknown")

    def test_argument_and_local_variable_have_separate_indexes(self):
        symbol_table = SymbolTable()

        symbol_table.start_subroutine()

        symbol_table.define("x", "int", "arg")
        symbol_table.define("y", "int", "arg")
        symbol_table.define("result", "int", "var")

        self.assertEqual(symbol_table.index_of("x"), 0)
        self.assertEqual(symbol_table.index_of("y"), 1)
        self.assertEqual(symbol_table.index_of("result"), 0)

    def test_start_subroutine_resets_indexes_for_next_subroutine(self):
        symbol_table = SymbolTable()

        # first()
        symbol_table.start_subroutine()
        symbol_table.define("x", "int", "arg")
        symbol_table.define("a", "int", "var")

        self.assertEqual(symbol_table.index_of("x"), 0)
        self.assertEqual(symbol_table.index_of("a"), 0)

        # second()
        symbol_table.start_subroutine()
        symbol_table.define("y", "int", "arg")
        symbol_table.define("z", "int", "arg")
        symbol_table.define("b", "int", "var")
        symbol_table.define("c", "int", "var")

        self.assertEqual(symbol_table.index_of("y"), 0)
        self.assertEqual(symbol_table.index_of("z"), 1)
        self.assertEqual(symbol_table.index_of("b"), 0)
        self.assertEqual(symbol_table.index_of("c"), 1)

    def test_static_and_field_variables_have_separate_indexes(self):
        symbol_table = SymbolTable()

        symbol_table.define("total", "int", "static")
        symbol_table.define("count", "int", "static")
        symbol_table.define("width", "int", "field")
        symbol_table.define("height", "int", "field")

        self.assertEqual(symbol_table.index_of("total"), 0)
        self.assertEqual(symbol_table.index_of("count"), 1)
        self.assertEqual(symbol_table.index_of("width"), 0)
        self.assertEqual(symbol_table.index_of("height"), 1)

    def test_class_scope_variables_survive_subroutine_restart(self):
        symbol_table = SymbolTable()

        symbol_table.define("count", "int", "field")
        symbol_table.define("total", "int", "static")

        symbol_table.start_subroutine()
        symbol_table.define("x", "int", "var")

        symbol_table.start_subroutine()
        symbol_table.define("y", "int", "var")

        self.assertEqual(symbol_table.type_of("count"), "int")
        self.assertEqual(symbol_table.kind_of("count"), "field")
        self.assertEqual(symbol_table.index_of("count"), 0)

        self.assertEqual(symbol_table.type_of("total"), "int")
        self.assertEqual(symbol_table.kind_of("total"), "static")
        self.assertEqual(symbol_table.index_of("total"), 0)