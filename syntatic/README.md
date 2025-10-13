# Estrutura do Analisador Sintático SSL

Esta pasta implementa a **fase sintática** do compilador da linguagem SSL, conforme a gramática definida no Capítulo 2.1 do livro *Compiladores (v1.2.3)*.

---

## 📁 Estrutura

syntatic/
│
├── ast.py            # Define a Árvore Sintática Abstrata (AST)
├── parser.py         # Parser recursivo descendente (analisador sintático)
└── tests/            # Testes unitários
    ├── test_parse_valid.py
    ├── test_parse_types.py
    └── test_precedence.py

---

## 🧠 Descrição dos arquivos

### `ast.py`
Define as classes que representam os **nós da AST**, incluindo:
- **Declarações:** `VarDecl`, `TypeDecl`, `FuncDecl`
- **Comandos:** `IfStmt`, `WhileStmt`, `DoWhileStmt`, `AssignStmt`, `BreakStmt`, `ContinueStmt`
- **Expressões:** `EBinOp`, `EUnOp`, `ECall`, `ENum`, `EString`, `ELValue`, etc.
- **Tipos:** `TypeName`, `ArrayType`, `StructType`, `AliasType`

### `parser.py`
Implementa o **analisador sintático recursivo**, que:
- Lê tokens do léxico (`lexical/lexer.py`)
- Segue a gramática completa da SSL
- Gera automaticamente a AST correspondente
- Lança `ParseError` com linha e coluna em caso de erro sintático

### `tests/`
Contém testes unitários de parsing:
- **`test_parse_valid.py`** → programa completo válido (`function`, `var`, `assign`, etc.)
- **`test_parse_types.py`** → declaração de `type` (alias, array, struct)
- **`test_precedence.py`** → precedência e associatividade de operadores

---

## ▶️ Uso rápido

```bash
# Rodar parser e imprimir AST (exemplo)
python -m syntatic.parser lexical/tests/samples/valid1.ssl

Ou no código Python:

from syntatic.parser import parse_file
prog = parse_file("lexical/tests/samples/valid1.ssl")
print(prog)

✅ Testes

python -m unittest discover -s syntatic/tests -v

📚 Observações

    O parser segue a gramática exata da SSL, incluindo precedência entre &&, ||, +, -, *, /.

    Produz uma AST limpa e estruturada, compatível com o analisador semântico.

    Todos os erros são detectados com localização precisa (linha:coluna).