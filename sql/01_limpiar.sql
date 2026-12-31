-- 01 · Limpiar y armar la base
-- Pregunta: ¿qué filas son ventas de verdad, y cuánto costó cada una?
-- Técnicas: SAFE.PARSE_DATETIME, SAFE_CAST, ROW_NUMBER() para las repetidas, precio por fecha de vigencia, claves y tipos
-- Las tablas crudas entran con todas las columnas como STRING: así ningún valor raro se pierde al cargar.

CREATE OR REPLACE TABLE hamburgueseria.productos AS
SELECT cod_producto, producto, tipo, CAST(envase_para_llevar AS NUMERIC) AS envase_para_llevar
FROM hamburgueseria.crudo_productos;

CREATE OR REPLACE TABLE hamburgueseria.canales AS
SELECT canal, CAST(comision_pct AS NUMERIC) AS comision_pct, lleva_envase = 'SI' AS lleva_envase
FROM hamburgueseria.crudo_canales;

CREATE OR REPLACE TABLE hamburgueseria.recetas AS
SELECT cod_producto, cod_insumo, CAST(cantidad AS NUMERIC) AS cantidad
FROM hamburgueseria.crudo_recetas;

-- Cada precio vale desde su fecha hasta que aparece el siguiente. Se guarda por unidad de receta (gramo, feta, porción)
CREATE OR REPLACE TABLE hamburgueseria.precios_insumos AS
SELECT
  p.cod_insumo, i.insumo, i.origen_precio,
  CAST(p.desde AS DATE) AS desde,
  LEAD(CAST(p.desde AS DATE), 1, DATE '9999-12-31') OVER (PARTITION BY p.cod_insumo ORDER BY p.desde) AS hasta,
  CAST(p.precio_presentacion AS NUMERIC) AS precio_presentacion,
  CAST(CAST(p.precio_presentacion AS NUMERIC) / CAST(i.rinde AS NUMERIC) AS NUMERIC) AS precio_unidad
FROM hamburgueseria.crudo_precios_insumos AS p
JOIN hamburgueseria.crudo_insumos AS i USING (cod_insumo);

-- Qué cuesta hacer cada producto, mes por mes
CREATE OR REPLACE TABLE hamburgueseria.costo_receta AS
SELECT
  m AS mes, r.cod_producto,
  ROUND(SUM(r.cantidad * p.precio_unidad), 2) AS costo_ingredientes
FROM UNNEST(GENERATE_DATE_ARRAY(DATE '2025-12-01', DATE '2026-11-01', INTERVAL 1 MONTH)) AS m
CROSS JOIN hamburgueseria.recetas AS r
JOIN hamburgueseria.precios_insumos AS p
  ON p.cod_insumo = r.cod_insumo AND m >= p.desde AND m < p.hasta
GROUP BY m, r.cod_producto;

-- Mismas filas que el archivo, con cada valor en su tipo y el motivo de descarte
CREATE OR REPLACE TABLE hamburgueseria.ventas_revisadas AS
WITH tipadas AS (
  SELECT
    SAFE_CAST(id_linea AS INT64) AS id_linea,
    SAFE_CAST(nro_pedido AS INT64) AS nro_pedido,
    COALESCE(SAFE.PARSE_DATETIME('%Y-%m-%d %H:%M', fecha_hora), SAFE.PARSE_DATETIME('%d/%m/%Y %H:%M', fecha_hora)) AS fecha_hora,
    -- «SALON», «salon » y «Salón» son lo mismo
    CASE
      WHEN LOWER(TRIM(canal)) LIKE 'app%' THEN 'App de delivery'
      WHEN LOWER(TRIM(canal)) LIKE 'retiro%' THEN 'Retiro'
      WHEN LOWER(TRIM(canal)) LIKE 'sal%' THEN 'Salón'
    END AS canal,
    UPPER(TRIM(cod_producto)) AS cod_producto,
    SAFE_CAST(cantidad AS INT64) AS cantidad,
    SAFE_CAST(REPLACE(precio_unitario, ',', '.') AS NUMERIC) AS precio_unitario,
    estado
  FROM hamburgueseria.crudo_ventas
)
SELECT
  *,
  CASE
    WHEN cod_producto = 'PRUEBA' THEN 'Prueba del sistema'
    WHEN ROW_NUMBER() OVER (PARTITION BY id_linea ORDER BY nro_pedido) > 1 THEN 'Línea repetida'
    WHEN estado = 'Anulado' THEN 'Pedido anulado'
  END AS motivo_descarte
FROM tipadas;

-- La tabla que usan todas las consultas y el tablero: una línea de venta con todo lo que se le descuenta
CREATE OR REPLACE TABLE hamburgueseria.ventas
CLUSTER BY fecha, cod_producto AS
WITH calculada AS (
  SELECT
    v.id_linea, v.nro_pedido, DATE(v.fecha_hora) AS fecha, EXTRACT(HOUR FROM v.fecha_hora) AS hora,
    v.canal, v.cod_producto, v.cantidad, v.precio_unitario,
    v.cantidad * v.precio_unitario AS venta,
    ROUND(v.cantidad * c.costo_ingredientes, 2) AS ingredientes,
    ROUND(v.cantidad * v.precio_unitario * k.comision_pct / 100, 2) AS comision,
    IF(k.lleva_envase, v.cantidad * p.envase_para_llevar, 0) AS envase
  FROM hamburgueseria.ventas_revisadas AS v
  JOIN hamburgueseria.productos AS p USING (cod_producto)
  JOIN hamburgueseria.canales AS k ON k.canal = v.canal
  JOIN hamburgueseria.costo_receta AS c
    ON c.cod_producto = v.cod_producto AND c.mes = DATE_TRUNC(DATE(v.fecha_hora), MONTH)
  WHERE v.motivo_descarte IS NULL
)
SELECT
  *,
  venta - ingredientes - comision - envase AS queda,
  IF(fecha < DATE '2026-06-01', 'Diciembre a mayo', 'Junio a noviembre') AS semestre
FROM calculada;

CREATE OR REPLACE TABLE hamburgueseria.gastos_fijos AS
SELECT CAST(mes AS DATE) AS mes, concepto, CAST(importe AS NUMERIC) AS importe
FROM hamburgueseria.crudo_gastos_fijos;
