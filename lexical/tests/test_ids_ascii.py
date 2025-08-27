import unittest
from lexical.lexer import Lexer
from lexical.tokens import Token

class TestIDsASCII(unittest.TestCase):
    def test_basic_id(self):
        lx = Lexer.from_string("abc123 x9y  Z7")
        kinds = [tk.kind for tk in lx]
        self.assertEqual(kinds.count(Token.ID), 3)

    def test_no_underscore(self):
        lx = Lexer.from_string("a_b")
        tokens = list(lx)
        self.assertEqual(tokens[0].kind, Token.ID)
        self.assertEqual(tokens[1].kind, Token.UNKNOWN)
        self.assertEqual(tokens[2].kind, Token.ID)

    def test_unicode_not_letter_or_digit(self):
        lx = Lexer.from_string("José x٣")
        toks = list(lx)
        self.assertEqual(toks[0].kind, Token.ID)
