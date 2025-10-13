
from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple, Any

@dataclass(frozen=True)
class Scalar:
    name: str

@dataclass(frozen=True)
class Array:
    size: int
    elem: 'Type'

@dataclass(frozen=True)
class Field:
    name: str
    type: 'Type'

@dataclass(frozen=True)
class Struct:
    fields: Dict[str, Field]

@dataclass(frozen=True)
class Alias:
    name: str
    base: 'Type'

@dataclass(frozen=True)
class FunctionType:
    params: List['Type']
    ret: 'Type'

Type = Any

INTEGER = Scalar('integer')
CHAR = Scalar('char')
BOOLEAN = Scalar('boolean')
STRING = Scalar('string')

def type_eq(a: Type, b: Type) -> bool:
    if a is b:
        return True
    def resolve(t: Type) -> Type:
        while isinstance(t, Alias):
            t = t.base
        return t
    ra, rb = resolve(a), resolve(b)
    if ra is rb:
        return True
    if isinstance(ra, Scalar) and isinstance(rb, Scalar):
        return ra.name == rb.name
    if isinstance(ra, Array) and isinstance(rb, Array):
        return ra.size == rb.size and type_eq(ra.elem, rb.elem)
    if isinstance(ra, Struct) and isinstance(rb, Struct):
        if set(ra.fields.keys()) != set(rb.fields.keys()):
            return False
        return all(type_eq(ra.fields[n].type, rb.fields[n].type) for n in ra.fields)
    if isinstance(ra, FunctionType) and isinstance(rb, FunctionType):
        if len(ra.params) != len(rb.params):
            return False
        return all(type_eq(p, q) for p, q in zip(ra.params, rb.params)) and type_eq(ra.ret, rb.ret)
    return False
