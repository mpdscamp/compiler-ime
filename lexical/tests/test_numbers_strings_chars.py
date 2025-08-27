import unittest
from lexical.lexer import Lexer
from lexical.tokens import Token

class TestNumsStrChar(unittest.TestCase):
    def test_numbers(self):
        lx = Lexer.from_string("0 123 4567")
        kinds = [tk.kind for tk in lx]
        self.assertTrue(all(k == Token.NUMERAL for k in kinds))

    def test_string_ok(self):
        lx = Lexer.from_string('"hello"')
        toks = list(lx)
        self.assertEqual(len(toks), 1)
        self.assertEqual(toks[0].kind, Token.STRINGVAL)
        self.assertEqual(toks[0].lexeme, '"hello"')

    def test_char_ok(self):
        lx = Lexer.from_string("'x'")
        toks = list(lx)
        self.assertEqual(len(toks), 1)
        self.assertEqual(toks[0].kind, Token.CHARACTER)
        self.assertEqual(toks[0].lexeme, "'x'")

    def test_unterminated_string(self):
        lx = Lexer.from_string('"oops')
        with self.assertRaises(SyntaxError):
            list(lx)

    def test_empty_char(self):
        lx = Lexer.from_string("''")
        with self.assertRaises(SyntaxError):
            list(lx)

    def test_char_no_close(self):
        lx = Lexer.from_string("'x")
        with self.assertRaises(SyntaxError):
            list(lx)
