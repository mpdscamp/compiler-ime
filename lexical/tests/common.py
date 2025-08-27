from lexical.lexer import Lexer
from lexical.tokens import Token, TokenInfo

def lex_kinds_lexemes(text: str):
    lx = Lexer.from_string(text)
    seq = []
    try:
        for tk in lx:
            seq.append((tk.kind.name, tk.lexeme))
    except Exception as e:
        return ("ERROR", str(e))
    return seq
