# Estrutura do Analisador Léxico

Compiler/
  lexical/
    tokens.py
    tables.py
    lexer.py
    __main__.py

  lexical/tests/
    __init__.py
    common.py
    test_ids_ascii.py
    test_numbers_strings_chars.py
    test_keywords_ops.py
    test_crlf.py
    samples/
      valid1.ssl
      ids_and_keywords.ssl
      crlf_windows.ssl
      bad_unterminated_string.ssl
      bad_empty_char.ssl
      bad_char_no_close.ssl
      no_underscore_ids.ssl
      unicode_reject.ssl

## Uso rápido

### Listar tokens

No diretório `Compiler`:

```bash
python -m lexical lexical/tests/samples/valid1.ssl
```

### Rodar testes unitários

No diretório `Compiler`:

```bash
python -m unittest discover -s lexical/tests -v
```
