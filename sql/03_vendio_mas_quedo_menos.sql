-- 03 · Vendió más. ¿Le quedó más?
-- Compara los seis primeros meses con los seis últimos.
-- Técnicas: agregación por período, ROLLUP para el total, división segura

SELECT
  COALESCE(semestre, 'Los 12 meses') AS periodo,
  COUNT(DISTINCT nro_pedido) AS pedidos,
  SUM(venta) AS venta,
  SUM(ingredientes) AS ingredientes,
  SUM(comision) AS comision,
  SUM(envase) AS envase,
  SUM(queda) AS queda,
  ROUND(100 * SAFE_DIVIDE(SUM(queda), SUM(venta)), 1) AS de_cada_100_quedan,
  ROUND(100 * SAFE_DIVIDE(COUNT(DISTINCT IF(canal = 'App de delivery', nro_pedido, NULL)), COUNT(DISTINCT nro_pedido)), 1) AS pct_pedidos_por_app
FROM hamburgueseria.ventas
GROUP BY ROLLUP (semestre)
ORDER BY periodo;
