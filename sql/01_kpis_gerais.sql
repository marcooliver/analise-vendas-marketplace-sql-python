-- KPIs gerais da operação
SELECT
    COUNT(*)                                        AS pedidos,
    ROUND(SUM(receita_liquida), 2)                  AS receita_liquida,
    ROUND(SUM(lucro), 2)                            AS lucro_total,
    ROUND(100.0 * SUM(lucro) / SUM(receita_liquida), 1) AS margem_pct,
    ROUND(AVG(receita_bruta), 2)                    AS ticket_medio,
    ROUND(100.0 * AVG(devolvido), 2)                AS taxa_devolucao_pct
FROM vendas;
