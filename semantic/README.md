# Estrutura do Analisador Semântico SSL

Esta pasta implementa a **fase semântica** do compilador da linguagem SSL.
---

## 🧠 Descrição dos arquivos

### `typesys.py`
Define o **sistema de tipos** da linguagem SSL:
- Tipos básicos: `integer`, `char`, `boolean`, `string`
- Tipos compostos: `Array`, `Struct`, `Alias`, `FunctionType`
- Função `type_eq(a, b)` para comparar tipos aninhados e alias resolvidos.

### `analyzer.py`
Implementa o **analisador semântico**, responsável por:
- Criar e gerenciar escopos (`Scope`)
- Resolver tipos definidos pelo usuário (`type`, `array`, `struct`, `alias`)
- Verificar:
  - Variáveis e funções declaradas/duplicadas
  - Tipos corretos em expressões e atribuições
  - Aridade e tipos de parâmetros em chamadas de função
  - Uso correto de `LV` (`.`, `[]`, `++`, `--`)
- Lança `SemError` em caso de erro semântico.

---

## ▶️ Uso rápido

```python
from syntatic.parser import parse_file
from semantic.analyzer import analyze_program

prog = parse_file("lexical/tests/samples/valid1.ssl")
analyzer = analyze_program(prog)  # Erros levantam SemError

✅ Testes

python -m unittest discover -s semantic/tests -v

test_semantic_ok.py

Verifica que um programa completo (com funções, arrays e structs) não contém erros.
test_semantic_errors.py

Verifica que o analisador detecta:

    Variável não declarada

    Tipos incompatíveis

    Índice de array não-inteiro

    Campo inexistente

    Chamada de função com aridade errada