# Vendió 18,6% más. ¿Le quedó 18,6% más?

Una hamburguesería de Montevideo vende más que nunca y a fin de mes no lo nota. Este caso busca por qué: una base en **BigQuery** con cada pedido, cada receta y cada precio, y un tablero en **Power BI** que lee de ahí. Compara junio a noviembre de 2026 con los seis meses anteriores.

> **La hamburguesería es inventada.** Los pedidos, las recetas y los gastos se crearon con un programa, con errores a propósito como los de cualquier sistema. Los precios de los ingredientes de góndola son **reales**: promedios del país que publica Defensa del Consumidor (Sistema de Información de Precios al Consumidor, MEF). El pan y otros marcados como «Inventado» no.

![Tablero: resumen](capturas/tablero-resumen.png)

## Qué dicen los datos

Diciembre de 2025 a noviembre de 2026, en pesos uruguayos.

1. **Vendió 18,6% más y le quedó 10,2% más.** La segunda mitad tuvo 5 días abiertos más y precios 6,3% más altos: por día, la venta subió 14,8%.
2. **Creció por la app.** 1.285 pedidos más por ahí y 556 menos en el salón. De cada $ 100 vendidos quedan $ 57,7; antes quedaban $ 62,2.
3. **La que más sale es la que menos deja.** El combo doble cheddar vende 5.789 unidades y deja $ 37 de cada $ 100. La Clásica deja $ 71.
4. **El mismo combo deja $ 375 en el salón y $ 184 en la app.** Si 20 de cada 100 pedidos de app pasaran a retiro, quedarían $ 34 mil más por mes.
5. **El mes se paga recién entre el día 26 y el 30.** Febrero no llegó.
6. **La carne subió 15% y el tomate 155%.** En cada Clásica suman casi lo mismo: $ 5,79 y $ 5,29.

## La base y las consultas

7 tablas crudas y 8 archivos SQL, cada uno con una pregunta. Corridos en BigQuery.

| Archivo | Pregunta | Qué usa |
| --- | --- | --- |
| [01_limpiar](sql/01_limpiar.sql) | ¿Qué filas son ventas de verdad y cuánto costó cada una? | `SAFE_CAST`, `ROW_NUMBER`, precio por fecha de vigencia con `LEAD` |
| [02_controlar](sql/02_controlar.sql) | ¿Puedo confiar en la tabla? | `ASSERT`: si un control falla, se corta |
| [03_vendio_mas_quedo_menos](sql/03_vendio_mas_quedo_menos.sql) | Vendió más. ¿Le quedó más? | `ROLLUP`, `SAFE_DIVIDE` |
| [04_el_menu](sql/04_el_menu.sql) | ¿Qué hamburguesa deja plata? | `RANK` en dos órdenes |
| [05_el_mismo_producto_en_tres_canales](sql/05_el_mismo_producto_en_tres_canales.sql) | ¿Deja lo mismo en el salón que en la app? | Agregación condicional |
| [06_cuando_empieza_a_ganar](sql/06_cuando_empieza_a_ganar.sql) | ¿Qué día se cubren los gastos? | Suma acumulada, `QUALIFY` |
| [07_el_precio_de_los_ingredientes](sql/07_el_precio_de_los_ingredientes.sql) | ¿Cuál suba pesa de verdad? | `FIRST_VALUE`, vigencias |
| [08_dias_y_horas](sql/08_dias_y_horas.sql) | ¿Cuándo se llena? | `PIVOT` |

Lo que dio cada una está en [`resultados`](resultados).

## La limpieza

40.454 filas: quedaron 39.736. Afuera, 363 de pedidos anulados, 348 repetidas y 7 de prueba. Se unificaron fechas en dos formatos, decimales con coma y canales escritos de varias formas. Nada se borra en silencio: cada fila descartada queda con su motivo.

## Lo que hay que saber antes de usar los números

- La comisión de la app, 25%, es un supuesto. Se cambia en `datos/crudo/crudo_canales.csv`.
- Precios y costos van con impuestos incluidos.
- En febrero y mayo no hubo planilla utilizable: rige el último precio publicado.
- Son dos mitades de un mismo año, no un año contra otro. La segunda tuvo 156 días abiertos contra 151, precios 6,3% más altos y otra época del año.
- Los gastos fijos subieron en julio, de $ 727 mil a $ 816 mil por mes.
- «Queda» es la venta menos ingredientes, comisión y envases. El alquiler, los sueldos y los servicios se restan aparte.

## Cómo se controló

- Los controles de `02_controlar` cortan la corrida si algo no cierra.
- [`scripts/comprobar.py`](scripts/comprobar.py) recalcula las cifras principales en Python desde los archivos crudos, por otro camino, y coinciden.

Para repetirlo, la [guía](GUIA.md).

---

Hecho por [Juan Pablo Beritán](https://beritandatos.com), analista de datos.
