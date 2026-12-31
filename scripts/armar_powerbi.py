"""Arma el proyecto de Power BI (powerbi/CasoHamburgueseria.pbip): modelo conectado a BigQuery, medidas, cinco páginas, tema y fondos.

Uso:  PROYECTO_BIGQUERY=mi-proyecto python3 scripts/armar_powerbi.py        (necesita Pillow)
"""
from tablero_pbi import *
import tablero_pbi as t_

t_.iniciar('CasoHamburgueseria', 'hamburgueseria', 'Hamburguesería inventada', [
    ('resumen', 'Resumen', 'Vendió 18,6% más. De cada $ 100 le queda menos'),
    ('menu', 'El menú', 'La que más sale es la que menos deja'),
    ('canales', 'Los canales', 'El mismo combo deja $ 375 en el salón y $ 184 en la app'),
    ('dias', 'Los días', 'El mes se paga recién en los últimos días'),
    ('ingredientes', 'Ingredientes', 'La carne subió 15%. El tomate, 155%')])

# ---------------------------------------------------------------- modelo
bq('Ventas', 'ventas', [('nro_pedido', INT), ('fecha', DATE), ('hora', INT), ('canal', TXT), ('cod_producto', TXT), ('cantidad', INT), ('venta', NUM), ('ingredientes', NUM), ('comision', NUM), ('envase', NUM), ('queda', NUM), ('semestre', TXT)],
   hidden=('nro_pedido', 'fecha', 'cod_producto', 'cantidad', 'venta', 'ingredientes', 'comision', 'envase', 'queda'))
bq('Productos', 'productos', [('cod_producto', TXT), ('producto', TXT), ('tipo', TXT)], hidden=('cod_producto',))
bq('Dias', 'dias', [('fecha', DATE), ('dia', INT), ('acumulado', NUM), ('gastos_fijos', NUM)], hidden=('fecha', 'acumulado', 'gastos_fijos'))
bq('Meses', 'meses', [('mes', DATE), ('pedidos', INT), ('dias_abiertos', INT), ('venta', NUM), ('queda', NUM), ('gastos_fijos', NUM), ('resultado', NUM), ('dia_que_cubre', INT), ('pedidos_para_empatar', INT)],
   hidden=('mes', 'pedidos', 'dias_abiertos', 'venta', 'queda', 'gastos_fijos', 'resultado', 'dia_que_cubre', 'pedidos_para_empatar'))
bq('Ingredientes', 'precios_por_mes', [('mes', DATE), ('insumo', TXT), ('origen_precio', TXT), ('precio_presentacion', NUM), ('indice', NUM), ('en_la_clasica', NUM)], hidden=('mes', 'precio_presentacion', 'indice', 'en_la_clasica'))
calendario('2025, 12, 1', '2026, 11, 30')
lista('Pasan', 'Pasan a retiro', [(f'{n} de cada 100', n) for n in (0, 10, 20, 30, 40, 50)])

S1, S2 = 'Diciembre a mayo', 'Junio a noviembre'
en = lambda med, s: f'CALCULATE ( [{med}], KEEPFILTERS ( Ventas[semestre] = "{s}" ) )'
sq = lambda e, s: ('V', e.replace('{F}', f"FILTER (WHERE semestre = '{s}')"))
F = {'Venta': 'sum(venta) {F}', 'Queda': 'sum(queda) {F}', 'Pedidos': 'count(DISTINCT nro_pedido) {F}', 'De cada $ 100 quedan': '100 * sum(queda) {F} / sum(venta) {F}',
     'Pedidos por app': "count(DISTINCT IF(canal = 'App de delivery', nro_pedido, NULL)) {F} * 1.0 / count(DISTINCT nro_pedido) {F}"}
base = lambda n: ('V', F[n].replace(' {F}', ''))
m('Venta', 'Base', PESO, 'SUM ( Ventas[venta] )', 'Lo que pagaron los clientes, con impuestos incluidos.', base('Venta'))
m('Lo que cuestan los ingredientes', 'Base', PESO, 'SUM ( Ventas[ingredientes] )', 'La receta de cada producto por el precio de cada ingrediente ese mes.', ('V', 'sum(ingredientes)'))
m('Comisión de la app', 'Base', PESO, 'SUM ( Ventas[comision] )', '25% de la venta por app. Es un supuesto del caso.', ('V', 'sum(comision)'))
m('Envases', 'Base', PESO, 'SUM ( Ventas[envase] )', '', ('V', 'sum(envase)'))
m('Queda', 'Base', PESO, 'SUM ( Ventas[queda] )', 'Venta menos ingredientes, comisión y envases. De acá salen el alquiler, los sueldos y los servicios.', base('Queda'))
m('Unidades', 'Base', N0, 'SUM ( Ventas[cantidad] )', '', ('V', 'sum(cantidad)'))
m('Pedidos', 'Base', N0, 'DISTINCTCOUNT ( Ventas[nro_pedido] )', '', base('Pedidos'))
m('De cada $ 100 quedan', 'Base', PESO1, '100 * DIVIDE ( [Queda], [Venta] )', '', base('De cada $ 100 quedan'))
m('Deja cada una', 'Base', PESO, 'DIVIDE ( [Queda], [Unidades] )', '', ('V', 'sum(queda) / sum(cantidad)'))
m('Se vende a', 'Base', PESO, 'DIVIDE ( [Venta], [Unidades] )', 'Precio medio de los 12 meses.', ('V', 'sum(venta) / sum(cantidad)'))
m('Deja cada pedido', 'Base', PESO, 'DIVIDE ( [Queda], [Pedidos] )', '', ('V', 'sum(queda) / count(DISTINCT nro_pedido)'))
m('Pedidos por app', 'Base', PCT0, 'IF ( NOT ISBLANK ( [Pedidos] ), DIVIDE ( COALESCE ( CALCULATE ( [Pedidos], KEEPFILTERS ( Ventas[canal] = "App de delivery" ) ), 0 ), [Pedidos] ) )', 'Parte de los pedidos que entra por la app.', base('Pedidos por app'))
for n, f, corto in [('Venta', PESO, 'venta'), ('Queda', PESO, 'queda'), ('De cada $ 100 quedan', PESO1, 'cien'), ('Pedidos por app', PCT0, 'app')]:
    m(f'{n}, dic a may', 'Comparación', f, en(n, S1), '', sq(F[n], S1)); m(f'{n}, jun a nov', 'Comparación', f, en(n, S2), '', sq(F[n], S2))
    a, b = f'[{n}, jun a nov]', f'[{n}, dic a may]'
    if corto in ('venta', 'queda'): m(f'Texto {corto}', 'Formato', None, f'IF ( ISBLANK ( {a} ) || ISBLANK ( {b} ), "sin datos para comparar", FORMAT ( DIVIDE ( {a} - {b}, {b} ), "+0.0%;-0.0%;0.0%" ) & " contra dic a may" )', '', ('txt', a[1:-1], b[1:-1], 'var', ' contra dic a may'))
    else: m(f'Texto {corto}', 'Formato', None, f'IF ( ISBLANK ( {b} ), "sin datos para comparar", "antes " & FORMAT ( {b}, "{"0%" if corto == "app" else "$ 0.0;-$ 0.0;$ 0.0"}" ) )', '', ('txt', a[1:-1], b[1:-1], 'antes', f))
    m(f'Color {corto}', 'Formato', None, '"#4F5E55"' if corto == 'app' else f'IF ( {a} < {b}, "#A63A2B", "#1B6B45" )', '', ('col', a[1:-1], b[1:-1]) if corto != 'app' else ('col0',))
nov = lambda c: f'CALCULATE ( [Deja cada una], KEEPFILTERS ( Ventas[canal] = "{c}" ), KEEPFILTERS ( Calendario[AñoMesNum] = 202611 ) )'
nsq = lambda c: f"(sum(queda) FILTER (WHERE canal = '{c}' AND mesnum = 202611) / sum(cantidad) FILTER (WHERE canal = '{c}' AND mesnum = 202611))"
m('En el salón', 'Canales', PESO, nov('Salón'), 'Noviembre de 2026: un solo mes, con el mismo precio y el mismo costo en todos los canales.', ('V', nsq('Salón')))
m('En la app', 'Canales', PESO, nov('App de delivery'), 'Noviembre de 2026.', ('V', nsq('App de delivery')))
m('Se va en la app', 'Canales', PESO, '[En el salón] - [En la app]', '', ('V', nsq('Salón') + ' - ' + nsq('App de delivery')))
for c, n in (('Salón', 'Un pedido de salón deja'), ('Retiro', 'Un pedido de retiro deja'), ('App de delivery', 'Un pedido de app deja')):
    m(n, 'Canales', PESO, f'CALCULATE ( [Deja cada pedido], KEEPFILTERS ( Ventas[canal] = "{c}" ), KEEPFILTERS ( Ventas[semestre] = "{S2}" ) )', 'Junio a noviembre de 2026.',
      ('V', f"sum(queda) FILTER (WHERE canal = '{c}' AND semestre = '{S2}') / count(DISTINCT IF(canal = '{c}' AND semestre = '{S2}', nro_pedido, NULL))"))
m('Más por mes', 'Canales', PESO, f'''
VAR Parte = SELECTEDVALUE ( Pasan[Valor], 20 ) / 100
RETURN
    Parte * DIVIDE ( CALCULATE ( [Comisión de la app], Ventas[semestre] = "{S2}" ), 6 )''', 'Comisión que se deja de pagar por mes si esa parte de los pedidos de app pasa a retiro. Promedio de junio a noviembre.', ('V', f"0.2 * sum(comision) FILTER (WHERE semestre = '{S2}') / 6"))
m('Resultado por mes hoy', 'Canales', PESO, 'DIVIDE ( CALCULATE ( SUM ( Meses[resultado] ), Meses[mes] >= DATE ( 2026, 6, 1 ) ), 6 )', 'Lo que queda después de los gastos fijos, promedio de junio a noviembre.', ('M', "sum(resultado) FILTER (WHERE f_mes >= DATE '2026-06-01') / 6"))
m('Texto más por mes', 'Formato', None, '"hoy quedan " & FORMAT ( [Resultado por mes hoy], "$ #,0;-$ #,0;$ 0" ) & " después de los gastos fijos"', '', ('txt', 'Resultado por mes hoy', None, 'hoy quedan', ' después de los gastos fijos'))
m('Acumulado', 'Días', PESO, 'IF ( HASONEVALUE ( Calendario[AñoMesNum] ), SUM ( Dias[acumulado] ) )', 'Lo que va quedando desde el día 1. Solo con un mes elegido.', ('D', 'sum(acumulado)'))
m('Gastos fijos del mes', 'Días', PESO, 'MAX ( Dias[gastos_fijos] )', 'Alquiler, sueldos y aportes, luz, gas, agua y otros.', ('D', 'max(gastos_fijos)'))
m('Resultado', 'Días', PESO, 'SUM ( Meses[resultado] )', 'Lo que queda después de pagar los gastos fijos.', ('M', 'sum(resultado)'))
m('Se cubre el día', 'Días', N0, 'IF ( HASONEVALUE ( Meses[mes] ), MAX ( Meses[dia_que_cubre] ) )', 'Vacío: ese mes no llegó a cubrir los gastos.', ('M', 'max(dia_que_cubre)'))
m('Pedidos del mes', 'Días', N0, 'SUM ( Meses[pedidos] )', '', ('M', 'sum(pedidos)'))
m('Hacían falta', 'Días', N0, 'IF ( HASONEVALUE ( Meses[mes] ), MAX ( Meses[pedidos_para_empatar] ) )', 'Pedidos para pagar los gastos fijos del mes.', ('M', 'max(pedidos_para_empatar)'))
m('Pedidos por hora', 'Días', N1, 'DIVIDE ( [Pedidos], CALCULATE ( DISTINCTCOUNT ( Ventas[fecha] ), REMOVEFILTERS ( Ventas[hora] ) ) )', 'Promedio sobre los días abiertos.', ('V', 'count(DISTINCT nro_pedido) * 1.0 / max(diasabiertos)'))
m('Fondo de hora', 'Formato', None, 'VAR V = [Pedidos por hora]\nRETURN\n    SWITCH ( TRUE (), ISBLANK ( V ), BLANK (), V >= 11, "#0F3828", V >= 8, "#1D5A41", V >= 5, "#C7AB6E", V >= 3, "#E3D5BA", "#FFFAF4" )')
m('Letra de hora', 'Formato', None, 'IF ( [Pedidos por hora] >= 8, "#FFFAF4", "#042315" )')
m('Precio, dic 25 = 100', 'Ingredientes', N0, 'AVERAGE ( Ingredientes[indice] )', '', ('I', 'avg(indice)'))
pta = lambda c, f: (f'CALCULATE ( SUM ( Ingredientes[{c}] ), Ingredientes[mes] = DATE ( {f} ) )', f"sum({c}) FILTER (WHERE f_mes = DATE '{'-'.join(x.strip().zfill(2) for x in f.split(','))}')")
D0, D1 = '2025, 12, 1', '2026, 11, 1'
m('En dic 25', 'Ingredientes', '\\$ #,0.00', pta('en_la_clasica', D0)[0], 'Lo que ponía ese ingrediente en una Clásica.', ('I', pta('en_la_clasica', D0)[1]))
m('En nov 26', 'Ingredientes', '\\$ #,0.00', pta('en_la_clasica', D1)[0], '', ('I', pta('en_la_clasica', D1)[1]))
m('Sumó', 'Ingredientes', '\\$ #,0.00', '[En nov 26] - [En dic 25]', 'Pesos de más en cada Clásica.', ('I', pta('en_la_clasica', D1)[1] + ' - ' + pta('en_la_clasica', D0)[1]))
m('Subió', 'Ingredientes', PCT0, f'IF ( HASONEVALUE ( Ingredientes[insumo] ), DIVIDE ( {pta("precio_presentacion", D1)[0]}, {pta("precio_presentacion", D0)[0]} ) - 1 )', 'Precio de la presentación (kilo, planta, frasco), noviembre de 2026 contra diciembre de 2025.', ('I', f'{pta("precio_presentacion", D1)[1]} / {pta("precio_presentacion", D0)[1]} - 1'))
cero('Venta, jun a nov', 'Queda, jun a nov')
o_texto('De cada $ 100 quedan, jun a nov', 'Sin ventas'); o_texto('Pedidos por app, jun a nov', 'Sin ventas')
m('Frase del mes', 'Formato', None, '''
VAR Cubre = MAX ( Meses[dia_que_cubre] )
VAR Hubo = FORMAT ( SUM ( Meses[pedidos] ), "#,0" )
VAR Falta = FORMAT ( MAX ( Meses[pedidos_para_empatar] ), "#,0" )
RETURN
    IF (
        HASONEVALUE ( Meses[mes] ),
        IF ( ISBLANK ( Cubre ), "Con " & Hubo & " pedidos no llegó a cubrir los gastos fijos. Hacían falta " & Falta & ".", "Con " & Hubo & " pedidos, los gastos fijos quedaron cubiertos el día " & Cubre & ". Hacían falta " & Falta & "." ),
        "Elegí un mes."
    )''', '', ('q', {(): "SELECT 'Con ' || replace(format('{:,}', pedidos::BIGINT), ',', '.') || ' pedidos, los gastos fijos quedaron cubiertos el día ' || dia_que_cubre || '. Hacían falta ' || replace(format('{:,}', pedidos_para_empatar::BIGINT), ',', '.') || '.' FROM hamburgueseria.meses WHERE mes = DATE '2026-11-01'"}))
cerrar_modelo([('Ventas', 'fecha', 'Calendario', 'Date'), ('Ventas', 'cod_producto', 'Productos', 'cod_producto'), ('Dias', 'fecha', 'Calendario', 'Date'), ('Meses', 'mes', 'Calendario', 'Date'), ('Ingredientes', 'mes', 'Calendario', 'Date')])

# ---------------------------------------------------------------- páginas
encabezados({'resumen': 'Junio a noviembre de 2026 contra diciembre de 2025 a mayo de 2026. «Queda» es la venta menos ingredientes, comisión y envases',
             'menu': 'Datos de diciembre de 2025 a noviembre de 2026. Hamburguesas y combo, con todo lo que se le descuenta a cada una',
             'canales': 'La app cobra 25% de comisión (supuesto del caso) y el envase lo pone el local. Tarjetas y simulación: junio a noviembre. Por producto: noviembre',
             'dias': 'Lo que queda de cada día se suma hasta cubrir alquiler, sueldos y servicios. Los lunes está cerrado',
             'ingredientes': 'Precios reales de góndola en Uruguay (Defensa del Consumidor, promedio del país). El pan es inventado. Febrero y mayo repiten el último dato publicado'})
MES, CAN, TIP, DIA = ('Calendario', 'Mes', 'Mes'), ('Ventas', 'canal', 'Canal'), ('Productos', 'tipo', 'Tipo de producto'), ('Calendario', 'Día', 'Día de la semana', ['martes', 'miércoles', 'jueves', 'viernes', 'sábado', 'domingo'])   # los lunes está cerrado
mes = (FC('Calendario', 'Mes'), 'Ascending')

p = 'resumen'; filtros(p, [CAN, TIP, DIA])
for i, (t, md, b) in enumerate([('Venta, junio a noviembre', 'Venta, jun a nov (o cero)', 'Texto venta'), ('Queda', 'Queda, jun a nov (o cero)', 'Texto queda'), ('De cada $ 100 quedan', 'De cada $ 100 quedan, jun a nov (tarjeta)', 'Texto cien'), ('Pedidos por app, todos los canales', 'Pedidos por app, jun a nov (tarjeta)', 'Texto app')]):
    tarjeta(p, f'k{i}', X + i * (MEDIO + 12), 160, MEDIO, t, md, b)
vis(p, 'donde', 'columnChart', X, 272, 640, 432, roles={"Category": [FC('Calendario', 'Mes')], "Y": [FM('Queda'), (FM('Lo que cuestan los ingredientes'), 'Ingredientes'), FM('Comisión de la app'), FM('Envases')]}, title='A dónde va la venta de cada mes', sort=mes,
    obj={"dataPoint": [color('Queda', VERDE), color('Lo que cuestan los ingredientes', ORO), color('Comisión de la app', ROJO), color('Envases', ARENA)], "categoryAxis": P(showAxisTitle=NO)})
vis(p, 'app', 'lineChart', X + 652, 272, 400, 184, roles={"Category": [FC('Calendario', 'Mes')], "Y": [FM('Pedidos por app')]}, title='Todos los canales: pedidos por app, de cada 100', sort=mes,
    obj={"dataPoint": [color('Pedidos por app', ROJO)], "lineStyles": P(strokeWidth=L('3D'), showMarker=SI), "legend": P(show=NO), "categoryAxis": P(showAxisTitle=NO), "valueAxis": P(start=L('0D'))})
solo_filtros(p)   # las tarjetas comparan dos mitades del año: un solo mes las dejaría vacías
no_filtra(p, 'fcanal', 'k3', 'k3d', 'app')   # la parte que entra por la app se mira siempre sobre todos los canales
panel(p, X + 652, 468, 400, 236, 'Qué dicen los números', ['Vendió $ 1,4 millones más y le quedaron $ 478 mil más. Ayudaron 5 días abiertos más y precios 6,3% más altos: por día, la venta subió 14,8%.', 'De cada $ 100 quedan $ 57,7; antes quedaban $ 62,2. El crecimiento vino de la app: 1.285 pedidos más. El salón tuvo 556 menos.', '(Total, sin filtros.)'])

p = 'menu'; filtros(p, [CAN, MES, DIA])
HAM = ('Productos', 'tipo', ['Hamburguesa', 'Combo'])
porun = (FM('Unidades'), 'Descending')
vis(p, 'salen', 'clusteredBarChart', X, 160, 520, 300, roles={"Category": [(FC('Productos', 'producto'), 'Producto')], "Y": [FM('Unidades')]}, title='De la que más sale a la que menos: unidades', sort=porun, solo=HAM, obj=dict(BARRAS, dataPoint=P(fill=C(VERDE))))
vis(p, 'cien', 'clusteredBarChart', X + 532, 160, 520, 300, roles={"Category": [(FC('Productos', 'producto'), 'Producto')], "Y": [FM('De cada $ 100 quedan')], "Tooltips": [FM('Unidades')]}, title='En el mismo orden: cuánto queda de cada $ 100', sort=porun, solo=HAM, obj=dict(BARRAS, dataPoint=P(fill=C(ORO))))
vis(p, 'tabla', 'tableEx', X, 472, 640, 232, roles={"Values": [(FC('Productos', 'producto'), 'Producto'), FM('Unidades'), FM('Se vende a'), FM('Deja cada una'), FM('De cada $ 100 quedan'), FM('Queda')]}, title='Producto por producto', sort=(FM('Unidades'), 'Descending'), solo=HAM,
    obj={"grid": P(rowPadding=L('1D')), "total": P(totals=NO)})
panel(p, X + 652, 472, 400, 232, 'Qué haría con esto', ['El combo es lo primero en unidades y lo último en lo que deja: $ 37 de cada $ 100. La Clásica deja $ 71.', 'No lo sacaría: trae gente. Probaría un combo con la Clásica o la de cebolla y miraría un mes si la venta se corre hacia ahí.', '(Total, sin filtros.)'])

p = 'canales'
for i, (t, md) in enumerate([('Un pedido en el salón deja', 'Un pedido de salón deja'), ('Un pedido para retirar deja', 'Un pedido de retiro deja'), ('Un pedido por la app deja', 'Un pedido de app deja')]):
    tarjeta(p, f'k{i}', X + i * 217, 92, 206, t, md, al=84)
vis(p, 'par', 'clusteredBarChart', X, 188, 640, 516, roles={"Category": [(FC('Productos', 'producto'), 'Producto')], "Y": [FM('En el salón'), FM('En la app')], "Tooltips": [FM('Se va en la app')]}, title='Lo que deja cada producto, en noviembre', sort=(FM('Se va en la app'), 'Descending'),
    obj=dict(BARRAS, dataPoint=[color('En el salón', VERDE), color('En la app', ORO)]), prev=dict(max=12))
OSC_PERILLA = (X + 652, 92, 400, 330)
t_.OSC.setdefault(p, []).append(OSC_PERILLA)
texto(p, 'perilla', X + 664, 98, 380, 96, [[('¿Y si parte de esos pedidos pasa a retiro?', '12pt', ORO, True)], [('El cliente pide directo y lo pasa a buscar: el local no paga la comisión. Elegí cuántos.', '11pt', '#FFFAF4', False)]])
filtro(p, X + 672, 202, 360, 'Pasan', 'Pasan a retiro', 'De cada 100 pedidos de app, pasan', '20 de cada 100')
tarjeta(p, 'mas', X + 672, 280, 360, 'Quedan de más, por mes', 'Más por mes', 'Texto más por mes', al=122)
vis(p, 'meses', 'hundredPercentStackedColumnChart', X + 652, 434, 400, 270, roles={"Category": [FC('Calendario', 'Mes')], "Series": [(FC('Ventas', 'canal'), 'Canal')], "Y": [FM('Pedidos')]}, title='Por dónde entran los pedidos', sort=mes,
    obj={"dataPoint": [color_de('Ventas', 'canal', c, k) for c, k in (('Salón', VERDE), ('Retiro', ARENA), ('App de delivery', ORO))], "categoryAxis": P(showAxisTitle=NO)}, prev=dict(serie={'Salón': VERDE, 'Retiro': ARENA, 'App de delivery': ORO}))
solo_filtros(p)   # las tarjetas ya fijan el canal y el período

p = 'dias'; filtro(p, X, 84, 188, 'Calendario', 'Mes', 'Mes', 'nov 26')
vis(p, 'frase', 'card', X + 200, 84, 852, 62, roles={"Values": [FM('Frase del mes')]}, alt='Qué pasó ese mes', obj={"labels": P(fontSize=L('15D'), color=C(TINTA)), "categoryLabels": P(show=NO)}, prev=dict(tam=20))
vis(p, 'junta', 'lineChart', X, 160, 640, 268, roles={"Category": [(FC('Dias', 'dia'), 'Día del mes')], "Y": [(FM('Acumulado'), 'Lo que va quedando'), (FM('Gastos fijos del mes'), 'Gastos fijos')]}, title='Cuando la línea verde cruza la dorada, el mes está pago', sort=(FC('Dias', 'dia'), 'Ascending'),
    obj={"dataPoint": [color('Acumulado', VERDE), color('Gastos fijos del mes', ORO)], "lineStyles": P(strokeWidth=L('3D')), "categoryAxis": P(showAxisTitle=NO)})
vis(p, 'tabla', 'tableEx', X + 652, 160, 400, 544, roles={"Values": [FC('Calendario', 'Mes'), (FM('Pedidos del mes'), 'Pedidos'), (FM('Hacían falta'), 'Precisaba'), (FM('Se cubre el día'), 'Día'), FM('Resultado')]}, title='Los 12 meses, y qué día se cubrió cada uno', sort=mes, obj=dict(anchos([('Calendario.Mes', 66), ('Medidas.Pedidos del mes', 72), ('Medidas.Hacían falta', 78), ('Medidas.Se cubre el día', 48), ('Medidas.Resultado', 100)]), total=P(totals=NO), grid=P(rowPadding=L('6D'))))
vis(p, 'horas', 'pivotTable', X, 440, 640, 264, roles={"Rows": [(FC('Ventas', 'hora'), 'Hora')], "Columns": [FC('Calendario', 'Día')], "Values": [FM('Pedidos por hora')]}, title='Pedidos por hora, promedio de cada día de la semana en los 12 meses',
    obj={"values": celdas('Pedidos por hora', 'Fondo de hora', 'Letra de hora'), "subTotals": P(rowSubtotals=NO, columnSubtotals=NO), "grid": P(rowPadding=L('1D'))}, prev=dict(tramos=[(11, VERDE), (8, VERDE2), (5, ORO), (3, ARENA), (0, '#FFFAF4')], claro=8))
no_filtra(p, 'fMes', 'tabla', 'horas')
solo_filtros(p)   # el mes lo elige el filtro: otro mes desde la tabla dejaría vacía la curva

p = 'ingredientes'
vis(p, 'indice', 'lineChart', X, 92, 640, 330, roles={"Category": [FC('Calendario', 'Mes')], "Series": [(FC('Ingredientes', 'insumo'), 'Ingrediente')], "Y": [FM('Precio, dic 25 = 100')]}, title='Precio de cada ingrediente, con diciembre de 2025 = 100', sort=mes,
    obj={"dataPoint": [color_de('Ingredientes', 'insumo', c, k) for c, k in (('Carne picada', VERDE), ('Tomate', ROJO), ('Lechuga crespa', GRIS), ('Mayonesa', ARENA), ('Pan de hamburguesa', ORO))], "lineStyles": P(strokeWidth=L('3D')), "categoryAxis": P(showAxisTitle=NO)},
    prev=dict(serie={'Carne picada': VERDE, 'Tomate': ROJO, 'Lechuga crespa': GRIS, 'Mayonesa': ARENA, 'Pan de hamburguesa': ORO}))
vis(p, 'suma', 'clusteredBarChart', X + 652, 92, 400, 330, roles={"Category": [(FC('Ingredientes', 'insumo'), 'Ingrediente')], "Y": [FM('Sumó')]}, title='Pesos de más en cada Clásica', sort=(FM('Sumó'), 'Descending'), obj=dict(BARRAS, dataPoint=P(fill=C(ORO))))
vis(p, 'tabla', 'tableEx', X, 434, 640, 270, roles={"Values": [(FC('Ingredientes', 'insumo'), 'Ingrediente'), (FC('Ingredientes', 'origen_precio'), 'De dónde sale el precio'), FM('Subió'), FM('En dic 25'), FM('En nov 26')]}, title='Lo que pone cada ingrediente en una Clásica', sort=(FM('En nov 26'), 'Descending'), obj={"total": P(totals=NO)})
panel(p, X + 652, 434, 400, 270, 'Qué miraría cada mes', ['Subió casi todo, y dos ingredientes explican casi toda la suba: la carne sumó casi $ 6 y el tomate más de $ 5 en cada Clásica.', 'La carne pesa por la cantidad. El tomate, por el salto: 155% en once meses. Con dos precios a la vista alcanza para saber si hay que tocar la carta.'])
solo_filtros(p, 'indice')   # comparan diciembre con noviembre: un solo mes las dejaría vacías
cerrar_informe()
