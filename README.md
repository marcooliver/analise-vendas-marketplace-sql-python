# Análise de Vendas em Marketplace — SQL + Python

Projeto de portfólio de análise de dados: a partir de **12.000 pedidos
simulados** de um vendedor de marketplace ao longo de 2026, respondo onde o
dinheiro realmente sobra — por categoria, por canal de venda e ao longo do
tempo — considerando custo do produto, taxa do marketplace, frete pago pelo
vendedor, investimento em anúncios e devoluções.

> ⚠️ **Dados 100% fictícios**, gerados por script com seed fixa
> (`src/gerar_dataset.py`). Nenhuma informação real de empresa ou cliente
> foi utilizada. Os parâmetros (taxas, sazonalidade, devoluções) foram
> calibrados para refletir ordens de grandeza típicas do varejo online
> brasileiro.

## Perguntas de negócio

1. Qual é a margem real da operação, depois de todas as taxas e custos?
2. Qual categoria lucra mais — e qual tem a melhor margem percentual?
3. Vale mais a pena vender no marketplace ou na loja própria?
4. Quantos pedidos dão prejuízo, e onde eles se concentram?
5. Como a sazonalidade (Dia das Mães, Black Friday, Natal) afeta receita e lucro?

## Principais insights

| Indicador | Valor |
|---|---|
| Pedidos analisados | 12.000 |
| Receita líquida | R$ 2.692.477,72 |
| Lucro total | R$ 535.556,95 (**19,9%** de margem) |
| Ticket médio | R$ 236,29 |
| Taxa de devolução | 4,42% |

- **Eletrônicos é a categoria que mais lucra em R$** (R$ 170.606), mas tem a
  **menor margem percentual (13,7%)** e a segunda maior taxa de devolução
  (6,32%). É volume com risco: 7,2% dos pedidos da categoria fecham no
  prejuízo.
- **Beleza e Cuidados tem a melhor margem (30,1%)**, seguida de Papelaria e
  Escritório (28,9%) — categorias de ticket baixo e custo de produto
  proporcionalmente menor.
- **Loja própria rende 30,1% de margem**, contra 19,5% no Mercado Livre,
  18,6% na Amazon e **17,0% na Shopee** — a diferença é quase toda a taxa do
  marketplace. O marketplace traz volume (88% dos pedidos), a loja própria
  traz margem: a estratégia é usar um para adquirir cliente e o outro para
  rentabilizar.
- **4,8% dos pedidos dão prejuízo**, concentrados em Eletrônicos e Beleza —
  justamente as categorias com mais devolução. Reduzir devolução nessas duas
  frentes ataca o prejuízo na origem.
- **Novembro (Black Friday) é o mês de pico**: R$ 373.606 de receita e 1.674
  pedidos — quase o dobro de um mês comum. Estoque e anúncios precisam estar
  prontos antes, não durante.

![Receita e lucro por mês](outputs/graficos/01_receita_lucro_mensal.png)
![Margem por categoria](outputs/graficos/02_margem_categoria.png)
![Margem por canal](outputs/graficos/03_margem_canal.png)
![Composição de cada R$ 100 de receita](outputs/graficos/04_composicao_receita.png)

## Método

1. **Geração dos dados** (`src/gerar_dataset.py`): simulação com `numpy`
   (seed 42) de 12.000 pedidos em 2026, com sazonalidade mensal, 6 categorias,
   4 canais com taxas distintas, frete grátis acima de R$ 79 pago pelo
   vendedor, anúncios em ~35% dos pedidos e devoluções por categoria.
2. **SQL** (`sql/`): o CSV é carregado em SQLite e respondido com 5 consultas
   — KPIs gerais, evolução mensal, rentabilidade por categoria, comparativo
   de canais e pedidos com prejuízo.
3. **Análise e gráficos** (`src/analise.py`): `pandas` executa as consultas,
   exporta os resultados em CSV e gera os gráficos com `matplotlib`.

## Estrutura do projeto

```
github-projeto-dados/
├── data/
│   └── vendas_marketplace.csv      # dataset gerado (12.000 pedidos)
├── sql/
│   ├── 01_kpis_gerais.sql
│   ├── 02_receita_mensal.sql
│   ├── 03_categorias.sql
│   ├── 04_canais.sql
│   └── 05_pedidos_prejuizo.sql
├── src/
│   ├── gerar_dataset.py            # simulação dos dados (seed fixa)
│   └── analise.py                  # SQL + pandas + gráficos + insights
├── outputs/
│   ├── graficos/                   # PNGs usados neste README
│   └── resultados/                 # CSVs de cada consulta SQL
├── requirements.txt
└── README.md
```

## Como rodar

```bash
pip install -r requirements.txt
python src/gerar_dataset.py   # gera data/vendas_marketplace.csv
python src/analise.py         # consultas, gráficos e insights no terminal
```

## Tecnologias

Python · pandas · NumPy · SQL (SQLite) · matplotlib

---

*Projeto de estudo/portfólio de Marcos Oliveira — análise de dados com foco em
operações e varejo online.*
