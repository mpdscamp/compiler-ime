# Compiler - IME

Projeto completo de compilador da linguagem **SSL**, incluindo as fases:
léxica (`lexical/`), sintática (`syntatic/`), semântica (`semantic/`) e geração de código (`codegen/`).

## Uso rápido

Na raiz do projeto:

```bash
# Executar compilação de um arquivo SSL
python main.py lexical/tests/samples/codigo_teste.ssl

# O código gerado será salvo em:
#   codigo_gerado.txt

Exemplo de saída esperada:

BEGIN_FUNC 0 1
	LOAD_CONST 0
	STORE_REF 1
	...
END_FUNC