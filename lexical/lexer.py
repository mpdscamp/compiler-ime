
from __future__ import annotations
from typing import Iterator
from .tokens import Token, TokenInfo, RESERVED
from .tables import SymbolTable, ConstPool

def is_ascii_letter(ch: str) -> bool:
    return ('a' <= ch <= 'z') or ('A' <= ch <= 'Z')

def is_ascii_digit(ch: str) -> bool:
    return '0' <= ch <= '9'

class Lexer(Iterator[TokenInfo]):
    def __init__(self, source: str, filename: str = "<memory>") -> None:
        self.src = source
        self.filename = filename
        self.pos = 0
        self.line = 1
        self.col = 0  # column of last read character
        self._next = ' '
        self._primed = False

        self.names = SymbolTable()
        self.consts = ConstPool()

    def _peek(self) -> str:
        if self.pos >= len(self.src):
            return '\0'
        return self.src[self.pos]

    def _read(self) -> str:
        if self.pos >= len(self.src):
            self._next = '\0'
            return self._next
        ch = self.src[self.pos]
        self.pos += 1

        # Normalize CRLF
        if ch == '\r':
            if self._peek() == '\n':
                self.pos += 1
                ch = '\n'
            else:
                ch = '\n'

        if ch == '\n':
            self.line += 1
            self.col = 0
        else:
            self.col += 1
        self._next = ch
        return ch

    def __iter__(self) -> "Lexer":
        return self

    def __next__(self) -> TokenInfo:
        tk = self.next_token()
        if tk.kind == Token.EOF:
            raise StopIteration
        return tk

    def next_token(self) -> TokenInfo:
        if not self._primed:
            self._read()
            self._primed = True

        while self._next in ' \t\v\f\n':
            self._read()

        start_line, start_col = self.line, self.col

        if self._next == '\0':
            return TokenInfo(Token.EOF, None, "", start_line, start_col)

        ch = self._next

        # ID
        if is_ascii_letter(ch):
            buf = [ch]
            self._read()
            while is_ascii_letter(self._next) or is_ascii_digit(self._next):
                buf.append(self._next)
                self._read()
            lex = ''.join(buf)
            kind = RESERVED.get(lex, Token.ID)
            sec = None if kind is not Token.ID else self.names.get(lex)
            return TokenInfo(kind, sec, lex, start_line, start_col)

        # NUMERAL
        if is_ascii_digit(ch):
            buf = [ch]
            self._read()
            while is_ascii_digit(self._next):
                buf.append(self._next)
                self._read()
            lex = ''.join(buf)
            sec = self.consts.add_int(int(lex))
            return TokenInfo(Token.NUMERAL, sec, lex, start_line, start_col)

        # STRING
        if ch == '"':
            self._read()
            buf = []
            while self._next not in ('"', '\0'):
                buf.append(self._next)
                self._read()
            if self._next != '"':
                raise SyntaxError(f"{self.filename}:{start_line}:{start_col}: unterminated string")
            self._read()
            value = ''.join(buf)
            sec = self.consts.add_string(value)
            return TokenInfo(Token.STRINGVAL, sec, '"' + value + '"', start_line, start_col)

        # CHAR
        if ch == "'":
            self._read()
            if self._next in ("'", '\0'):
                raise SyntaxError(f"{self.filename}:{start_line}:{start_col}: empty character literal")
            value = self._next
            self._read()
            if self._next != "'":
                raise SyntaxError(f"{self.filename}:{start_line}:{start_col}: malformed character literal")
            self._read()
            sec = self.consts.add_char(value)
            return TokenInfo(Token.CHARACTER, sec, f"'{value}'", start_line, start_col)

        def make(kind: Token, lex: str) -> TokenInfo:
            return TokenInfo(kind, None, lex, start_line, start_col)

        # multi-char operators
        if ch == '&' and self._peek() == '&':
            self._read(); self._read()
            return make(Token.AND, '&&')
        if ch == '|' and self._peek() == '|':
            self._read(); self._read()
            return make(Token.OR, '||')
        if ch == '=' and self._peek() == '=':
            self._read(); self._read()
            return make(Token.EQUAL_EQUAL, '==')
        if ch == '!' and self._peek() == '=':
            self._read(); self._read()
            return make(Token.NOT_EQUAL, '!=')
        if ch == '<' and self._peek() == '=':
            self._read(); self._read()
            return make(Token.LESS_OR_EQUAL, '<=')
        if ch == '>' and self._peek() == '=':
            self._read(); self._read()
            return make(Token.GREATER_OR_EQUAL, '>=')
        if ch == '+' and self._peek() == '+':
            self._read(); self._read()
            return make(Token.PLUS_PLUS, '++')
        if ch == '-' and self._peek() == '-':
            self._read(); self._read()
            return make(Token.MINUS_MINUS, '--')

        # single-char
        single = {
            ':': Token.COLON,
            ';': Token.SEMI_COLON,
            ',': Token.COMMA,
            '=': Token.EQUALS,
            '[': Token.LEFT_SQUARE,
            ']': Token.RIGHT_SQUARE,
            '{': Token.LEFT_BRACES,
            '}': Token.RIGHT_BRACES,
            '(': Token.LEFT_PARENTHESIS,
            ')': Token.RIGHT_PARENTHESIS,
            '<': Token.LESS_THAN,
            '>': Token.GREATER_THAN,
            '+': Token.PLUS,
            '-': Token.MINUS,
            '*': Token.TIMES,
            '/': Token.DIVIDE,
            '.': Token.DOT,
            '!': Token.NOT,
        }
        if ch in single:
            self._read()
            return make(single[ch], ch)

        # unknown
        self._read()
        return make(Token.UNKNOWN, ch)

    @classmethod
    def from_file(cls, path: str) -> "Lexer":
        with open(path, "r", encoding="utf-8") as f:
            return cls(f.read(), filename=path)

    @classmethod
    def from_string(cls, s: str) -> "Lexer":
        return cls(s)
