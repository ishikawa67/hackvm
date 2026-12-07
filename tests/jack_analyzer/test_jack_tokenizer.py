import unittest

from jack_analyzer.jack_tokenizer import JackTokenizer


class TestJackTokenizer(unittest.TestCase):

    def test_keyword(self):
        tokenizer = JackTokenizer("let count = 1;")

        self.assertTrue(tokenizer.has_more_tokens())

        tokenizer.advance()

        self.assertEqual(tokenizer.token_type(), "KEYWORD")
        self.assertEqual(tokenizer.keyword(), "let")

    def test_identifier(self):
        tokenizer = JackTokenizer("let count = 1;")

        tokenizer.advance()  # let
        tokenizer.advance()  # count

        self.assertEqual(tokenizer.token_type(), "IDENTIFIER")
        self.assertEqual(tokenizer.identifier(), "count")

    def test_int_const(self):
        tokenizer = JackTokenizer("let count = 123;")

        tokenizer.advance()  # let
        tokenizer.advance()  # count
        tokenizer.advance()  # =
        tokenizer.advance()  # 123

        self.assertEqual(tokenizer.token_type(), "INT_CONST")
        self.assertEqual(tokenizer.int_val(), 123)

    def test_keyword_class(self):
        tokenizer = JackTokenizer("class Main {")

        tokenizer.advance()

        self.assertEqual(tokenizer.token_type(), "KEYWORD")
        self.assertEqual(tokenizer.keyword(), "class")

    def test_symbol(self):
        tokenizer = JackTokenizer("class Main {")

        tokenizer.advance()  # class
        tokenizer.advance()  # Main
        tokenizer.advance()  # {

        self.assertEqual(tokenizer.token_type(), "SYMBOL")
        self.assertEqual(tokenizer.symbol(), "{")

    def test_string_const(self):
        tokenizer = JackTokenizer('"Hello, Jack!"')

        tokenizer.advance()

        self.assertEqual(tokenizer.token_type(), "STRING_CONST")
        self.assertEqual(tokenizer.string_val(), "Hello, Jack!")

    def test_single_line_comment(self):
        tokenizer = JackTokenizer("let count = 1; // comment")

        tokens = []
        while tokenizer.has_more_tokens():
            tokenizer.advance()
            tokens.append(tokenizer.current_token)

        self.assertEqual(tokens, ["let", "count", "=", "1", ";"])


    def test_multi_line_comment(self):
        tokenizer = JackTokenizer("let /* comment */ count = 1;")

        tokens = []
        while tokenizer.has_more_tokens():
            tokenizer.advance()
            tokens.append(tokenizer.current_token)

        self.assertEqual(tokens, ["let", "count", "=", "1", ";"])

    def test_int_const_max_value(self):
        tokenizer = JackTokenizer("32767")

        tokenizer.advance()

        self.assertEqual(tokenizer.token_type(), "INT_CONST")
        self.assertEqual(tokenizer.int_val(), 32767)


    def test_int_const_out_of_range(self):
        tokenizer = JackTokenizer("32768")

        tokenizer.advance()

        with self.assertRaises(ValueError):
            tokenizer.int_val()

    def test_identifier_with_underscore_and_digits(self):
        tokenizer = JackTokenizer("_counter2")

        tokenizer.advance()

        self.assertEqual(tokenizer.token_type(), "IDENTIFIER")
        self.assertEqual(tokenizer.identifier(), "_counter2")

    def test_has_more_tokens(self):
        tokenizer = JackTokenizer("let count")

        self.assertTrue(tokenizer.has_more_tokens())

        tokenizer.advance()
        self.assertTrue(tokenizer.has_more_tokens())

        tokenizer.advance()
        self.assertFalse(tokenizer.has_more_tokens())

    def test_comment_without_surrounding_spaces(self):
        tokenizer = JackTokenizer("let/* comment */count = 1;")

        tokens = []
        while tokenizer.has_more_tokens():
            tokenizer.advance()
            tokens.append(tokenizer.current_token)

        self.assertEqual(
            tokens,
            ["let", "count", "=", "1", ";"]
        )

    def test_comment_marker_inside_string(self):
        tokenizer = JackTokenizer(
            'do Output.printString("http://example.com");'
        )

        tokens = []
        while tokenizer.has_more_tokens():
            tokenizer.advance()
            tokens.append(tokenizer.current_token)

        self.assertIn('"http://example.com"', tokens)

    def test_multi_line_block_comment(self):
        source = """
        let count = 1;
        /* 
        This is a
        multi-line comment.
        */
        let total = 2;
        """

        tokenizer = JackTokenizer(source)

        tokens = []
        while tokenizer.has_more_tokens():
            tokenizer.advance()
            tokens.append(tokenizer.current_token)

        self.assertEqual(
            tokens,
            ["let", "count", "=", "1", ";",
            "let", "total", "=", "2", ";"]
        )

    def test_all_symbols(self):
        symbols = "{}()[].,;+-*/&|<>=~"
        tokenizer = JackTokenizer(symbols)

        actual = []

        while tokenizer.has_more_tokens():
            tokenizer.advance()
            self.assertEqual(tokenizer.token_type(), "SYMBOL")
            actual.append(tokenizer.symbol())

        self.assertEqual(actual, list(symbols))

    def test_whitespace_between_tokens(self):
        source = "let\tcount\n=\t1 ;"

        tokenizer = JackTokenizer(source)

        tokens = []
        while tokenizer.has_more_tokens():
            tokenizer.advance()
            tokens.append(tokenizer.current_token)

        self.assertEqual(
            tokens,
            ["let", "count", "=", "1", ";"]
        )

    def test_initial_state(self):
        tokenizer = JackTokenizer("let count = 1;")

        self.assertIsNone(tokenizer.current_token)
        self.assertTrue(tokenizer.has_more_tokens())

    def test_advance_after_last_token(self):
        tokenizer = JackTokenizer("let count")

        tokenizer.advance()
        tokenizer.advance()

        self.assertFalse(tokenizer.has_more_tokens())

        # 最後のトークンを取得した後でも例外が発生しない
        tokenizer.advance()

        self.assertEqual(tokenizer.current_token, "count")

    def test_string_const_with_symbols(self):
        tokenizer = JackTokenizer('"a + b < c & d"')

        tokenizer.advance()

        self.assertEqual(tokenizer.token_type(), "STRING_CONST")
        self.assertEqual(tokenizer.string_val(), "a + b < c & d")

    def test_to_xml_keyword(self):
        tokenizer = JackTokenizer("let")

        actual = tokenizer.to_xml()

        self.assertEqual(
            actual,
            "<tokens>\n"
            "<keyword> let </keyword>\n"
            "</tokens>\n"
        )

    def test_to_xml_symbol(self):
        tokenizer = JackTokenizer("<")

        actual = tokenizer.to_xml()

        self.assertEqual(
            actual,
            "<tokens>\n"
            "<symbol> &lt; </symbol>\n"
            "</tokens>\n"
        )

    def test_to_xml_escape_symbols(self):
        tokenizer = JackTokenizer("> &")

        actual = tokenizer.to_xml()

        self.assertEqual(
            actual,
            "<tokens>\n"
            "<symbol> &gt; </symbol>\n"
            "<symbol> &amp; </symbol>\n"
            "</tokens>\n"
        )

    def test_to_xml_identifier(self):
        tokenizer = JackTokenizer("count")

        actual = tokenizer.to_xml()

        self.assertEqual(
            actual,
            "<tokens>\n"
            "<identifier> count </identifier>\n"
            "</tokens>\n"
        )

    def test_to_xml_int_const(self):
        tokenizer = JackTokenizer("123")

        actual = tokenizer.to_xml()

        self.assertEqual(
            actual,
            "<tokens>\n"
            "<integerConstant> 123 </integerConstant>\n"
            "</tokens>\n"
        )

    def test_to_xml_string_const(self):
        tokenizer = JackTokenizer('"Hello, Jack!"')

        actual = tokenizer.to_xml()

        self.assertEqual(
            actual,
            "<tokens>\n"
            "<stringConstant> Hello, Jack! </stringConstant>\n"
            "</tokens>\n"
        )

    def test_to_xml_multiple_tokens(self):
        tokenizer = JackTokenizer("let count = 123;")

        actual = tokenizer.to_xml()

        self.assertEqual(
            actual,
            "<tokens>\n"
            "<keyword> let </keyword>\n"
            "<identifier> count </identifier>\n"
            "<symbol> = </symbol>\n"
            "<integerConstant> 123 </integerConstant>\n"
            "<symbol> ; </symbol>\n"
            "</tokens>\n"
        )

    def test_to_xml_string_const_escape(self):
        tokenizer = JackTokenizer('"a < b & c > d"')

        actual = tokenizer.to_xml()

        self.assertEqual(
            actual,
            "<tokens>\n"
            "<stringConstant> a &lt; b &amp; c &gt; d </stringConstant>\n"
            "</tokens>\n"
        )

    def test_to_xml_does_not_change_position(self):
        tokenizer = JackTokenizer("let count = 1;")

        tokenizer.advance()
        self.assertEqual(tokenizer.current_token, "let")

        tokenizer.to_xml()

        # XML出力後も現在位置は変わらない
        self.assertEqual(tokenizer.current_token, "let")

        # 次のadvance()では次のトークンに進む
        tokenizer.advance()
        self.assertEqual(tokenizer.current_token, "count")

if __name__ == "__main__":
    unittest.main()