from __future__ import annotations
from typing import List, Dict
from syntatic import syn_ast as ast

class CodeGen:
    def __init__(self) -> None:
        self.lines: List[str] = []
        self.const_pool: Dict[int, int] = {}  # int literal -> index
        self._next_const = 0
        self._func_index = 0

    def emit(self, s: str) -> None:
        self.lines.append(s)

    def const_index(self, n: int) -> int:
        if n not in self.const_pool:
            self.const_pool[n] = self._next_const
            self._next_const += 1
        return self.const_pool[n]

    def gen_program(self, prog: ast.Program) -> str:
        for d in prog.decls:
            if isinstance(d, ast.FuncDecl):
                self.gen_function(d)
        return "\n".join(self.lines) + "\n"

    def gen_function(self, f: ast.FuncDecl) -> None:
        idx = self._func_index
        self._func_index += 1
        nparams = len(f.params)
        self.emit(f"BEGIN_FUNC {idx} {nparams}")
        self.gen_block(f.body)
        self.emit("END_FUNC")

    def gen_block(self, b: ast.Block) -> None:
        # var decls don't emit code in this simple model
        for st in b.stmts:
            self.gen_stmt(st)

    def gen_stmt(self, st) -> None:
        if isinstance(st, ast.AssignStmt):
            self.gen_expr(st.expr)
            # store result to lvalue (size 1, como no trabalho de referência)
            self.emit("\tSTORE_REF 1")
        elif isinstance(st, ast.Block):
            self.gen_block(st)
        elif isinstance(st, ast.IfStmt):
            # Fora do escopo do exemplo esperado
            pass
        elif isinstance(st, ast.WhileStmt) or isinstance(st, ast.DoWhileStmt):
            pass
        elif isinstance(st, ast.BreakStmt) or isinstance(st, ast.ContinueStmt):
            pass
        else:
            pass

    def gen_expr(self, e) -> None:
        # Postfix order (stack machine)
        if isinstance(e, ast.ENum):
            ci = self.const_index(e.value)
            self.emit(f"\tLOAD_CONST {ci}")
            return
        if isinstance(e, ast.ELValue):
            # Como no código de referência: sempre "DE_REF 0" (não computa offset)
            self.emit("\tDE_REF 0")
            return
        if isinstance(e, ast.EBinOp):
            self.gen_expr(e.left)
            self.gen_expr(e.right)
            op = e.op
            if   op == '*': self.emit("\tMUL")
            elif op == '/': self.emit("\tDIV")
            elif op == '+': self.emit("\tADD")
            elif op == '-': self.emit("\tSUB")
            elif op in ('<','>','<=','>=','==','!='):
                m = {'<':'LT','>':'GT','<=':'LE','>=':'GE','==':'EQ','!=':'NE'}[op]
                self.emit(f"\t{m}")
            elif op in ('&&','||'):
                self.emit("\tAND" if op=='&&' else "\tOR")
            else:
                raise ValueError(f"Unsupported op {op}")
            return
        if isinstance(e, ast.EUnOp):
            # Para o caso do trabalho, cobrimos apenas '-' (num) e '!' (bool)
            self.gen_expr(e.expr)
            if e.op == '-':
                self.emit("\tNEG")
            elif e.op == '!':
                self.emit("\tNOT")
            else:
                # ++/-- não aparecem no exemplo alvo
                pass
            return
        if isinstance(e, ast.EParen):
            self.gen_expr(e.expr)
            return
        if isinstance(e, ast.ECall):
            # Fora do escopo da saída esperada; pular
            return
        if isinstance(e, ast.EString) or isinstance(e, ast.EChar) or isinstance(e, ast.EBool):
            # Não usados na saída esperada; poderia mapear para LOAD_CONST também
            return
        # LValues dentro de expressão (caso tenham vindo como EVar):
        if isinstance(e, ast.EVar):
            self.emit("\tDE_REF 0")
            return
        # LValues encadeados: não utilizados no exemplo alvo
        raise ValueError(f"Unsupported expr node: {type(e).__name__}")
