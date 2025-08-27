
from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Optional

@dataclass
class ConstVal:
    type: int  # 0=char, 1=int, 2=string
    cVal: Optional[str] = None
    nVal: Optional[int] = None
    sVal: Optional[str] = None

class SymbolTable:
    def __init__(self) -> None:
        self.ident_to_id: Dict[str, int] = {}
        self.id_to_ident: List[str] = []

    def get(self, name: str) -> int:
        if name in self.ident_to_id:
            return self.ident_to_id[name]
        nid = len(self.id_to_ident)
        self.ident_to_id[name] = nid
        self.id_to_ident.append(name)
        return nid

class ConstPool:
    def __init__(self) -> None:
        self.pool: List[ConstVal] = []

    def add_char(self, c: str) -> int:
        self.pool.append(ConstVal(0, cVal=c))
        return len(self.pool) - 1

    def add_int(self, n: int) -> int:
        self.pool.append(ConstVal(1, nVal=n))
        return len(self.pool) - 1

    def add_string(self, s: str) -> int:
        self.pool.append(ConstVal(2, sVal=s))
        return len(self.pool) - 1
