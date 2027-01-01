"""Análise de vendas de marketplace: SQL (SQLite) + pandas + gráficos.

Lê data/vendas_marketplace.csv, carrega em SQLite, executa as consultas
de sql/, exporta resultados em outputs/resultados/ e gráficos em
outputs/graficos/. Imprime os principais insights no terminal.
"""
import sqlite3
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
plt.rcParams.update({"figure.dpi": 130, "font.size": 10,
                     "axes.spines.top": False, "axes.spines.right": False})
AZUL, VERDE, VERMELHO, CINZA = "#1f4e79", "#2e9e6b", "#c0392b", "#7f8c8d"


def carregar() -> tuple[pd.DataFrame, sqlite3.Connection]:
    df = pd.read_csv(RAIZ / "data" / "vendas_marketplace.csv",
                     parse_dates=["data"])
    con = sqlite3.connect(":memory:")
    df.assign(data=df["data"].dt.strftime("%Y-%m-%d")).to_sql(
        "vendas", con, index=False)
    return df, con


def rodar_sql(con: sqlite3.Connection) -> dict[str, pd.DataFrame]:
    resultados = {}
    destino = RAIZ / "outputs" / "resultados"
    destino.mkdir(parents=True, exist_ok=True)
    for arquivo in sorted((RAIZ / "sql").glob("*.sql")):
        nome = arquivo.stem
        resultados[nome] = pd.read_sql(arquivo.read_text(encoding="utf-8"), con)
        resultados[nome].to_csv(destino / f"{nome}.csv", index=False)
    return resultados


def graficos(df: pd.DataFrame, res: dict[str, pd.DataFrame]) -> None:
    pasta = RAIZ / "outputs" / "graficos"
    pasta.mkdir(parents=True, exist_ok=True)

    mensal = res["02_receita_mensal"]
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.bar(mensal["mes"], mensal["receita_liquida"] / 1000, color=AZUL,
           label="Receita líquida (R$ mil)")
    ax.plot(mensal["mes"], mensal["lucro"] / 1000, color=VERDE,
            marker="o", linewidth=2, label="Lucro (R$ mil)")
    ax.set_title("Receita e lucro por mês — 2026 (dados fictícios)")
    ax.set_ylabel("R$ mil")
    ax.legend(frameon=False)
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right")
    fig.tight_layout(); fig.savefig(pasta / "01_receita_lucro_mensal.png"); plt.close(fig)

    cat = res["03_categorias"].sort_values("margem_pct")
    fig, ax = plt.subplots(figsize=(8, 4))
    cores = [VERMELHO if m < 10 else AZUL for m in cat["margem_pct"]]
    ax.barh(cat["categoria"], cat["margem_pct"], color=cores)
    for i, v in enumerate(cat["margem_pct"]):
        ax.text(v + 0.3, i, f"{v:.1f}%", va="center")
    ax.set_title("Margem de lucro por categoria (%)")
    ax.set_xlabel("% da receita líquida")
    fig.tight_layout(); fig.savefig(pasta / "02_margem_categoria.png"); plt.close(fig)

    canal = res["04_canais"].sort_values("margem_pct")
    fig, ax = plt.subplots(figsize=(8, 3.6))
    ax.barh(canal["canal"], canal["margem_pct"], color=VERDE)
    for i, v in enumerate(canal["margem_pct"]):
        ax.text(v + 0.3, i, f"{v:.1f}%", va="center")
    ax.set_title("Margem de lucro por canal de venda (%)")
    ax.set_xlabel("% da receita líquida")
    fig.tight_layout(); fig.savefig(pasta / "03_margem_canal.png"); plt.close(fig)

    # Para onde vai cada R$ 100 de receita
    total = df["receita_liquida"].sum()
    partes = {
        "Custo do produto": df.loc[df.devolvido == 0, "custo_produto"].sum(),
        "Taxa marketplace": df.loc[df.devolvido == 0, "taxa_marketplace"].sum(),
        "Frete (vendedor)": df.loc[df.devolvido == 0, "frete_vendedor"].sum(),
        "Anúncios": df.loc[df.devolvido == 0, "custo_ads"].sum(),
        "Lucro": df["lucro"].sum(),
    }
    fig, ax = plt.subplots(figsize=(8, 3.6))
    esquerda = 0
    for (rotulo, valor), cor in zip(partes.items(),
                                    [CINZA, "#e67e22", "#f1c40f", "#9b59b6", VERDE]):
        pct = 100 * valor / total
        ax.barh(["Cada R$ 100 de receita"], [pct], left=esquerda, color=cor,
                label=f"{rotulo}: R$ {pct:.0f}")
        esquerda += pct
    ax.set_xlim(0, 100)
    ax.set_title("Composição de cada R$ 100 de receita líquida")
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.35),
              ncol=3)
    fig.tight_layout(); fig.savefig(pasta / "04_composicao_receita.png"); plt.close(fig)


def insights(df: pd.DataFrame, res: dict[str, pd.DataFrame]) -> None:
    kpi = res["01_kpis_gerais"].iloc[0]
    cat, canal = res["03_categorias"], res["04_canais"]
    prejuizo = res["05_pedidos_prejuizo"]
    print("\n=== INSIGHTS ===")
    print(f"Pedidos: {int(kpi.pedidos):,} | Receita líquida: "
          f"R$ {kpi.receita_liquida:,.2f} | Lucro: R$ {kpi.lucro_total:,.2f} "
          f"({kpi.margem_pct:.1f}%) | Ticket médio: R$ {kpi.ticket_medio:.2f} "
          f"| Devoluções: {kpi.taxa_devolucao_pct:.2f}%")
    melhor, pior = cat.iloc[0], cat.iloc[-1]
    print(f"Categoria mais lucrativa: {melhor.categoria} "
          f"(R$ {melhor.lucro:,.2f}, margem {melhor.margem_pct:.1f}%)")
    print(f"Menor margem: {cat.loc[cat.margem_pct.idxmin(), 'categoria']} "
          f"({cat.margem_pct.min():.1f}%)")
    print(f"Canal mais rentável: {canal.iloc[0].canal} "
          f"({canal.iloc[0].margem_pct:.1f}%); menos rentável: "
          f"{canal.iloc[-1].canal} ({canal.iloc[-1].margem_pct:.1f}%)")
    pct_prej = 100 * (df.lucro < 0).mean()
    print(f"Pedidos com prejuízo: {pct_prej:.1f}% do total; maior "
          f"concentração em {prejuizo.iloc[0].categoria} "
          f"({prejuizo.iloc[0].pct_prejuizo:.1f}% dos pedidos da categoria)")
    mensal = res["02_receita_mensal"]
    pico = mensal.loc[mensal.receita_liquida.idxmax()]
    print(f"Mês de pico: {pico.mes} com R$ {pico.receita_liquida:,.2f} "
          f"de receita ({int(pico.pedidos):,} pedidos)")


if __name__ == "__main__":
    df, con = carregar()
    resultados = rodar_sql(con)
    graficos(df, resultados)
    insights(df, resultados)
    print("\nResultados em outputs/resultados/ e gráficos em outputs/graficos/")
