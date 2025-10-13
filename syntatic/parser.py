
from __future__ import annotations
from typing import List, Optional
from lexical.tokens import Token, TokenInfo
from lexical.lexer import Lexer
from . import ast

class ParseError(Exception):
    pass

class Parser:
    def __init__(self, lexer: Lexer) -> None:
        self.lexer = lexer
        self._advance()  # prime

    def _advance(self) -> None:
        try:
            self._curr = next(self.lexer)
        except StopIteration:
            self._curr = TokenInfo(Token.EOF, None, "", self.lexer.line, self.lexer.col)

    def _peek(self) -> Token:
        return self._curr.kind

    def _eat(self, kind: Token) -> TokenInfo:
        if self._curr.kind != kind:
            raise ParseError(f"Expected {kind.name}, got {self._curr.kind.name} at {self._curr.line}:{self._curr.col}")
        tk = self._curr
        self._advance()
        return tk

    def _accept(self, kind: Token) -> Optional[TokenInfo]:
        if self._curr.kind == kind:
            tk = self._curr
            self._advance()
            return tk
        return None

    # P -> LDE
    def parse_program(self) -> ast.Program:
        decls: List[ast.Decl] = []
        while self._peek() != Token.EOF:
            decls.append(self._parse_DE())
        return ast.Program(decls)

    # DE -> DF | DT | DV
    def _parse_DE(self) -> ast.Decl:
        k = self._peek()
        if k == Token.FUNCTION:
            return self._parse_DF()
        if k == Token.TYPE:
            return self._parse_DT()
        if k == Token.VAR:
            return self._parse_DV()
        raise ParseError(f"Declaration expected at {self._curr.line}:{self._curr.col}")

    # T -> 'integer' | 'char' | 'boolean' | 'string' | ID
    def _parse_T(self):
        if self._peek() in (Token.INTEGER, Token.CHAR, Token.BOOLEAN, Token.STRING):
            tk = self._curr; self._advance()
            return ast.TypeName(tk.lexeme)
        elif self._peek() == Token.ID:
            name = self._curr.lexeme; self._advance()
            return ast.TypeName(name)
        else:
            raise ParseError(f"Type expected at {self._curr.line}:{self._curr.col}")

    # DT -> 'type' ID '=' 'array' '[' NUM ']' 'of' T
    #     | 'type' ID '=' 'struct' '{' DC '}'
    #     | 'type' ID '=' T
    def _parse_DT(self) -> ast.TypeDecl:
        self._eat(Token.TYPE)
        name = self._eat(Token.ID).lexeme
        self._eat(Token.EQUALS)
        if self._accept(Token.ARRAY):
            self._eat(Token.LEFT_SQUARE)
            size_tk = self._eat(Token.NUMERAL)
            self._eat(Token.RIGHT_SQUARE)
            self._eat(Token.OF)
            elem = self._parse_T()
            return ast.TypeDecl(name, ast.ArrayType(int(size_tk.lexeme), elem))
        elif self._accept(Token.STRUCT):
            self._eat(Token.LEFT_BRACES)
            fields = self._parse_DC()
            self._eat(Token.RIGHT_BRACES)
            return ast.TypeDecl(name, ast.StructType(fields))
        else:
            base = self._parse_T()
            return ast.TypeDecl(name, base)

    # DC -> DC ';' LI ':' T | LI ':' T
    def _parse_DC(self):
        fields: List[ast.StructField] = []
        names = self._parse_LI()
        self._eat(Token.COLON)
        t = self._parse_T()
        fields.append(ast.StructField(names, t))
        while self._accept(Token.SEMI_COLON):
            names = self._parse_LI()
            self._eat(Token.COLON)
            t = self._parse_T()
            fields.append(ast.StructField(names, t))
        return fields

    # DF -> 'function' ID '(' LP ')' ':' T B
    # LP -> LP ',' ID ':' T | ID ':' T | (epsilon)
    def _parse_DF(self) -> ast.FuncDecl:
        self._eat(Token.FUNCTION)
        name = self._eat(Token.ID).lexeme
        self._eat(Token.LEFT_PARENTHESIS)
        params: List[ast.Param] = []
        if self._peek() != Token.RIGHT_PARENTHESIS:
            pname = self._eat(Token.ID).lexeme
            self._eat(Token.COLON)
            ptype = self._parse_T()
            params.append(ast.Param(pname, ptype))
            while self._accept(Token.COMMA):
                pname = self._eat(Token.ID).lexeme
                self._eat(Token.COLON)
                ptype = self._parse_T()
                params.append(ast.Param(pname, ptype))
        self._eat(Token.RIGHT_PARENTHESIS)
        self._eat(Token.COLON)
        ret = self._parse_T()
        body = self._parse_B()
        return ast.FuncDecl(name, params, ret, body)

    # B -> '{' LDV LS '}'
    def _parse_B(self) -> ast.Block:
        self._eat(Token.LEFT_BRACES)
        var_decls: List[ast.VarDecl] = []
        stmts: List[ast.Stmt] = []
        while self._peek() == Token.VAR:
            var_decls.append(self._parse_DV())
        while self._peek() not in (Token.RIGHT_BRACES, Token.EOF):
            stmts.append(self._parse_S())
        self._eat(Token.RIGHT_BRACES)
        return ast.Block(var_decls, stmts)

    # DV -> 'var' LI ':' T ';'
    # LI -> LI ',' ID | ID
    def _parse_DV(self) -> ast.VarDecl:
        self._eat(Token.VAR)
        names = self._parse_LI()
        self._eat(Token.COLON)
        t = self._parse_T()
        self._eat(Token.SEMI_COLON)
        return ast.VarDecl(names, t)

    def _parse_LI(self) -> List[str]:
        names = [self._eat(Token.ID).lexeme]
        while self._accept(Token.COMMA):
            names.append(self._eat(Token.ID).lexeme)
        return names

    def _parse_S(self):
        k = self._peek()
        if k == Token.IF:
            self._eat(Token.IF); self._eat(Token.LEFT_PARENTHESIS)
            cond = self._parse_E()
            self._eat(Token.RIGHT_PARENTHESIS)
            then = self._parse_S()
            if self._accept(Token.ELSE):
                els = self._parse_S()
                return ast.IfStmt(cond, then, els)
            return ast.IfStmt(cond, then, None)
        if k == Token.WHILE:
            self._eat(Token.WHILE); self._eat(Token.LEFT_PARENTHESIS)
            cond = self._parse_E()
            self._eat(Token.RIGHT_PARENTHESIS)
            body = self._parse_S()
            return ast.WhileStmt(cond, body)
        if k == Token.DO:
            self._eat(Token.DO)
            body = self._parse_S()
            self._eat(Token.WHILE); self._eat(Token.LEFT_PARENTHESIS)
            cond = self._parse_E()
            self._eat(Token.RIGHT_PARENTHESIS); self._eat(Token.SEMI_COLON)
            return ast.DoWhileStmt(body, cond)
        if k == Token.LEFT_BRACES:
            return self._parse_B()
        if k == Token.BREAK:
            self._eat(Token.BREAK); self._eat(Token.SEMI_COLON)
            return ast.BreakStmt()
        if k == Token.CONTINUE:
            self._eat(Token.CONTINUE); self._eat(Token.SEMI_COLON)
            return ast.ContinueStmt()
        lv = self._parse_LV()
        self._eat(Token.EQUALS)
        expr = self._parse_E()
        self._eat(Token.SEMI_COLON)
        return ast.AssignStmt(lv, expr)

    # LV -> LV '.' ID | LV '[' E ']' | ID
    def _parse_LV(self) -> ast.LValue:
        lv: ast.LValue = ast.LVar(self._eat(Token.ID).lexeme)
        while True:
            if self._accept(Token.DOT):
                field = self._eat(Token.ID).lexeme
                lv = ast.LField(lv, field)
            elif self._accept(Token.LEFT_SQUARE):
                idx = self._parse_E()
                self._eat(Token.RIGHT_SQUARE)
                lv = ast.LIndex(lv, idx)
            else:
                break
        return lv

    def _parse_E(self):
        return self._parse_binop(self._parse_L, {Token.OR: '||', Token.AND: '&&'})

    def _parse_L(self):
        relops = {
            Token.LESS_THAN:'<', Token.GREATER_THAN:'>',
            Token.LESS_OR_EQUAL:'<=', Token.GREATER_OR_EQUAL:'>=',
            Token.EQUAL_EQUAL:'==', Token.NOT_EQUAL:'!='
        }
        return self._parse_binop(self._parse_R, relops)

    def _parse_R(self):
        return self._parse_binop(self._parse_Y, {Token.PLUS:'+', Token.MINUS:'-'})

    def _parse_Y(self):
        return self._parse_binop(self._parse_F, {Token.TIMES:'*', Token.DIVIDE:'/'} )

    def _parse_binop(self, subparse, ops_map):
        left = subparse()
        while self._peek() in ops_map:
            op = ops_map[self._peek()]
            self._advance()
            right = subparse()
            left = ast.EBinOp(op, left, right)
        return left

    def _parse_F(self):
        if self._accept(Token.PLUS_PLUS):
            lv = self._parse_LV()
            return ast.EUnOp('++', ast.ELValue(lv))
        if self._accept(Token.MINUS_MINUS):
            lv = self._parse_LV()
            return ast.EUnOp('--', ast.ELValue(lv))
        if self._accept(Token.MINUS):
            return ast.EUnOp('-', self._parse_F())
        if self._accept(Token.NOT):
            return ast.EUnOp('!', self._parse_F())
        if self._accept(Token.TRUE): return ast.EBool(True)
        if self._accept(Token.FALSE): return ast.EBool(False)
        if self._peek() == Token.CHARACTER:
            ch = self._curr.lexeme; self._advance()
            return ast.EChar(ch[1:-1])
        if self._peek() == Token.STRINGVAL:
            s = self._curr.lexeme; self._advance()
            return ast.EString(s[1:-1])
        if self._peek() == Token.NUMERAL:
            n = int(self._curr.lexeme); self._advance()
            return ast.ENum(n)
        if self._accept(Token.LEFT_PARENTHESIS):
            e = self._parse_E()
            self._eat(Token.RIGHT_PARENTHESIS)
            return ast.EParen(e)
        if self._peek() == Token.ID:
            name = self._curr.lexeme
            self._advance()
            if self._accept(Token.LEFT_PARENTHESIS):
                args = []
                if self._peek() != Token.RIGHT_PARENTHESIS:
                    args.append(self._parse_E())
                    while self._accept(Token.COMMA):
                        args.append(self._parse_E())
                self._eat(Token.RIGHT_PARENTHESIS)
                return ast.ECall(name, args)
            lv: ast.LValue = ast.LVar(name)
            while True:
                if self._accept(Token.DOT):
                    field = self._eat(Token.ID).lexeme
                    lv = ast.LField(lv, field)
                elif self._accept(Token.LEFT_SQUARE):
                    idx = self._parse_E()
                    self._eat(Token.RIGHT_SQUARE)
                    lv = ast.LIndex(lv, idx)
                else:
                    break
            if self._accept(Token.PLUS_PLUS):
                return ast.EUnOp('post++', ast.ELValue(lv))
            if self._accept(Token.MINUS_MINUS):
                return ast.EUnOp('post--', ast.ELValue(lv))
            return ast.ELValue(lv)
        raise ParseError(f"Expression expected at {self._curr.line}:{self._curr.col}")

def parse_file(path: str) -> ast.Program:
    lx = Lexer.from_file(path)
    return Parser(lx).parse_program()
