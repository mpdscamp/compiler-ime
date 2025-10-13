
import unittest
from syntatic.parser import Parser
from lexical.lexer import Lexer
from semantic.analyzer import analyze_program, SemError

SRC = """\
type I = integer
type V = array [5] of I
type P = struct { x:I; y:I }
function main(n:I):I {
    var a:I;
    var v:V;
    var p:P;
    a = 0;
    v[0] = a;
    p.x = a;
    if (a < 10) { a = a + 1; } else { a = a + 2; }
    while (a < 20) a = a + 1;
    do a = a + 1; while (a < 25);
}
"""

class TestSemanticOK(unittest.TestCase):
    def test_ok(self):
        pr = Parser(Lexer.from_string(SRC))
        prog = pr.parse_program()
        analyze_program(prog)  # should not raise
