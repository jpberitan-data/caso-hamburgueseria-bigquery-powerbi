-- 07 · Subieron los ingredientes. ¿Cuál pesa de verdad?
-- Los precios de góndola son reales (Defensa del Consumidor). Se mira cuánto movió cada uno el costo de la Clásica.
-- Técnicas: comparación de puntas con vigencias, aporte de cada parte a la suba total

-- El precio de cada ingrediente mes por mes, con diciembre de 2025 = 100, y lo que pone en una Clásica
CREATE OR REPLACE TABLE hamburgueseria.precios_por_mes AS
SELECT
  m AS mes, p.insumo, p.origen_precio, p.precio_presentacion,
  ROUND(100 * p.precio_presentacion / FIRST_VALUE(p.precio_presentacion) OVER (PARTITION BY p.insumo ORDER BY m), 1) AS indice,
  ROUND(p.precio_unidad * r.cantidad, 2) AS en_la_clasica
FROM UNNEST(GENERATE_DATE_ARRAY(DATE '2025-12-01', DATE '2026-11-01', INTERVAL 1 MONTH)) AS m
JOIN hamburgueseria.precios_insumos AS p ON m >= p.desde AND m < p.hasta
JOIN hamburgueseria.recetas AS r ON r.cod_insumo = p.cod_insumo AND r.cod_producto = 'HAM-01';

WITH puntas AS (
  SELECT
    p.insumo, p.origen_precio, r.cantidad,
    MAX(IF(DATE '2025-12-01' >= p.desde AND DATE '2025-12-01' < p.hasta, p.precio_presentacion, NULL)) AS precio_dic,
    MAX(IF(DATE '2026-11-01' >= p.desde AND DATE '2026-11-01' < p.hasta, p.precio_presentacion, NULL)) AS precio_nov,
    MAX(IF(DATE '2025-12-01' >= p.desde AND DATE '2025-12-01' < p.hasta, p.precio_unidad, NULL)) * r.cantidad AS costo_dic,
    MAX(IF(DATE '2026-11-01' >= p.desde AND DATE '2026-11-01' < p.hasta, p.precio_unidad, NULL)) * r.cantidad AS costo_nov
  FROM hamburgueseria.recetas AS r
  JOIN hamburgueseria.precios_insumos AS p USING (cod_insumo)
  WHERE r.cod_producto = 'HAM-01'
  GROUP BY p.insumo, p.origen_precio, r.cantidad
)
SELECT
  insumo, origen_precio, precio_dic, precio_nov,
  ROUND(100 * (precio_nov / precio_dic - 1), 1) AS subio_pct,
  ROUND(costo_dic, 2) AS en_la_clasica_dic,
  ROUND(costo_nov, 2) AS en_la_clasica_nov,
  ROUND(costo_nov, 2) - ROUND(costo_dic, 2) AS pesos_de_mas
FROM puntas
ORDER BY pesos_de_mas DESC;
