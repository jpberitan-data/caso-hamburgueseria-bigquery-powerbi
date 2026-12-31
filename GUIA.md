# Cómo repetir el caso

## 1. La base, en BigQuery y sin pagar

1. Entrá a la consola de BigQuery y elegí un proyecto. La «zona de pruebas» no pide tarjeta.
2. En el editor, corré `CREATE SCHEMA hamburgueseria;`
3. Creá una tabla por cada archivo de `datos/crudo`, con el mismo nombre: `crudo_canales`, `crudo_gastos_fijos`, `crudo_insumos`, `crudo_precios_insumos`, `crudo_productos`, `crudo_recetas`, `crudo_ventas`. En cada una elegí CSV, escribí las columnas a mano como `STRING` y poné 1 en «filas de encabezado que se omiten».
4. Corré los archivos de `sql` en orden.

**En la zona de pruebas las tablas se borran solas a los 60 días.** El tablero sigue mostrando la última carga, pero para actualizarlo hay que repetir los pasos 3 y 4.

## 2. El tablero, en Power BI

1. Abrí `powerbi/CasoHamburgueseria.pbip` con Power BI Desktop. Si no abre, activá «Proyecto de Power BI (.pbip)» en Opciones, Características en vista previa.
2. En «Transformar datos», cambiá el parámetro `Proyecto` por el id de tu proyecto de Google.
3. Tocá **Actualizar** y entrá con tu cuenta de Google.

El tablero importa las tablas: guarda una copia y la renueva cada vez que se actualiza. No consulta la base en cada clic.

En Resumen, Los canales y Los días se filtra con los desplegables: tocar un gráfico no cambia a los demás, para que todos los cuadros hablen siempre de lo mismo.

Sin filtros tiene que dar:

| Medida | Valor |
| --- | --- |
| Venta, jun a nov | $ 8.971.980 |
| Queda, jun a nov | $ 5.177.931 |
| De cada $ 100 quedan, jun a nov | $ 57,7 |
| De cada $ 100 quedan (los 12 meses) | $ 59,7 |
| Más por mes (con 20 de cada 100) | $ 34.392 |

## 3. Volver a armar todo

Con Python 3, y Pillow para los fondos del tablero:

```bash
python3 scripts/generar_datos.py
python3 scripts/comprobar.py
PROYECTO_BIGQUERY=tu-proyecto python3 scripts/armar_powerbi.py
```
