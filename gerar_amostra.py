"""Gera o arquivo de amostra com problemas propositais para limpeza."""

from pathlib import Path


CONTEUDO = """ Nome Completo ;Data de Cadastro;Valor (R$);Observação
 Ana Souza ;2026-12-01;R$ 1.250,50;ok
 Bruno Lima ;01/12/2026;R$ 980,00;N/A
Carla Dias;15-11-26;75,25;-
 Daniel Alves ;data invalida;R$ 2.100,00;null
Eduarda Melo;2026-11-20;R$ 300,10;
 Ana Souza ;2026-12-01;R$ 1.250,50;ok
  Ana Souza  ; 2026-12-01 ; R$ 1.250,50 ; ok 
Fábio Costa;05/12/2026;R$ 1.500,00;pago
Gabriela Rocha;30-11-2026;890,99;-
Hugo Nunes;2026-12-03;R$ 45,00;N/A
Iris Pinto;;R$ 120,00;null
João Pedro;2026-13-45;R$ 500,00;
;;; 
Karen Lopes;10/12/2026;R$ 2.300,75;ok
Lucas Martins;11/12/2026;R$ 60,00;-
Marina Alves;12/12/2026;R$ 780,20;N/A
"""


def main() -> None:
    """Cria dados/sujo.csv em UTF-8, preservando os problemas da amostra."""
    destino = Path("dados") / "sujo.csv"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(CONTEUDO, encoding="utf-8")
    print(f"Amostra gerada em: {destino}")


if __name__ == "__main__":
    main()
