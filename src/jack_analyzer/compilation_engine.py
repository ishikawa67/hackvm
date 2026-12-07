class CompilationEngine:

    def __init__(self, tokenizer):
        self.tokenizer = tokenizer

    def compile_class(self):
        lines = ["<class>"]

        # class
        self.tokenizer.advance()
        lines.append("  <keyword> class </keyword>")

        # className
        self.tokenizer.advance()
        lines.append(
            f"  <identifier> {self.tokenizer.identifier()} </identifier>"
        )

        # {
        self.tokenizer.advance()
        lines.append("  <symbol> { </symbol>")

        # classVarDec*
        self.tokenizer.advance()

        while self.tokenizer.keyword() in ("static", "field"):
            declaration = self.compile_class_var_dec()

            lines.extend(declaration.splitlines())

            self.tokenizer.advance()

        # }
        lines.append("  <symbol> } </symbol>")

        lines.append("</class>")

        return "\n".join(lines) + "\n"

    def compile_class_var_dec(self):
        lines = ["<classVarDec>"]

        # static または field
        keyword = self.tokenizer.keyword()
        lines.append(f"  <keyword> {keyword} </keyword>")

        # 型
        self.tokenizer.advance()
        if self.tokenizer.token_type() == "KEYWORD":
            type_name = self.tokenizer.keyword()
            lines.append(f"  <keyword> {type_name} </keyword>")
        else:
            type_name = self.tokenizer.identifier()
            lines.append(f"  <identifier> {type_name} </identifier>")

        # 変数名
        self.tokenizer.advance()
        lines.append(
            f"  <identifier> {self.tokenizer.identifier()} </identifier>"
        )

        # ;
        self.tokenizer.advance()
        lines.append("  <symbol> ; </symbol>")

        lines.append("</classVarDec>")

        return "\n".join(lines)