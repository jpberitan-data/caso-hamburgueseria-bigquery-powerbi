-- 02 · Controlar antes de mirar resultados
-- Pregunta: ¿puedo confiar en la base?
-- Técnicas: ASSERT. Si un control no se cumple, BigQuery corta y muestra el mensaje.

ASSERT (SELECT COUNT(*) FROM hamburgueseria.crudo_ventas)
     = (SELECT COUNT(*) FROM hamburgueseria.ventas)
     + (SELECT COUNTIF(motivo_descarte IS NOT NULL) FROM hamburgueseria.ventas_revisadas)
  AS 'Hay filas que no están ni en las ventas ni en las descartadas';

ASSERT NOT EXISTS (SELECT id_linea FROM hamburgueseria.ventas GROUP BY id_linea HAVING COUNT(*) > 1)
  AS 'Hay líneas repetidas';

ASSERT NOT EXISTS (
  SELECT 1 FROM hamburgueseria.ventas_revisadas
  WHERE fecha_hora IS NULL OR cantidad IS NULL OR precio_unitario IS NULL OR id_linea IS NULL OR canal IS NULL)
  AS 'Quedó un valor sin poder leer';

ASSERT NOT EXISTS (
  SELECT cod_producto FROM hamburgueseria.costo_receta GROUP BY cod_producto HAVING COUNT(*) != 12)
  AS 'A un producto le falta el costo de algún mes';

ASSERT (SELECT COUNT(*) FROM hamburgueseria.recetas) * 12
     = (SELECT COUNT(*) FROM hamburgueseria.recetas AS r
        CROSS JOIN UNNEST(GENERATE_DATE_ARRAY(DATE '2025-12-01', DATE '2026-11-01', INTERVAL 1 MONTH)) AS m
        JOIN hamburgueseria.precios_insumos AS p ON p.cod_insumo = r.cod_insumo AND m >= p.desde AND m < p.hasta)
  AS 'Un ingrediente no tiene precio, o tiene dos, en algún mes';

ASSERT (SELECT ROUND(SUM(venta) - SUM(ingredientes) - SUM(comision) - SUM(envase) - SUM(queda), 2) FROM hamburgueseria.ventas) = 0
  AS 'La cuenta de lo que queda no cierra';

ASSERT NOT EXISTS (SELECT nro_pedido FROM hamburgueseria.ventas GROUP BY nro_pedido HAVING COUNT(DISTINCT canal) > 1)
  AS 'Un pedido aparece en dos canales';

-- Cada fila del archivo, con su destino
SELECT COALESCE(motivo_descarte, 'Venta válida') AS destino, COUNT(*) AS filas
FROM hamburgueseria.ventas_revisadas
GROUP BY destino
ORDER BY filas DESC;
