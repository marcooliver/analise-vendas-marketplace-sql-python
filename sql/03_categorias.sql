-- Rentabilidade por categoria: quem vende mais nem sempre lucra mais
SELECT
    categoria,
    COUNT(*)                                        AS pedidos,
    ROUND(SUM(receita_liquida), 2)                  AS receita_liquida,
    ROUND(SUM(lucro), 2)                            AS lucro,
    ROUND(100.0 * SUM(lucro) / SUM(receita_liquida), 1) AS margem_pct,
    ROUND(100.0 * AVG(devolvido), 2)                AS taxa_devolucao_pct
FROM vendas
GROUP BY categoria
ORDER BY lucro DESC;
