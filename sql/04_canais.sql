-- Comparativo de canais: taxa do marketplace x margem final
SELECT
    canal,
    COUNT(*)                                        AS pedidos,
    ROUND(SUM(receita_liquida), 2)                  AS receita_liquida,
    ROUND(SUM(taxa_marketplace), 2)                 AS taxas_pagas,
    ROUND(SUM(lucro), 2)                            AS lucro,
    ROUND(100.0 * SUM(lucro) / SUM(receita_liquida), 1) AS margem_pct
FROM vendas
GROUP BY canal
ORDER BY margem_pct DESC;
