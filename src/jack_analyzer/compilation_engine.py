from contextlib import contextmanager
from xml.sax.saxutils import escape


class CompilationEngine:
    _types = {"int", "char", "boolean"}
    _operators = set("+-*/&|<>=")
    _tags = {
        "KEYWORD": "keyword", "SYMBOL": "symbol", "IDENTIFIER": "identifier",
        "INT_CONST": "integerConstant", "STRING_CONST": "stringConstant",
    }

    def __init__(self, tokenizer):
        self.tokenizer = tokenizer
        self._lines = []
        self._depth = 0
        self._at_end = False

    @property
    def _current(self):
        return None if self._at_end else self.tokenizer.current_token

    def _advance(self):
        if self.tokenizer.has_more_tokens():
            self.tokenizer.advance()
        else:
            self._at_end = True

    def _emit(self, line):
        self._lines.append("  " * self._depth + line)

    @contextmanager
    def _element(self, tag):
        self._emit(f"<{tag}>")
        self._depth += 1
        try:
            yield
        finally:
            self._depth -= 1
        self._emit(f"</{tag}>")

    def _take(self, expected=None, *, kind=None, advance=True):
        token = self._current
        if token is None:
            raise ValueError(f"Expected {expected or kind or 'token'}, got end of input")
        actual = self.tokenizer.token_type()
        if (expected is not None and token != expected) or (kind and actual != kind):
            raise ValueError(f"Expected {expected or kind!r}, got {token!r}")
        value = token
        if actual == "INT_CONST":
            self.tokenizer.int_val()
        elif actual == "STRING_CONST":
            value = self.tokenizer.string_val()
        tag = self._tags[actual]
        self._emit(f"<{tag}> {escape(value)} </{tag}>")
        if advance:
            self._advance()

    def _identifier(self):
        self._take(kind="IDENTIFIER")

    def _type(self, *, allow_void=False):
        if self._current in self._types or (allow_void and self._current == "void"):
            self._take()
        else:
            self._identifier()

    def compile_class(self):
        self._lines = []
        self._advance()
        with self._element("class"):
            self._take("class")
            self._identifier()
            self._take("{")
            while self._current in {"static", "field"}:
                self._class_var_dec()
                self._advance()
            while self._current in {"constructor", "function", "method"}:
                self._subroutine()
            self._take("}")
        if self._current is not None:
            raise ValueError(f"Unexpected token after class: {self._current!r}")
        return "\n".join(self._lines) + "\n"

    def compile_class_var_dec(self):
        self._lines = []
        self._class_var_dec()
        return "\n".join(self._lines)

    def _class_var_dec(self):
        with self._element("classVarDec"):
            if self._current not in {"static", "field"}:
                raise ValueError(f"Expected static or field, got {self._current!r}")
            self._take()
            self._variable_names()
            self._take(";", advance=False)

    def _variable_names(self):
        self._type()
        self._identifier()
        while self._current == ",":
            self._take(",")
            self._identifier()

    def _subroutine(self):
        with self._element("subroutineDec"):
            self._take()
            self._type(allow_void=True)
            self._identifier()
            self._take("(")
            with self._element("parameterList"):
                self._comma_list(self._parameter)
            self._take(")")
            with self._element("subroutineBody"):
                self._take("{")
                while self._current == "var":
                    with self._element("varDec"):
                        self._take("var")
                        self._variable_names()
                        self._take(";")
                self._statements()
                self._take("}")

    def _parameter(self):
        self._type()
        self._identifier()

    def _comma_list(self, parse_item):
        if self._current != ")":
            parse_item()
            while self._current == ",":
                self._take(",")
                parse_item()

    def _statements(self):
        parsers = {
            "let": self._let, "if": self._if, "while": self._while,
            "do": self._do, "return": self._return,
        }
        with self._element("statements"):
            while self._current in parsers:
                parsers[self._current]()

    def _let(self):
        with self._element("letStatement"):
            self._take("let")
            self._identifier()
            if self._current == "[":
                self._delimited_expression("[", "]")
            self._take("=")
            self._expression()
            self._take(";")

    def _if(self):
        with self._element("ifStatement"):
            self._take("if")
            self._delimited_expression("(", ")")
            self._block()
            if self._current == "else":
                self._take("else")
                self._block()

    def _while(self):
        with self._element("whileStatement"):
            self._take("while")
            self._delimited_expression("(", ")")
            self._block()

    def _block(self):
        self._take("{")
        self._statements()
        self._take("}")

    def _do(self):
        with self._element("doStatement"):
            self._take("do")
            self._identifier()
            self._call_suffix()
            self._take(";")

    def _return(self):
        with self._element("returnStatement"):
            self._take("return")
            if self._current != ";":
                self._expression()
            self._take(";")

    def _expression(self):
        with self._element("expression"):
            self._term()
            while self._current in self._operators:
                self._take()
                self._term()

    def _term(self):
        with self._element("term"):
            token = self._current
            if token is None:
                raise ValueError("Expected term, got end of input")
            kind = self.tokenizer.token_type()
            if token in {"-", "~"}:
                self._take()
                self._term()
            elif token == "(":
                self._delimited_expression("(", ")")
            elif kind == "IDENTIFIER":
                self._identifier()
                if self._current == "[":
                    self._delimited_expression("[", "]")
                elif self._current in {"(", "."}:
                    self._call_suffix()
            elif kind in {"INT_CONST", "STRING_CONST"} or token in {"true", "false", "null", "this"}:
                self._take()
            else:
                raise ValueError(f"Expected term, got {token!r}")

    def _delimited_expression(self, opening, closing):
        self._take(opening)
        self._expression()
        self._take(closing)

    def _call_suffix(self):
        if self._current == ".":
            self._take(".")
            self._identifier()
        self._take("(")
        with self._element("expressionList"):
            self._comma_list(self._expression)
        self._take(")")
