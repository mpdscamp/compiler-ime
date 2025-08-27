import unittest
from lexical.lexer import Lexer
from lexical.tokens import Token

KW = "array boolean break char continue do else false function if integer of string struct true type var while".split()

class TestKeywordsOps(unittest.TestCase):
    def test_keywords(self):
        lx = Lexer.from_string(" ".join(KW))
        kinds = [tk.kind for tk in lx]
        self.assertEqual(len(kinds), len(KW))
        self.assertTrue(all(k.value <= Token.WHILE.value for k in kinds))

    def test_ops(self):
        text = ": ; , = [ ] { } ( ) && || < > <= >= != == + ++ - -- * / . !"
        lx = Lexer.from_string(text)
        kinds = [tk.kind for tk in lx]
        self.assertTrue(all(k != Token.UNKNOWN for k in kinds))
