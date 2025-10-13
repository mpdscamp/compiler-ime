
import unittest
from syntatic.parser import Parser
from lexical.lexer import Lexer
from syntatic import ast

SRC = """\
type I = integer
type V = array [10] of I
type P = struct { x,y:I; z:integer }
function f(a:V):I { var t:I; t = 0; }
"""

class TestParseTypes(unittest.TestCase):
    def test_types(self):
        lx = Lexer.from_string(SRC)
        pr = Parser(lx)
        prog = pr.parse_program()
        self.assertEqual(len(prog.decls), 4)
        tI, tV, tP, f = prog.decls
        self.assertIsInstance(tI, ast.TypeDecl)
        self.assertIsInstance(tV, ast.TypeDecl)
        self.assertIsInstance(tV.definition, ast.ArrayType)
        self.assertEqual(tV.definition.size, 10)
        self.assertIsInstance(tP.definition, ast.StructType)
        self.assertIsInstance(f, ast.FuncDecl)
        self.assertEqual(len(f.params), 1)
