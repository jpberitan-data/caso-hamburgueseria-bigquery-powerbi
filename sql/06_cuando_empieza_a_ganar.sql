-- 06 · ¿Qué día del mes el local empieza a ganar?
-- Se suma, día por día, lo que queda de las ventas hasta que cubre los gastos fijos.
-- Técnicas: suma acumulada con ventana, QUALIFY, LEFT JOIN para los meses que no llegan

CREATE OR REPLACE TABLE hamburgueseria.dias AS
WITH gastos AS (
  SELECT mes, SUM(importe) AS gastos_fijos FROM hamburgueseria.gastos_fijos GROUP BY mes
),
por_dia AS (
  SELECT fecha, DATE_TRUNC(fecha, MONTH) AS mes, COUNT(DISTINCT nro_pedido) AS pedidos, SUM(venta) AS venta, SUM(queda) AS queda
  FROM hamburgueseria.ventas
  GROUP BY fecha, mes
)
SELECT
  d.fecha, d.mes, EXTRACT(DAY FROM d.fecha) AS dia, d.pedidos, d.venta, d.queda, g.gastos_fijos,
  SUM(d.queda) OVER (PARTITION BY d.mes ORDER BY d.fecha) AS acumulado
FROM por_dia AS d
JOIN gastos AS g USING (mes);

CREATE OR REPLACE TABLE hamburgueseria.meses AS
WITH cruce AS (
  SELECT mes, dia AS dia_que_cubre
  FROM hamburgueseria.dias
  WHERE acumulado >= gastos_fijos
  QUALIFY ROW_NUMBER() OVER (PARTITION BY mes ORDER BY fecha) = 1
)
SELECT
  d.mes, SUM(d.pedidos) AS pedidos, COUNT(*) AS dias_abiertos, SUM(d.venta) AS venta, SUM(d.queda) AS queda, MAX(d.gastos_fijos) AS gastos_fijos,
  SUM(d.queda) - MAX(d.gastos_fijos) AS resultado,
  MAX(c.dia_que_cubre) AS dia_que_cubre,      -- vacío si ese mes no llegó a cubrir los gastos
  CAST(CEIL(MAX(d.gastos_fijos) / (SUM(d.queda) / SUM(d.pedidos))) AS INT64) AS pedidos_para_empatar
FROM hamburgueseria.dias AS d
LEFT JOIN cruce AS c USING (mes)
GROUP BY d.mes;

SELECT * FROM hamburgueseria.meses ORDER BY mes;
