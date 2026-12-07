import unittest
from io import StringIO

from jack_compiler.vm_writer import VMWriter


class TestVMWriter(unittest.TestCase):

    def test_write_push(self):
        output = StringIO()
        writer = VMWriter(output)

        writer.write_push("constant", 10)

        self.assertEqual(output.getvalue(), "push constant 10\n")

    def test_write_pop(self):
        output = StringIO()
        writer = VMWriter(output)

        writer.write_pop("local", 2)

        self.assertEqual(output.getvalue(), "pop local 2\n")

    def test_write_arithmetic(self):
        for command in ("add", "sub", "neg", "eq", "gt", "lt", "and", "or", "not"):
            with self.subTest(command=command):
                output = StringIO()
                writer = VMWriter(output)

                writer.write_arithmetic(command)

                self.assertEqual(output.getvalue(), f"{command}\n")

    def test_write_branch_commands_in_order(self):
        output = StringIO()
        writer = VMWriter(output)

        writer.write_label("LOOP")
        writer.write_if("END")
        writer.write_goto("LOOP")
        writer.write_label("END")

        self.assertEqual(
            output.getvalue(),
            "label LOOP\nif-goto END\ngoto LOOP\nlabel END\n",
        )

    def test_write_function_commands_in_order(self):
        output = StringIO()
        writer = VMWriter(output)

        writer.write_function("Main.run", 2)
        writer.write_call("Math.multiply", 2)
        writer.write_return()

        self.assertEqual(
            output.getvalue(),
            "function Main.run 2\ncall Math.multiply 2\nreturn\n",
        )

    def test_close_closes_output_stream(self):
        output = StringIO()

        VMWriter(output).close()

        self.assertTrue(output.closed)
