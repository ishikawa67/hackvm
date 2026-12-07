import unittest
from io import StringIO

from jack_analyzer.jack_tokenizer import JackTokenizer
from jack_compiler.vm_writer import VMWriter
from jack_compiler.compilation_engine import CompilationEngine


class TestCompilationEngine(unittest.TestCase):

    def compile_source(self, source):
        output = StringIO()
        CompilationEngine(JackTokenizer(source), VMWriter(output)).compile_class()
        return output.getvalue().splitlines()

    def test_compile_empty_class(self):
        source = "class Main {}"

        tokenizer = JackTokenizer(source)
        output = StringIO()
        vm_writer = VMWriter(output)

        engine = CompilationEngine(tokenizer, vm_writer)
        engine.compile_class()

        self.assertEqual(output.getvalue(), "")

    def test_constructor_method_and_function_use_distinct_scopes(self):
        self.assertEqual(self.compile_source("""
            class Box {
                field int first, second;
                static int count;
                constructor Box new(int value) {
                    let first = value;
                    let count = count + 1;
                    return this;
                }
                method int get(int first) {
                    var int result, spare;
                    let result = first + second;
                    return result;
                }
                function int identity(int value) {
                    return value;
                }
            }
        """), [
            "function Box.new 0", "push constant 2", "call Memory.alloc 1",
            "pop pointer 0", "push argument 0", "pop this 0",
            "push static 0", "push constant 1", "add", "pop static 0",
            "push pointer 0", "return",
            "function Box.get 2", "push argument 0", "pop pointer 0",
            "push argument 1", "push this 1", "add", "pop local 0",
            "push local 0", "return",
            "function Box.identity 0", "push argument 0", "return",
        ])

    def test_array_assignment_preserves_address_across_rhs_array_read(self):
        self.assertEqual(self.compile_source("""
            class Copy {
                function void item(Array dst, Array src, int i) {
                    let dst[i] = -(src[i] * 2);
                    return;
                }
            }
        """), [
            "function Copy.item 0", "push argument 0", "push argument 2", "add",
            "push argument 1", "push argument 2", "add", "pop pointer 1",
            "push that 0", "push constant 2", "call Math.multiply 2", "neg",
            "pop temp 0", "pop pointer 1", "push temp 0", "pop that 0",
            "push constant 0", "return",
        ])

    def test_calls_include_receiver_only_for_methods(self):
        self.assertEqual(self.compile_source("""
            class Main {
                method int run(Box box) {
                    do log();
                    do Output.printString("Hi");
                    return box.get(8 / 2, null);
                }
                method void log() { return; }
            }
        """), [
            "function Main.run 0", "push argument 0", "pop pointer 0",
            "push pointer 0", "call Main.log 1", "pop temp 0",
            "push constant 2", "call String.new 1",
            "push constant 72", "call String.appendChar 2",
            "push constant 105", "call String.appendChar 2",
            "call Output.printString 1", "pop temp 0",
            "push argument 1", "push constant 8", "push constant 2",
            "call Math.divide 2", "push constant 0", "call Box.get 3", "return",
            "function Main.log 0", "push argument 0", "pop pointer 0",
            "push constant 0", "return",
        ])

    def test_nested_control_flow_has_distinct_labels(self):
        commands = self.compile_source("""
            class Main {
                function void run(int n) {
                    while (n > 0) {
                        if (n = 1) { let n = 0; }
                        else { let n = n - 1; }
                        if (false) { return; }
                    }
                    return;
                }
            }
        """)
        self.assertEqual(commands, [
            "function Main.run 0", "label WHILE_EXP0",
            "push argument 0", "push constant 0", "gt",
            "if-goto WHILE_BODY0", "goto WHILE_END0", "label WHILE_BODY0",
            "push argument 0", "push constant 1", "eq",
            "if-goto IF_TRUE1", "goto IF_FALSE1", "label IF_TRUE1",
            "push constant 0", "pop argument 0", "goto IF_END1",
            "label IF_FALSE1", "push argument 0", "push constant 1", "sub",
            "pop argument 0", "label IF_END1",
            "push constant 0", "if-goto IF_TRUE2", "goto IF_FALSE2",
            "label IF_TRUE2", "push constant 0", "return", "label IF_FALSE2",
            "goto WHILE_EXP0", "label WHILE_END0", "push constant 0", "return",
        ])

    def test_rejects_invalid_syntax_and_undefined_variable(self):
        with self.assertRaisesRegex(ValueError, "end of input"):
            self.compile_source("class Main {")
        with self.assertRaisesRegex(ValueError, "Undefined variable: unknown"):
            self.compile_source("class Main { function int run() { return unknown; } }")
