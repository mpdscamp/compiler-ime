
import unittest
from syntatic.parser import Parser
from lexical.lexer import Lexer
from semantic.analyzer import analyze_program, SemError

def must_fail(src, msg_contains=None):
    pr = Parser(Lexer.from_string(src))
    prog = pr.parse_program()
    try:
        analyze_program(prog)
    except SemError as e:
        if msg_contains:
            assert msg_contains in str(e), f"Expected '{msg_contains}' in '{e}'"
        return
    assert False, "Expected SemError"

class TestSemanticErrors(unittest.TestCase):
    def test_undeclared_var(self):
        src = "function f():integer { a = 1; }"
        must_fail(src, "Undeclared variable")

    def test_type_mismatch_assign(self):
        src = "function f():integer { var a:integer; a = true; }"
        must_fail(src, "Type mismatch")

    def test_array_index_nonint(self):
        src = "type V = array [3] of integer function f():integer { var v:V; v[true] = 1; }"
        must_fail(src, "Array index must be integer")

    def test_field_on_non_struct(self):
        src = "function f():integer { var a:integer; a.x = 1; }"
        must_fail(src, "Field access")

    def test_unknown_field(self):
        src = "type P = struct { x:integer } function f():integer { var p:P; p.y = 1; }"
        must_fail(src, "Unknown field")

    def test_call_arity(self):
        src = "function g(a:integer):integer { var x:integer; x = 0; } function f():integer { g(); }"
        must_fail(src, "Wrong number of arguments")
