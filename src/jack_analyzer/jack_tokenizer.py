import re


class JackTokenizer:

    SYMBOLS = "{}()[].,;+-*/&|<>=~"
    KEYWORDS = {
    "class", "constructor", "function", "method",
    "field", "static", "var", "int", "char",
    "boolean", "void", "true", "false", "null",
    "this", "let", "do", "if", "else", "while",
    "return"
    }

    def __init__(self, source):
        pattern = r'"[^"\n]*"|[{}()\[\].,;+\-*/&|<>=~]|[^\s{}()\[\].,;+\-*/&|<>=~"]+|"'
        # 文字列定数を一時的に保護しながらコメントを除去する
        source = re.sub(
            r'"[^"\n]*"|//[^\n]*|/\*.*?\*/',
            lambda match: match.group(0)
            if match.group(0).startswith('"')
            else " ",
            source,
            flags=re.DOTALL,
        )
        self.tokens = re.findall(pattern, source)
        if '"' in self.tokens:
            raise ValueError("Unterminated string constant")
        self.position = -1
        self.current_token = None

    def has_more_tokens(self):
        return self.position + 1 < len(self.tokens)

    def advance(self):
        if self.has_more_tokens():
            self.position += 1
            self.current_token = self.tokens[self.position]

    def token_type(self):
        if self.current_token in self.KEYWORDS:
            return "KEYWORD"
        if self.current_token.startswith('"'):
            return "STRING_CONST"
        if self.current_token.isdigit():
            return "INT_CONST"
        if self.current_token in self.SYMBOLS:
            return "SYMBOL"
        if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", self.current_token):
            return "IDENTIFIER"

        raise ValueError(f"Invalid token: {self.current_token}")

    def keyword(self):
        return self.current_token

    def identifier(self):
        return self.current_token

    def int_val(self):
        value = int(self.current_token)
        if not 0 <= value <= 32767:
            raise ValueError("Integer constant must be between 0 and 32767")
        return value

    def symbol(self):
        return self.current_token

    def string_val(self):
        return self.current_token[1:-1]

    def to_xml(self):
        lines = ["<tokens>"]

        for token in self.tokens:
            if token in self.KEYWORDS:
                tag = "keyword"
                value = token
            elif token in self.SYMBOLS:
                tag = "symbol"
                value = token
            elif token.startswith('"'):
                tag = "stringConstant"
                value = token[1:-1]
            elif token.isdigit():
                tag = "integerConstant"
                value = token
            else:
                tag = "identifier"
                value = token

            value = (
                value
                .replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
            )

            lines.append(f"<{tag}> {value} </{tag}>")

        lines.append("</tokens>")

        return "\n".join(lines) + "\n"