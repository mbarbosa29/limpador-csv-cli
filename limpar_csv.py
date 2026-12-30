"""CLI para limpeza determinística de arquivos CSV e geração de relatório."""

import argparse
import logging
import re
import unicodedata
from pathlib import Path

import pandas as pd

NULOS_TEXTO = {"", "null", "n/a", "nan", "-"}
COLUNAS_NUMERICAS = ("valor", "preco", "salario", "quantidade", "id")

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")


def remover_acentos(texto: str) -> str:
    """Remove marcas de acentuação de um texto."""
    return "".join(
        c for c in unicodedata.normalize("NFKD", texto)
        if not unicodedata.combining(c)
    )


def para_snake_case(nome: str) -> str:
    """Normaliza o nome da coluna para snake_case sem acentos e em minúsculas."""
    limpo = remover_acentos(nome.strip().lower())
    limpo = re.sub(r"[^a-z0-9]+", "_", limpo)
    return limpo.strip("_")


def limpar_numero(valor):
    """Remove símbolos monetários e padroniza o separador decimal."""
    if pd.isna(valor):
        return valor
    texto = str(valor).strip()
    texto = re.sub(r"[R$\s]", "", texto, flags=re.IGNORECASE)
    if "," in texto and "." in texto:
        texto = texto.replace(".", "").replace(",", ".")
    else:
        texto = texto.replace(",", ".")
    return texto


def converter_data(serie: pd.Series) -> pd.Series:
    """Converte datas para AAAA-MM-DD priorizando ISO (ano primeiro) sobre dia primeiro."""
    texto = serie.astype("string").str.strip()
    resultado = pd.Series(pd.NaT, index=serie.index, dtype="datetime64[ns]")
    mascara_iso = texto.str.match(r"^\d{4}[-/]\d{1,2}[-/]\d{1,2}$", na=False)

    if mascara_iso.any():
        resultado.loc[mascara_iso] = pd.to_datetime(
            texto.loc[mascara_iso], format="mixed", dayfirst=False, errors="coerce"
        )
    mascara_restante = texto.notna() & ~mascara_iso
    if mascara_restante.any():
        resultado.loc[mascara_restante] = pd.to_datetime(
            texto.loc[mascara_restante], format="mixed", dayfirst=True, errors="coerce"
        )
    return resultado.dt.strftime("%Y-%m-%d")


def limpar_dados(df: pd.DataFrame):
    """Aplica as regras de limpeza na ordem definida e retorna dados e métricas."""
    df = df.copy()
    originais_cols = list(df.columns)
    novas_cols = [para_snake_case(c) for c in originais_cols]
    renomeadas = [
        f"{a} -> {b}" for a, b in zip(originais_cols, novas_cols) if a != b
    ]
    df.columns = novas_cols

    # 3. Espaços em branco e padronização de nulos textuais.
    for col in df.columns:
        serie = df[col].astype("string").str.strip()
        df[col] = serie.where(~serie.str.lower().isin(NULOS_TEXTO), pd.NA)

    # Contabiliza nulos "antes" após unificar "", "null", "N/A", "nan" e "-" como nulos.
    nulos_antes = {c: int(df[c].isna().sum()) for c in df.columns}

    # 4. Linhas totalmente vazias.
    vazias_masc = df.isna().all(axis=1)
    linhas_vazias = int(vazias_masc.sum())
    df = df.loc[~vazias_masc]

    # 5. Duplicatas mantendo a primeira ocorrência.
    antes_dedup = len(df)
    df = df.drop_duplicates(keep="first")
    duplicatas = int(antes_dedup - len(df))

    # 6. Datas.
    datas_info = []
    for col in df.columns:
        if "data" in col or "date" in col:
            nao_nulos_antes = int(df[col].notna().sum())
            convertida = converter_data(df[col])
            validas = int(convertida.notna().sum())
            invalidas = max(0, nao_nulos_antes - validas)
            df[col] = convertida
            datas_info.append((col, validas, invalidas))

    # 7. Números.
    for col in df.columns:
        if any(chave in col for chave in COLUNAS_NUMERICAS):
            df[col] = pd.to_numeric(df[col].map(limpar_numero), errors="coerce")

    df = df.reset_index(drop=True)
    nulos_depois = {c: int(df[c].isna().sum()) for c in df.columns}
    metricas = {
        "colunas_originais": originais_cols,
        "renomeadas": renomeadas,
        "linhas_finais": len(df),
        "vazias": linhas_vazias,
        "duplicatas": duplicatas,
        "nulos_antes": nulos_antes,
        "nulos_depois": nulos_depois,
        "datas": datas_info,
    }
    return df, metricas


def montar_relatorio(entrada: Path, saida: Path, linhas_originais: int, metricas: dict) -> str:
    """Monta o texto do relatório resumido da limpeza."""
    linhas = [
        "RESUMO DA LIMPEZA DE CSV",
        "========================",
        f"Arquivo de entrada: {entrada}",
        f"Arquivo de saída: {saida}",
        f"Linhas originais: {linhas_originais}",
        f"Linhas finais: {metricas['linhas_finais']}",
        f"Linhas vazias removidas: {metricas['vazias']}",
        f"Duplicatas removidas: {metricas['duplicatas']}",
        "",
        "Valores nulos por coluna (antes -> depois):",
    ]
    for col in metricas["nulos_antes"]:
        linhas.append(
            f"  - {col}: {metricas['nulos_antes'][col]} -> {metricas['nulos_depois'][col]}"
        )
    linhas.append("")
    linhas.append("Datas normalizadas / inválidas convertidas para nulo:")
    if metricas["datas"]:
        for col, normalizadas, invalidas in metricas["datas"]:
            linhas.append(
                f"  - {col}: {normalizadas} normalizadas / {invalidas} inválidas para nulo"
            )
    else:
        linhas.append("  - Nenhuma coluna de data encontrada.")
    linhas.append("")
    linhas.append("Colunas renomeadas:")
    if metricas["renomeadas"]:
        linhas.extend(f"  - {item}" for item in metricas["renomeadas"])
    else:
        linhas.append("  - Nenhuma coluna renomeada.")
    return "\n".join(linhas) + "\n"


def main() -> None:
    """Executa a limpeza via linha de comando."""
    parser = argparse.ArgumentParser(description="Limpa um arquivo CSV de forma determinística.")
    parser.add_argument("--input", required=True, type=Path, help="Caminho do CSV de entrada.")
    parser.add_argument("--output", type=Path, help="Caminho do CSV limpo de saída.")
    parser.add_argument("--report", type=Path, help="Caminho do relatório de resumo.")
    parser.add_argument("--dry-run", action="store_true", help="Executa sem gravar arquivos.")
    args = parser.parse_args()

    entrada: Path = args.input
    if not entrada.exists():
        parser.error(f"Arquivo de entrada não encontrado: {entrada}")

    saida = args.output or entrada.with_name(f"{entrada.stem}_limpo.csv")
    relatorio = args.report or saida.parent / "resumo.txt"
    if not args.dry_run and saida.resolve() == entrada.resolve():
        parser.error("O arquivo de saída não pode sobrescrever o arquivo de entrada.")

    try:
        df_bruto = pd.read_csv(
            entrada,
            encoding="utf-8-sig",
            sep=None,
            engine="python",
            dtype=str,
            keep_default_na=False,
            skip_blank_lines=False,
        )
    except pd.errors.EmptyDataError:
        df_bruto = pd.DataFrame()
    linhas_originais = len(df_bruto)
    df_limpo, metricas = limpar_dados(df_bruto)
    texto_relatorio = montar_relatorio(entrada, saida, linhas_originais, metricas)

    if args.dry_run:
        print(texto_relatorio, end="")
        logging.info("Modo --dry-run: nenhum arquivo foi gravado.")
        return

    saida.parent.mkdir(parents=True, exist_ok=True)
    relatorio.parent.mkdir(parents=True, exist_ok=True)
    df_limpo.to_csv(saida, index=False, encoding="utf-8")
    relatorio.write_text(texto_relatorio, encoding="utf-8")
    logging.info("CSV limpo salvo em %s e relatório em %s", saida, relatorio)


if __name__ == "__main__":
    main()
