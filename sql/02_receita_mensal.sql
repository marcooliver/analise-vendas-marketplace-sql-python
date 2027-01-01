-- Evolução mensal de receita, lucro e margem
SELECT
    strftime('%Y-%m', data)                         AS mes,
    COUNT(*)                                        AS pedidos,
    ROUND(SUM(receita_liquida), 2)                  AS receita_liquida,
    ROUND(SUM(lucro), 2)                            AS lucro,
    ROUND(100.0 * SUM(lucro) / SUM(receita_liquida), 1) AS margem_pct
FROM vendas
GROUP BY mes
ORDER BY mes;
