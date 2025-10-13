
from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple
from syntatic import ast
from .typesys import *

class SemError(Exception):
    pass

@dataclass
class VarInfo:
    type: Type

@dataclass
class FuncInfo:
    type: FunctionType

@dataclass
class TypeInfo:
    type: Type

class Scope:
    def __init__(self, parent: Optional['Scope']=None) -> None:
        self.parent = parent
        self.vars: Dict[str, VarInfo] = {}
        self.types: Dict[str, TypeInfo] = {}
        self.funcs: Dict[str, FuncInfo] = {}

    def define_var(self, name: str, t: Type):
        if name in self.vars:
            raise SemError(f"Redeclaration of variable '{name}'")
        self.vars[name] = VarInfo(t)

    def define_type(self, name: str, t: Type):
        if name in self.types:
            raise SemError(f"Redeclaration of type '{name}'")
        self.types[name] = TypeInfo(t)

    def define_func(self, name: str, ft: FunctionType):
        if name in self.funcs:
            raise SemError(f"Redeclaration of function '{name}'")
        self.funcs[name] = FuncInfo(ft)

    def lookup_var(self, name: str) -> Optional[VarInfo]:
        s: Optional[Scope] = self
        while s:
            if name in s.vars: return s.vars[name]
            s = s.parent
        return None

    def lookup_type(self, name: str) -> Optional[TypeInfo]:
        s: Optional[Scope] = self
        while s:
            if name in s.types: return s.types[name]
            s = s.parent
        return None

    def lookup_func(self, name: str) -> Optional[FuncInfo]:
        s: Optional[Scope] = self
        while s:
            if name in s.funcs: return s.funcs[name]
            s = s.parent
        return None

class Analyzer:
    def __init__(self) -> None:
        self.global_scope = Scope()
        for t in [INTEGER, CHAR, BOOLEAN, STRING]:
            self.global_scope.define_type(t.name, t)

    def analyze(self, prog: ast.Program) -> None:
        for d in prog.decls:
            if isinstance(d, ast.TypeDecl):
                t = self._resolve_type_ast(self.global_scope, d.definition)
                self.global_scope.define_type(d.name, Alias(d.name, t))
            elif isinstance(d, ast.FuncDecl):
                param_types = [ self._resolve_type_ast(self.global_scope, p.type) for p in d.params ]
                ret_t = self._resolve_type_ast(self.global_scope, d.ret_type)
                ft = FunctionType(param_types, ret_t)
                self.global_scope.define_func(d.name, ft)
        for d in prog.decls:
            if isinstance(d, ast.VarDecl):
                t = self._resolve_type_ast(self.global_scope, d.type)
                for n in d.names:
                    self.global_scope.define_var(n, t)
            elif isinstance(d, ast.FuncDecl):
                self._analyze_function(d)

    def _resolve_type_ast(self, scope: Scope, tref) -> Type:
        if isinstance(tref, ast.TypeName):
            ti = scope.lookup_type(tref.name)
            if not ti:
                raise SemError(f"Unknown type '{tref.name}'")
            return ti.type
        if isinstance(tref, ast.ArrayType):
            elem = self._resolve_type_ast(scope, tref.elem)
            return Array(tref.size, elem)
        if isinstance(tref, ast.StructType):
            fields: Dict[str, Field] = {}
            for g in tref.fields:
                t = self._resolve_type_ast(scope, g.type)
                for nm in g.names:
                    if nm in fields:
                        raise SemError(f"Duplicate struct field '{nm}'")
                    fields[nm] = Field(nm, t)
            return Struct(fields)
        raise SemError("invalid TypeRef")

    def _analyze_block(self, scope: Scope, blk: ast.Block) -> None:
        for vd in blk.var_decls:
            t = self._resolve_type_ast(scope, vd.type)
            for n in vd.names:
                scope.define_var(n, t)
        for st in blk.stmts:
            self._analyze_stmt(scope, st)

    def _analyze_function(self, fd: ast.FuncDecl) -> None:
        finfo = self.global_scope.lookup_func(fd.name)
        assert finfo is not None
        fs = Scope(self.global_scope)
        for p, pt in zip(fd.params, finfo.type.params):
            fs.define_var(p.name, pt)
        self._analyze_block(fs, fd.body)

    def _require_bool(self, scope: Scope, e: ast.Expr) -> None:
        t = self._infer_expr(scope, e)
        if not type_eq(t, BOOLEAN):
            raise SemError("Boolean expression required")

    def _analyze_stmt(self, scope: Scope, st) -> None:
        if isinstance(st, ast.Block):
            self._analyze_block(Scope(scope), st)
        elif isinstance(st, ast.IfStmt):
            self._require_bool(scope, st.cond)
            self._analyze_stmt(scope, st.then_stmt)
            if st.else_stmt:
                self._analyze_stmt(scope, st.else_stmt)
        elif isinstance(st, ast.WhileStmt):
            self._require_bool(scope, st.cond)
            self._analyze_stmt(scope, st.body)
        elif isinstance(st, ast.DoWhileStmt):
            self._analyze_stmt(scope, st.body)
            self._require_bool(scope, st.cond)
        elif isinstance(st, ast.AssignStmt):
            lt = self._infer_lvalue(scope, st.lv)
            rt = self._infer_expr(scope, st.expr)
            if not type_eq(lt, rt):
                raise SemError("Type mismatch in assignment")
        elif isinstance(st, ast.BreakStmt) or isinstance(st, ast.ContinueStmt):
            pass
        else:
            raise SemError("Unknown statement")

    def _infer_lvalue(self, scope: Scope, lv: ast.LValue) -> Type:
        if isinstance(lv, ast.LVar):
            vi = scope.lookup_var(lv.name)
            if not vi:
                raise SemError(f"Undeclared variable '{lv.name}'")
            return vi.type
        if isinstance(lv, ast.LField):
            base_t = self._infer_lvalue(scope, lv.base)
            base_t = self._resolve_alias(base_t)
            if not isinstance(base_t, Struct):
                raise SemError("Field access on non-struct")
            if lv.field not in base_t.fields:
                raise SemError(f"Unknown field '{lv.field}'")
            return base_t.fields[lv.field].type
        if isinstance(lv, ast.LIndex):
            base_t = self._infer_lvalue(scope, lv.base)
            base_t = self._resolve_alias(base_t)
            if not isinstance(base_t, Array):
                raise SemError("Indexing on non-array")
            idx_t = self._infer_expr(scope, lv.index)
            if not type_eq(idx_t, INTEGER):
                raise SemError("Array index must be integer")
            return base_t.elem
        raise SemError("invalid lvalue")

    def _resolve_alias(self, t: Type) -> Type:
        while isinstance(t, Alias):
            t = t.base
        return t

    def _infer_expr(self, scope: Scope, e: ast.Expr) -> Type:
        if isinstance(e, ast.EBool): return BOOLEAN
        if isinstance(e, ast.ENum): return INTEGER
        if isinstance(e, ast.EChar): return CHAR
        if isinstance(e, ast.EString): return STRING
        if isinstance(e, ast.ELValue):
            return self._infer_lvalue(scope, e.lv)
        if isinstance(e, ast.EVar):
            vi = scope.lookup_var(e.name)
            if not vi:
                raise SemError(f"Undeclared variable '{e.name}'")
            return vi.type
        if isinstance(e, ast.EUnOp):
            t = self._infer_expr(scope, e.expr)
            if e.op in ('-',):
                if not type_eq(t, INTEGER): raise SemError("Unary '-' requires integer")
                return INTEGER
            if e.op in ('!',):
                if not type_eq(t, BOOLEAN): raise SemError("Unary '!' requires boolean")
                return BOOLEAN
            if e.op in ('++','--','post++','post--'):
                if not isinstance(e.expr, ast.ELValue): raise SemError("++/-- require lvalue")
                t = self._infer_lvalue(scope, e.expr.lv)
                if not type_eq(t, INTEGER): raise SemError("++/-- require integer lvalue")
                return INTEGER
            raise SemError("Unknown unary op")
        if isinstance(e, ast.EBinOp):
            lt = self._infer_expr(scope, e.left)
            rt = self._infer_expr(scope, e.right)
            if e.op in ('+','-','*','/'):
                if not (type_eq(lt, INTEGER) and type_eq(rt, INTEGER)):
                    raise SemError("Arithmetic ops require integers")
                return INTEGER
            if e.op in ('&&','||'):
                if not (type_eq(lt, BOOLEAN) and type_eq(rt, BOOLEAN)):
                    raise SemError("Logical ops require booleans")
                return BOOLEAN
            if e.op in ('<','>','<=','>=','==','!='):
                if not type_eq(lt, rt):
                    raise SemError("Relational ops require same types")
                return BOOLEAN
            raise SemError("Unknown binary op")
        if isinstance(e, ast.EParen):
            return self._infer_expr(scope, e.expr)
        if isinstance(e, ast.ECall):
            fi = scope.lookup_func(e.name)
            if not fi:
                raise SemError(f"Undeclared function '{e.name}'")
            if len(e.args) != len(fi.type.params):
                raise SemError("Wrong number of arguments")
            for a, pt in zip(e.args, fi.type.params):
                at = self._infer_expr(scope, a)
                if not type_eq(at, pt):
                    raise SemError("Argument type mismatch")
            return fi.type.ret
        raise SemError("Unknown expr")

def analyze_program(prog: ast.Program) -> Analyzer:
    an = Analyzer()
    an.analyze(prog)
    return an
