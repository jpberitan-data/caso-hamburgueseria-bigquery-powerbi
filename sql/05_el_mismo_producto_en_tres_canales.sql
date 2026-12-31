-- 05 · El mismo producto, ¿deja lo mismo en el salón que en la app?
-- Noviembre de 2026: un solo mes, para que el precio y el costo de los ingredientes sean iguales en los tres canales.
-- Técnicas: agregación condicional (una columna por canal), diferencia contra una base

WITH por_canal AS (
  SELECT cod_producto, canal, SUM(queda) / SUM(cantidad) AS deja
  FROM hamburgueseria.ventas
  WHERE fecha >= DATE '2026-11-01'
  GROUP BY cod_producto, canal
)
SELECT
  p.producto,
  ROUND(MAX(IF(c.canal = 'Salón', c.deja, NULL)), 2) AS en_salon,
  ROUND(MAX(IF(c.canal = 'Retiro', c.deja, NULL)), 2) AS en_retiro,
  ROUND(MAX(IF(c.canal = 'App de delivery', c.deja, NULL)), 2) AS en_app,
  ROUND(MAX(IF(c.canal = 'Salón', c.deja, NULL)) - MAX(IF(c.canal = 'App de delivery', c.deja, NULL)), 2) AS se_pierde_en_la_app
FROM por_canal AS c
JOIN hamburgueseria.productos AS p USING (cod_producto)
GROUP BY p.producto
ORDER BY se_pierde_en_la_app DESC;
