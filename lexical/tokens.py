
from __future__ import annotations
from enum import IntEnum, auto
from dataclasses import dataclass
from typing import Optional

class Token(IntEnum):
    # Reserved words
    ARRAY = 1
    BOOLEAN = auto()
    BREAK = auto()
    CHAR = auto()
    CONTINUE = auto()
    DO = auto()
    ELSE = auto()
    FALSE = auto()
    FUNCTION = auto()
    IF = auto()
    INTEGER = auto()
    OF = auto()
    STRING = auto()
    STRUCT = auto()
    TRUE = auto()
    TYPE = auto()
    VAR = auto()
    WHILE = auto()

    # Symbols / operators
    COLON = auto()
    SEMI_COLON = auto()
    COMMA = auto()
    EQUALS = auto()
    LEFT_SQUARE = auto()
    RIGHT_SQUARE = auto()
    LEFT_BRACES = auto()
    RIGHT_BRACES = auto()
    LEFT_PARENTHESIS = auto()
    RIGHT_PARENTHESIS = auto()
    AND = auto()
    OR = auto()
    LESS_THAN = auto()
    GREATER_THAN = auto()
    LESS_OR_EQUAL = auto()
    GREATER_OR_EQUAL = auto()
    NOT_EQUAL = auto()
    EQUAL_EQUAL = auto()
    PLUS = auto()
    PLUS_PLUS = auto()
    MINUS = auto()
    MINUS_MINUS = auto()
    TIMES = auto()
    DIVIDE = auto()
    DOT = auto()
    NOT = auto()

    # Regular tokens
    CHARACTER = auto()
    NUMERAL = auto()
    STRINGVAL = auto()
    ID = auto()

    EOF = auto()
    UNKNOWN = auto()

RESERVED = {
    "array": Token.ARRAY,
    "boolean": Token.BOOLEAN,
    "break": Token.BREAK,
    "char": Token.CHAR,
    "continue": Token.CONTINUE,
    "do": Token.DO,
    "else": Token.ELSE,
    "false": Token.FALSE,
    "function": Token.FUNCTION,
    "if": Token.IF,
    "integer": Token.INTEGER,
    "of": Token.OF,
    "string": Token.STRING,
    "struct": Token.STRUCT,
    "true": Token.TRUE,
    "type": Token.TYPE,
    "var": Token.VAR,
    "while": Token.WHILE,
}

@dataclass(frozen=True)
class TokenInfo:
    kind: Token
    secondary: Optional[int]
    lexeme: str
    line: int
    col: int

    def __repr__(self) -> str:
        sec = f", sec={self.secondary}" if self.secondary is not None else ""
        return f"TokenInfo({self.kind.name}{sec}, '{self.lexeme}', @{self.line}:{self.col})"
