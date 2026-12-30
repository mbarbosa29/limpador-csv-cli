# Limpador de CSV

Ferramenta em Python para limpar arquivos CSV de forma determinística, sem alterar o arquivo original.

## Instalação

Requer Python 3.10+.

```bash
pip install -r requirements.txt
python gerar_amostra.py
```

## Uso

Testar sem gravar arquivos (`--dry-run`):

```bash
python limpar_csv.py --input dados/sujo.csv --dry-run
```

Gerar CSV limpo e relatório:

```bash
python limpar_csv.py --input dados/sujo.csv --output dados/limpo.csv --report dados/resumo.txt
```

Se omitidos, `--output` usa `<nome>_limpo.csv` no diretório da entrada e `--report` usa `resumo.txt` no diretório da saída.
