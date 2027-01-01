-- Quantos pedidos dão prejuízo e onde eles se concentram
SELECT
    categoria,
    COUNT(*)                                        AS pedidos_total,
    SUM(CASE WHEN lucro < 0 THEN 1 ELSE 0 END)      AS pedidos_prejuizo,
    ROUND(100.0 * AVG(CASE WHEN lucro < 0 THEN 1.0 ELSE 0 END), 1)
                                                    AS pct_prejuizo,
    ROUND(SUM(CASE WHEN lucro < 0 THEN lucro ELSE 0 END), 2)
                                                    AS prejuizo_acumulado
FROM vendas
GROUP BY categoria
ORDER BY pct_prejuizo DESC;
