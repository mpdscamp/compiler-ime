import unittest
from lexical.lexer import Lexer

class TestCRLF(unittest.TestCase):
    def test_crlf_linecount(self):
        lx = Lexer.from_string("var a:integer;\r\nvar b:integer;\r\n")
        toks = list(lx)
        last = toks[-1]
        self.assertEqual(last.line, 2)
