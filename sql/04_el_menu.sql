-- 04 · ¿Qué hamburguesa deja plata?
-- La más vendida contra la que más deja, cada una con todo lo que se le descuenta.
-- Técnicas: RANK en dos órdenes distintos, comparación de puestos

SELECT
  p.producto, p.tipo,
  SUM(v.cantidad) AS unidades,
  SUM(v.venta) AS venta,
  SUM(v.queda) AS queda,
  ROUND(SUM(v.queda) / SUM(v.cantidad), 2) AS deja_cada_una,
  ROUND(100 * SUM(v.queda) / SUM(v.venta), 1) AS de_cada_100_quedan,
  RANK() OVER (ORDER BY SUM(v.cantidad) DESC) AS puesto_por_unidades,
  RANK() OVER (ORDER BY SUM(v.queda) / SUM(v.venta) DESC) AS puesto_por_lo_que_deja
FROM hamburgueseria.ventas AS v
JOIN hamburgueseria.productos AS p USING (cod_producto)
WHERE p.tipo IN ('Hamburguesa', 'Combo')
GROUP BY p.producto, p.tipo
ORDER BY unidades DESC;
