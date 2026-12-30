# AGENTS.md — Limpador de CSV (CLI)

## 1. Objetivo
Ferramenta de linha de comando em Python que recebe um arquivo CSV sujo, aplica limpeza determinística, salva o CSV limpo sem alterar o arquivo original e gera um relatório resumido em texto com métricas da limpeza.

## 2. Stack e Restrições
- Python 3.10+
- Dependência única permitida para processamento: `pandas` (plus stdlib: `argparse`, `pathlib`, `re`, `logging`).
- Não usar frameworks web, bancos de dados, Docker ou bibliotecas extras.
- Não modificar nem sobrescrever o arquivo de entrada.
- Código, docstrings e saídas em português do Brasil (pt-BR).

## 3. Estrutura de Arquivos
limpador-csv/
├── AGENTS.md
├── requirements.txt
├── gerar_amostra.py        # Gera dados/sujo.csv com problemas propositais
├── limpar_csv.py           # CLI principal de limpeza
├── dados/
│   ├── sujo.csv            # Entrada (imutável)
│   ├── limpo.csv           # Saída gerada
│   └── resumo.txt          # Relatório de execução
└── README.md               # Instruções curtas de uso

## 4. Regras de Limpeza (`limpar_csv.py`)
Aplicar nesta ordem:
1. **Leitura robusta:** ler com `encoding="utf-8-sig"`, `sep=None`, `engine="python"` para detectar vírgula ou ponto-e-vírgula automaticamente, mantendo strings brutas (`dtype=str`).
2. **Nomes de colunas:** remover espaços extras, converter para `snake_case`, minúsculas e sem acentos.
3. **Espaços em branco:** aplicar `.strip()` em todas as células de texto; transformar strings vazias (`""`, `"null"`, `"N/A"`, `"nan"`, `"-"`) em valores nulos (`NaN`).
4. **Linhas totalmente vazias:** remover.
5. **Duplicatas:** remover linhas duplicadas mantendo a primeira ocorrência (`keep="first"`).
6. **Datas:** detectar colunas cujo nome contenha `data` ou `date` e tentar converter formatos variados (`DD/MM/AAAA`, `AAAA-MM-DD`, `DD-MM-AA`, etc.) usando `dayfirst=True` para o padrão ISO `AAAA-MM-DD`. Datas inválidas viram `NaN`.
7. **Números:** em colunas que contenham `valor`, `preco`, `salario`, `quantidade` ou `id`, limpar espaços/símbolos (`R$`, etc.), padronizar separador decimal (vírgula -> ponto) e converter para numérico quando aplicável (`errors="coerce"`).
8. **Saída:** salvar em UTF-8 sem índice (`index=False`).

## 5. Interface CLI
```bash
python limpar_csv.py --input dados/sujo.csv --output dados/limpo.csv --report dados/resumo.txt
```
- Flags obrigatórias: `--input`.
- Flags opcionais:
  - `--output` (padrão: `<nome>_limpo.csv` no mesmo diretório do input)
  - `--report` (padrão: `resumo.txt` no mesmo diretório do output)
  - `--dry-run`: executa tudo em memória, imprime o resumo no terminal e **não** grava arquivos.

## 6. Relatório (`resumo.txt`)
Deve conter:
- Arquivo de entrada e saída
- Linhas originais vs. linhas finais
- Linhas vazias removidas
- Duplicatas removidas
- Valores nulos por coluna (antes e depois)
- Datas normalizadas / inválidas convertidas para nulo
- Colunas renomeadas

## 7. `gerar_amostra.py`
Deve criar `dados/sujo.csv` com pelo menos 15 linhas contendo:
- Cabeçalhos com espaços, maiúsculas e acentos (ex: `" Nome Completo "`, `"Data de Cadastro"`, `"Valor (R$)"`)
- Linhas duplicadas (exatas e com espaço extra)
- Linha totalmente vazia
- Datas misturadas (`2026-12-01`, `01/12/2026`, `15-11-26`, `"data invalida"`)
- Valores com `R$`, vírgula decimal e espaços
- Células com `N/A`, `-`, vazio e `null`

## 8. Critérios de Pronto
1. `requirements.txt` criado com `pandas`.
2. `gerar_amostra.py` executado com sucesso gerando `dados/sujo.csv`.
3. `limpar_csv.py` testado primeiro com `--dry-run` e depois gerando `dados/limpo.csv` e `dados/resumo.txt`.
4. `README.md` curto explicando instalação e comandos de uso.