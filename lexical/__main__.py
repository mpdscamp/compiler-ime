
from .lexer import Lexer

def main():
    import sys
    if len(sys.argv) < 2:
        print("Usage: python -m lexical <file.ssl>")
        return
    lx = Lexer.from_file(sys.argv[1])
    for tk in lx:
        print(tk)

if __name__ == "__main__":
    main()
