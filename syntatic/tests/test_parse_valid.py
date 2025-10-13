
import unittest
from syntatic.parser import Parser
from lexical.lexer import Lexer
from syntatic import ast

SRC = """\
function main(arg:integer):integer
{
    var x:integer;
    var y:integer;
    var z:integer;
    x = 3;
    y = 4;
    z = x + y;
    z = 2 * (z - 3) / 5;
}
"""

class TestParseValid(unittest.TestCase):
    def test_parse_program(self):
        lx = Lexer.from_string(SRC)
        pr = Parser(lx)
        prog = pr.parse_program()
        self.assertIsInstance(prog, ast.Program)
        self.assertEqual(len(prog.decls), 1)
        f = prog.decls[0]
        self.assertIsInstance(f, ast.FuncDecl)
        self.assertEqual(f.name, "main")
        self.assertEqual(len(f.params), 1)
        self.assertEqual(f.ret_type.name, "integer")
        self.assertEqual(len(f.body.var_decls), 3)
        self.assertEqual(len(f.body.stmts), 5)  # 5 assignments
