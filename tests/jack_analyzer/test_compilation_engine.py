
import unittest
from xml.etree import ElementTree

from jack_analyzer.jack_tokenizer import JackTokenizer
from jack_analyzer.compilation_engine import CompilationEngine


class TestCompilationEngine(unittest.TestCase):

    def test_compile_empty_class(self):
        tokenizer = JackTokenizer("class Main {}")
        engine = CompilationEngine(tokenizer)

        actual = engine.compile_class()

        self.assertEqual(
            actual,
            "<class>\n"
            "  <keyword> class </keyword>\n"
            "  <identifier> Main </identifier>\n"
            "  <symbol> { </symbol>\n"
            "  <symbol> } </symbol>\n"
            "</class>\n"
        )

    def test_compile_class_with_different_name(self):
        tokenizer = JackTokenizer("class Square {}")
        engine = CompilationEngine(tokenizer)

        actual = engine.compile_class()

        self.assertIn(
            "<identifier> Square </identifier>",
            actual
        )

    def test_compile_class_with_static_variable(self):
        tokenizer = JackTokenizer("class Main { static int count; }")
        engine = CompilationEngine(tokenizer)

        actual = engine.compile_class()

        self.assertIn(
            "<classVarDec>",
            actual
        )

    def test_compile_class_with_field_variable(self):
        tokenizer = JackTokenizer("class Main { field int x; }")
        engine = CompilationEngine(tokenizer)

        actual = engine.compile_class()

        self.assertIn(
            "  <classVarDec>\n"
            "    <keyword> field </keyword>\n"
            "    <keyword> int </keyword>\n"
            "    <identifier> x </identifier>\n"
            "    <symbol> ; </symbol>\n"
            "  </classVarDec>",
            actual
        )

    def parse_class(self, source):
        return ElementTree.fromstring(
            CompilationEngine(JackTokenizer(source)).compile_class()
        )

    def test_declarations_and_subroutine_kinds(self):
        root = self.parse_class("""
            class Main {
                static int x, y;
                field Array data;
                constructor Main new(int size, Array values) {
                    var int i, j;
                    return this;
                }
                function void reset() { return; }
                method int size() { return 0; }
            }
        """)

        def values(elements):
            return [element.text.strip() for element in elements]

        self.assertEqual(values(root.findall("classVarDec/identifier")), [
            "x", "y", "Array", "data",
        ])
        routines = root.findall("subroutineDec")
        self.assertEqual(values([routine[0] for routine in routines]), [
            "constructor", "function", "method",
        ])
        self.assertEqual(values(routines[0].find("parameterList")), [
            "int", "size", ",", "Array", "values",
        ])
        self.assertEqual(values(routines[0].find("subroutineBody/varDec")), [
            "var", "int", "i", ",", "j", ";",
        ])
        self.assertEqual(len(routines[1].find("parameterList")), 0)

    def test_statements_and_nested_expressions(self):
        root = self.parse_class("""
            class Main {
                function void run(Array a, int i) {
                    let a[i] = -(a[i] + read());
                    while (i < 10) {
                        if (~false) { do Output.printString("<&>"); }
                        else { do update(i, null); }
                        if (true) {}
                        let i = i + 1;
                    }
                    return;
                }
            }
        """)
        statements = root.find("subroutineDec/subroutineBody/statements")
        self.assertEqual([statement.tag for statement in statements], [
            "letStatement", "whileStatement", "returnStatement",
        ])
        let = statements.find("letStatement")
        self.assertEqual(len(let.findall("expression")), 2)
        self.assertEqual(let.find(".//term/expressionList/..").findtext("identifier").strip(), "read")
        while_statement = statements.find("whileStatement")
        self.assertEqual(while_statement.findtext("expression/symbol").strip(), "<")
        branches = while_statement.find("statements/ifStatement").findall("statements")
        self.assertEqual(len(branches), 2)
        self.assertEqual(
            branches[0].findtext(".//stringConstant").strip(), "<&>"
        )
        self.assertEqual(len(branches[1].findall(".//expressionList/expression")), 2)
        self.assertIsNone(statements.find("returnStatement/expression"))

    def test_rejects_invalid_syntax(self):
        for source in (
            "class Main { field int x }",
            "class Main { function void run() { let x = ; } }",
            "class Main { function void run() { return;",
            "class Main {} class Extra {}",
        ):
            with self.subTest(source=source):
                with self.assertRaises(ValueError):
                    self.parse_class(source)

    def test_rejects_integer_constant_outside_jack_range(self):
        with self.assertRaisesRegex(ValueError, "32767"):
            self.parse_class("class Main { function int run() { return 32768; } }")

    def test_integer_boundaries_and_empty_elements(self):
        root = self.parse_class("""
            class Main {
                function int run() {
                    do tick();
                    if (0) {}
                    return 32767;
                }
            }
        """)
        routine = root.find("subroutineDec")
        self.assertEqual(len(routine.find("parameterList")), 0)
        statements = routine.find("subroutineBody/statements")
        self.assertEqual(len(statements.find("doStatement/expressionList")), 0)
        self.assertEqual(len(statements.find("ifStatement/statements")), 0)
        integers = statements.findall(".//integerConstant")
        self.assertEqual([node.text.strip() for node in integers], ["0", "32767"])

    def test_rejects_unterminated_string(self):
        for source in ('class Main {} "', 'class Main { function void run() { do print("text); } }'):
            with self.subTest(source=source):
                with self.assertRaisesRegex(ValueError, "Unterminated string"):
                    self.parse_class(source)
