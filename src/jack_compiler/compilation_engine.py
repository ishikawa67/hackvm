from .symbol_table import SymbolTable


class CompilationEngine:
    _TYPES = {"int", "char", "boolean"}
    _SUBROUTINES = {"constructor", "function", "method"}
    _SEGMENTS = {"static": "static", "field": "this", "arg": "argument", "var": "local"}
    _BINARY = {
        "+": "add", "-": "sub", "&": "and", "|": "or",
        "<": "lt", ">": "gt", "=": "eq",
    }
    _MATH = {"*": "Math.multiply", "/": "Math.divide"}
    _UNARY = {"-": "neg", "~": "not"}

    def __init__(self, tokenizer, vm_writer):
        self._tokenizer = tokenizer
        self._vm_writer = vm_writer
        self._symbol_table = SymbolTable()
        self._current = None
        self._class_name = None
        self._label_index = 0

    def _advance(self):
        self._current = None
        if self._tokenizer.has_more_tokens():
            self._tokenizer.advance()
            self._current = self._tokenizer.current_token

    def _take(self, expected=None, *, token_type=None):
        token = self._current
        if token is None:
            raise ValueError(f"Expected {expected or token_type or 'token'}, got end of input")
        if expected is not None and token != expected:
            raise ValueError(f"Expected {expected!r}, got {token!r}")
        if token_type is not None and self._tokenizer.token_type() != token_type:
            raise ValueError(f"Expected {token_type}, got {token!r}")
        self._advance()
        return token

    def _identifier(self):
        return self._take(token_type="IDENTIFIER")

    def _type(self, *, allow_void=False):
        if self._current in self._TYPES or (allow_void and self._current == "void"):
            return self._take()
        return self._identifier()

    def compile_class(self):
        self._advance()
        self._take("class")
        self._class_name = self._identifier()
        self._take("{")
        while self._current in {"static", "field"}:
            self.compile_class_var_dec()
        while self._current in self._SUBROUTINES:
            self.compile_subroutine()
        self._take("}")
        if self._current is not None:
            raise ValueError(f"Unexpected token after class: {self._current!r}")

    def compile_class_var_dec(self):
        self._compile_variable_declaration(self._take())

    def compile_subroutine(self):
        kind = self._take()
        self._type(allow_void=True)
        name = self._identifier()
        self._symbol_table.start_subroutine()
        self._label_index = 0
        if kind == "method":
            self._symbol_table.define("this", self._class_name, "arg")

        self._take("(")
        self.compile_parameter_list()
        self._take(")")
        self._take("{")
        while self._current == "var":
            self.compile_var_dec()

        self._write_subroutine_prologue(kind, name)
        self.compile_statements()
        self._take("}")

    def _write_subroutine_prologue(self, kind, name):
        writer = self._vm_writer
        local_count = self._symbol_table.var_count("var")
        writer.write_function(f"{self._class_name}.{name}", local_count)
        if kind == "constructor":
            writer.write_push("constant", self._symbol_table.var_count("field"))
            writer.write_call("Memory.alloc", 1)
            writer.write_pop("pointer", 0)
        elif kind == "method":
            writer.write_push("argument", 0)
            writer.write_pop("pointer", 0)

    def compile_parameter_list(self):
        if self._current == ")":
            return
        while True:
            type_name = self._type()
            self._symbol_table.define(self._identifier(), type_name, "arg")
            if self._current != ",":
                return
            self._take(",")

    def compile_var_dec(self):
        self._compile_variable_declaration(self._take("var"))

    def _compile_variable_declaration(self, kind):
        type_name = self._type()
        while True:
            self._symbol_table.define(self._identifier(), type_name, kind)
            if self._current != ",":
                break
            self._take(",")
        self._take(";")

    def compile_statements(self):
        statements = {
            "let": self.compile_let, "if": self.compile_if, "while": self.compile_while,
            "do": self.compile_do, "return": self.compile_return,
        }
        while self._current in statements:
            statements[self._current]()

    def _variable_location(self, name):
        try:
            kind = self._symbol_table.kind_of(name)
        except KeyError:
            raise ValueError(f"Undefined variable: {name}") from None
        return self._SEGMENTS[kind], self._symbol_table.index_of(name)

    def compile_let(self):
        self._take("let")
        name = self._identifier()
        location = self._variable_location(name)
        writer = self._vm_writer
        indexed = self._current == "["
        if indexed:
            self._compile_array_address(location)

        self._take("=")
        self.compile_expression()
        self._take(";")
        if indexed:
            writer.write_pop("temp", 0)
            writer.write_pop("pointer", 1)
            writer.write_push("temp", 0)
            writer.write_pop("that", 0)
        else:
            writer.write_pop(*location)

    def _label_suffix(self):
        suffix = self._label_index
        self._label_index += 1
        return suffix

    def compile_if(self):
        self._take("if")
        suffix = self._label_suffix()
        true_label = f"IF_TRUE{suffix}"
        false_label = f"IF_FALSE{suffix}"
        end_label = f"IF_END{suffix}"
        writer = self._vm_writer

        self._compile_parenthesized_expression()
        writer.write_if(true_label)
        writer.write_goto(false_label)
        writer.write_label(true_label)
        self._compile_block()
        if self._current == "else":
            writer.write_goto(end_label)
            writer.write_label(false_label)
            self._take("else")
            self._compile_block()
            writer.write_label(end_label)
        else:
            writer.write_label(false_label)

    def compile_while(self):
        self._take("while")
        suffix = self._label_suffix()
        test_label = f"WHILE_EXP{suffix}"
        body_label = f"WHILE_BODY{suffix}"
        end_label = f"WHILE_END{suffix}"
        writer = self._vm_writer

        writer.write_label(test_label)
        self._compile_parenthesized_expression()
        writer.write_if(body_label)
        writer.write_goto(end_label)
        writer.write_label(body_label)
        self._compile_block()
        writer.write_goto(test_label)
        writer.write_label(end_label)

    def _compile_block(self):
        self._take("{")
        self.compile_statements()
        self._take("}")

    def compile_do(self):
        self._take("do")
        self._compile_call(self._identifier())
        self._take(";")
        self._vm_writer.write_pop("temp", 0)

    def compile_return(self):
        self._take("return")
        if self._current == ";":
            self._vm_writer.write_push("constant", 0)
        else:
            self.compile_expression()
        self._take(";")
        self._vm_writer.write_return()

    def compile_expression(self):
        self.compile_term()
        while self._current in self._BINARY or self._current in self._MATH:
            operator = self._take()
            self.compile_term()
            if operator in self._MATH:
                self._vm_writer.write_call(self._MATH[operator], 2)
            else:
                self._vm_writer.write_arithmetic(self._BINARY[operator])

    def compile_term(self):
        token = self._current
        if token is None:
            raise ValueError("Expected term, got end of input")
        token_type = self._tokenizer.token_type()
        writer = self._vm_writer

        if token in self._UNARY:
            self._take()
            self.compile_term()
            writer.write_arithmetic(self._UNARY[token])
        elif token == "(":
            self._compile_parenthesized_expression()
        elif token_type == "INT_CONST":
            value = self._tokenizer.int_val()
            self._take()
            writer.write_push("constant", value)
        elif token_type == "STRING_CONST":
            self._compile_string()
        elif token in {"true", "false", "null", "this"}:
            self._take()
            if token == "this":
                writer.write_push("pointer", 0)
            else:
                writer.write_push("constant", 0)
                if token == "true":
                    writer.write_arithmetic("not")
        elif token_type == "IDENTIFIER":
            self._compile_identifier_term(self._identifier())
        else:
            raise ValueError(f"Expected term, got {token!r}")

    def _compile_identifier_term(self, name):
        if self._current in {"(", "."}:
            self._compile_call(name)
            return
        location = self._variable_location(name)
        if self._current == "[":
            self._compile_array_address(location)
            self._vm_writer.write_pop("pointer", 1)
            self._vm_writer.write_push("that", 0)
        else:
            self._vm_writer.write_push(*location)

    def _compile_string(self):
        value = self._tokenizer.string_val()
        self._take()
        writer = self._vm_writer
        writer.write_push("constant", len(value))
        writer.write_call("String.new", 1)
        for character in value:
            code = ord(character)
            if code > 32767:
                raise ValueError(f"Character outside the Jack VM constant range: {character!r}")
            writer.write_push("constant", code)
            writer.write_call("String.appendChar", 2)

    def _compile_parenthesized_expression(self):
        self._take("(")
        self.compile_expression()
        self._take(")")

    def _compile_array_address(self, location):
        self._vm_writer.write_push(*location)
        self._take("[")
        self.compile_expression()
        self._take("]")
        self._vm_writer.write_arithmetic("add")

    def _compile_call(self, name):
        writer = self._vm_writer
        receiver_count = 0
        if self._current == ".":
            self._take(".")
            subroutine = self._identifier()
            try:
                class_name = self._symbol_table.type_of(name)
            except KeyError:
                class_name = name
            else:
                writer.write_push(*self._variable_location(name))
                receiver_count = 1
        else:
            class_name, subroutine = self._class_name, name
            writer.write_push("pointer", 0)
            receiver_count = 1

        self._take("(")
        argument_count = self.compile_expression_list()
        self._take(")")
        writer.write_call(f"{class_name}.{subroutine}", argument_count + receiver_count)

    def compile_expression_list(self):
        count = 0
        if self._current == ")":
            return count
        while True:
            self.compile_expression()
            count += 1
            if self._current != ",":
                return count
            self._take(",")
