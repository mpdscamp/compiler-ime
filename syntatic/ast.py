
from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Optional, Tuple, Dict, Any

# === Types in AST (semantic-resolved types live in semantic/typesys.py) ===
@dataclass
class TypeName:
    name: str  # "integer" | "char" | "boolean" | "string" | user alias id

@dataclass
class ArrayType:
    size: int
    elem: 'TypeRef'  # nested type

@dataclass
class StructField:
    names: List[str]
    type: 'TypeRef'

@dataclass
class StructType:
    fields: List[StructField]

@dataclass
class AliasType:
    name: str  # ID being defined
    base: 'TypeRef'

TypeRef = Any  # TypeName | ArrayType | StructType (AST-level)

# === Declarations ===
@dataclass
class VarDecl:
    names: List[str]
    type: TypeRef

@dataclass
class TypeDecl:
    name: str
    definition: TypeRef  # TypeName | ArrayType | StructType

@dataclass
class Param:
    name: str
    type: TypeRef

@dataclass
class FuncDecl:
    name: str
    params: List[Param]
    ret_type: TypeRef
    body: 'Block'

Decl = Any  # VarDecl | TypeDecl | FuncDecl

# === Statements ===
@dataclass
class Block:
    var_decls: List[VarDecl]
    stmts: List['Stmt']

@dataclass
class IfStmt:
    cond: 'Expr'
    then_stmt: 'Stmt'
    else_stmt: Optional['Stmt']

@dataclass
class WhileStmt:
    cond: 'Expr'
    body: 'Stmt'

@dataclass
class DoWhileStmt:
    body: 'Stmt'
    cond: 'Expr'

@dataclass
class AssignStmt:
    lv: 'LValue'
    expr: 'Expr'

@dataclass
class BreakStmt:
    pass

@dataclass
class ContinueStmt:
    pass

Stmt = Any  # Block | IfStmt | WhileStmt | DoWhileStmt | AssignStmt | BreakStmt | ContinueStmt

# === LValues ===
@dataclass
class LVar:
    name: str

@dataclass
class LField:
    base: 'LValue'
    field: str

@dataclass
class LIndex:
    base: 'LValue'
    index: 'Expr'

LValue = Any  # LVar | LField | LIndex

# === Expressions ===
@dataclass
class EBool:
    value: bool

@dataclass
class ENum:
    value: int

@dataclass
class EChar:
    value: str  # single char

@dataclass
class EString:
    value: str

@dataclass
class EVar:
    name: str

@dataclass
class EUnOp:
    op: str  # '-', '!','++','--' (prefix) or 'post++','post--' (postfix)
    expr: 'Expr'

@dataclass
class EBinOp:
    op: str  # '+','-','*','/','&&','||','<','>','<=','>=','==','!='
    left: 'Expr'
    right: 'Expr'

@dataclass
class EParen:
    expr: 'Expr'

@dataclass
class ECall:
    name: str
    args: List['Expr']

@dataclass
class ELValue:
    lv: LValue

Expr = Any  # sum of expr nodes

# === Program ===
@dataclass
class Program:
    decls: List[Decl]
