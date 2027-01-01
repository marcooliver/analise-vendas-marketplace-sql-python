"""Gera um dataset fictício e realista de vendas de marketplace.

Todos os dados são simulados (seed fixa) — nenhuma informação real de
empresa, cliente ou operação foi utilizada.
"""
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
N_PEDIDOS = 12_000
RAIZ = Path(__file__).resolve().parents[1]

CATEGORIAS = {
    # categoria: (preço médio, custo % do preço, peso nas vendas)
    "Eletrônicos": (420, 0.68, 0.18),
    "Casa e Cozinha": (145, 0.52, 0.22),
    "Beleza e Cuidados": (78, 0.44, 0.17),
    "Esporte e Lazer": (165, 0.55, 0.13),
    "Papelaria e Escritório": (52, 0.47, 0.16),
    "Pet Shop": (64, 0.50, 0.14),
}

CANAIS = {
    # canal: (taxa % sobre a venda, peso)
    "Mercado Livre": (0.14, 0.42),
    "Shopee": (0.16, 0.30),
    "Amazon": (0.15, 0.16),
    "Loja própria": (0.03, 0.12),
}

REGIOES = {"Sudeste": 0.46, "Sul": 0.19, "Nordeste": 0.18,
           "Centro-Oeste": 0.10, "Norte": 0.07}


def gerar() -> pd.DataFrame:
    rng = np.random.default_rng(SEED)

    # Datas ao longo de 2026, com sazonalidade (picos em mai, nov e dez)
    dias = pd.date_range("2026-01-01", "2026-12-31", freq="D")
    peso_dia = np.ones(len(dias))
    for i, d in enumerate(dias):
        if d.month == 5:
            peso_dia[i] = 1.35   # Dia das Mães
        elif d.month == 11:
            peso_dia[i] = 1.90   # Black Friday
        elif d.month == 12:
            peso_dia[i] = 1.55   # Natal
        elif d.month in (1, 2):
            peso_dia[i] = 0.80   # pós-festas
        if d.weekday() >= 5:
            peso_dia[i] *= 1.15  # fim de semana
    datas = rng.choice(dias, size=N_PEDIDOS, p=peso_dia / peso_dia.sum())
    datas = pd.to_datetime(datas)

    cats = list(CATEGORIAS)
    categoria = rng.choice(cats, size=N_PEDIDOS,
                           p=[CATEGORIAS[c][2] for c in cats])
    canais = list(CANAIS)
    canal = rng.choice(canais, size=N_PEDIDOS,
                       p=[CANAIS[c][1] for c in canais])
    regiao = rng.choice(list(REGIOES), size=N_PEDIDOS,
                        p=list(REGIOES.values()))

    preco_base = np.array([CATEGORIAS[c][0] for c in categoria], dtype=float)
    custo_pct = np.array([CATEGORIAS[c][1] for c in categoria])
    taxa_pct = np.array([CANAIS[c][0] for c in canal])

    # Preço com variação log-normal em torno do preço médio da categoria
    preco_unit = np.round(preco_base * rng.lognormal(0, 0.35, N_PEDIDOS), 2)
    quantidade = rng.choice([1, 2, 3, 4], size=N_PEDIDOS,
                            p=[0.72, 0.18, 0.07, 0.03])

    receita_bruta = np.round(preco_unit * quantidade, 2)
    custo_produto = np.round(receita_bruta * custo_pct
                             * rng.normal(1, 0.04, N_PEDIDOS), 2)
    taxa_marketplace = np.round(receita_bruta * taxa_pct, 2)

    # Frete: grátis acima de R$ 79 (custo do vendedor), senão pago pelo cliente
    frete_vendedor = np.where(
        receita_bruta >= 79,
        np.round(rng.normal(18, 5, N_PEDIDOS).clip(6), 2), 0.0)

    # Investimento em anúncios em ~35% dos pedidos
    tem_ads = rng.random(N_PEDIDOS) < 0.35
    custo_ads = np.where(tem_ads,
                         np.round(receita_bruta * rng.uniform(0.02, 0.09, N_PEDIDOS), 2),
                         0.0)

    # Devoluções: ~4,5%, mais frequentes em Eletrônicos e Beleza
    p_dev = np.where(np.isin(categoria, ["Eletrônicos", "Beleza e Cuidados"]),
                     0.065, 0.035)
    devolvido = rng.random(N_PEDIDOS) < p_dev

    lucro = np.round(receita_bruta - custo_produto - taxa_marketplace
                     - frete_vendedor - custo_ads, 2)
    # Pedido devolvido: receita estornada, sobra o custo de logística reversa
    lucro = np.where(devolvido, -np.round(rng.normal(22, 6, N_PEDIDOS).clip(8), 2), lucro)
    receita_liquida = np.where(devolvido, 0.0, receita_bruta)

    df = pd.DataFrame({
        "pedido_id": np.arange(1, N_PEDIDOS + 1),
        "data": datas.strftime("%Y-%m-%d"),
        "categoria": categoria,
        "canal": canal,
        "regiao": regiao,
        "quantidade": quantidade,
        "preco_unitario": preco_unit,
        "receita_bruta": receita_bruta,
        "receita_liquida": receita_liquida,
        "custo_produto": custo_produto,
        "taxa_marketplace": taxa_marketplace,
        "frete_vendedor": frete_vendedor,
        "custo_ads": custo_ads,
        "devolvido": devolvido.astype(int),
        "lucro": lucro,
    }).sort_values("data").reset_index(drop=True)
    df["pedido_id"] = np.arange(1, N_PEDIDOS + 1)
    return df


if __name__ == "__main__":
    df = gerar()
    destino = RAIZ / "data" / "vendas_marketplace.csv"
    destino.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(destino, index=False)
    print(f"{len(df):,} pedidos gerados -> {destino}")
    print(df.head(3).to_string(index=False))
