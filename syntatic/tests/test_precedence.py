
import unittest
from syntatic.parser import Parser
from lexical.lexer import Lexer
from syntatic import ast

class TestPrecedence(unittest.TestCase):
    def parse_expr(self, src):
        lx = Lexer.from_string("function m():integer { var x:integer; x = " + src + "; }")
        pr = Parser(lx)
        prog = pr.parse_program()
        assign = prog.decls[0].body.stmts[0]
        return assign.expr

    def test_mul_before_add(self):
        e = self.parse_expr("1 + 2 * 3")
        self.assertIsInstance(e, ast.EBinOp)
        self.assertEqual(e.op, '+')
        self.assertIsInstance(e.right, ast.EBinOp)
        self.assertEqual(e.right.op, '*')

    def test_rel_logical(self):
        e = self.parse_expr("(1+2) * 3 < 10 && 4 == 4")
        self.assertIsInstance(e, ast.EBinOp)
        self.assertEqual(e.op, '&&')
