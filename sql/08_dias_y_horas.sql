-- 08 · ¿Cuándo se llena?
-- Pedidos promedio de cada hora, según el día de la semana. Los lunes está cerrado.
-- Técnicas: PIVOT, promedio sobre los días abiertos (no sobre los días con venta en esa hora)

WITH abiertos AS (
  SELECT EXTRACT(DAYOFWEEK FROM fecha) AS n, COUNT(DISTINCT fecha) AS dias FROM hamburgueseria.ventas GROUP BY n
),
por_hora AS (
  SELECT EXTRACT(DAYOFWEEK FROM v.fecha) AS num, v.hora, COUNT(DISTINCT v.nro_pedido) / MAX(a.dias) AS pedidos
  FROM hamburgueseria.ventas AS v
  JOIN abiertos AS a ON a.n = EXTRACT(DAYOFWEEK FROM v.fecha)
  GROUP BY num, hora
)
SELECT hora, ROUND(martes, 1) AS martes, ROUND(miercoles, 1) AS miercoles, ROUND(jueves, 1) AS jueves,
       ROUND(viernes, 1) AS viernes, ROUND(sabado, 1) AS sabado, ROUND(domingo, 1) AS domingo
FROM por_hora
PIVOT (SUM(pedidos) FOR num IN (3 AS martes, 4 AS miercoles, 5 AS jueves, 6 AS viernes, 7 AS sabado, 1 AS domingo))
ORDER BY hora;
