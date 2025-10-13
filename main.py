
# Main driver: lex -> parse -> (optional semantic) -> codegen -> codigo_gerado.txt
from syntatic.parser import parse_file
from semantic.analyzer import analyze_program
from codegen.generator import CodeGen

def main(path: str):
    prog = parse_file(path)
    # opcional: validar semântica (lança SemError se houver problemas)
    analyze_program(prog)
    # gerar código
    cg = CodeGen()
    text = cg.gen_program(prog)
    with open("codigo_gerado.txt", "w", encoding="utf-8") as f:
        f.write(text)

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python main.py <file.ssl>")
    else:
        main(sys.argv[1])
