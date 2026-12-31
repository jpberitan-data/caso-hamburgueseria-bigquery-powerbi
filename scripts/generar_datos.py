"""Genera los archivos crudos de una hamburguesería INVENTADA en Montevideo, con errores puestos a propósito.

Uso:  python3 scripts/generar_datos.py
Los pedidos, las recetas, los gastos y el local son inventados. Los precios de carne, papa, lechuga, tomate, mayonesa,
huevos, aceite, cerveza y refresco son reales: precio promedio de mercado del SIPC (Defensa del Consumidor, MEF),
en datos/fuentes/precios_sipc.csv. Con la misma semilla sale siempre lo mismo.
"""
import csv, os, random
from datetime import date, datetime, timedelta

R = random.Random(201)
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
INI, FIN = date(2025, 12, 1), date(2026, 11, 30)
MESES = [date(2025, 12, 1)] + [date(2026, m, 1) for m in range(1, 12)]


def guardar(nombre, cab, filas):
    with open(f'{B}/datos/crudo/{nombre}.csv', 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(cab); w.writerows(filas)


# ---------------------------------------------------------------- insumos: qué se compra y cuánto rinde
# código: (nombre, presentación, cuántas unidades de receta trae, unidad, precio de cada mes o None si es real)
INS = {
    'CAR': ('Carne picada', '1 kg', 1000, 'g', None), 'PAP': ('Papa blanca', '1 kg', 820, 'g pelados', None),
    'LEC': ('Lechuga crespa', '1 planta', 12, 'porción', None), 'TOM': ('Tomate', '1 kg', 1000, 'g', None),
    'MAY': ('Mayonesa', '500 g', 500, 'g', None), 'HUE': ('Huevo', '1/2 docena', 6, 'unidad', None),
    'ACE': ('Aceite de girasol', '900 cc', 900, 'cc', None), 'CER': ('Cerveza', 'botella de 960 ml', 960, 'ml', None),
    'REF': ('Refresco cola', 'botella de 1,5 L', 1500, 'ml', None),
    'PAN': ('Pan de hamburguesa', 'bolsa de 12', 12, 'unidad', (312, 324, 336)), 'CHE': ('Cheddar en fetas', '1 kg', 50, 'feta', (590, 610, 640)),
    'PAC': ('Panceta', '1 kg', 1000, 'g', (640, 665, 690)), 'CEB': ('Cebolla', '1 kg', 1000, 'g', (58, 62, 60)),
    'GAR': ('Medallón de garbanzos', 'caja de 10', 10, 'unidad', (690, 720, 745)), 'AGU': ('Agua sin gas', 'pack de 12', 12, 'unidad', (330, 340, 350)),
    'LIM': ('Limón y azúcar', 'porción', 1, 'porción', (26, 27, 28))}
guardar('crudo_insumos', ['cod_insumo', 'insumo', 'presentacion', 'rinde', 'unidad', 'origen_precio'],
        [(k, v[0], v[1], v[2], v[3], 'Real: Defensa del Consumidor' if v[4] is None else 'Inventado') for k, v in INS.items()])
precios = [(r['cod_insumo'], r['desde'], r['precio']) for r in csv.DictReader(open(f'{B}/datos/fuentes/precios_sipc.csv', encoding='utf-8'))]
for k, v in INS.items():
    if v[4]: precios += [(k, d, p) for d, p in zip(('2025-12-01', '2026-04-01', '2026-08-01'), v[4])]
guardar('crudo_precios_insumos', ['cod_insumo', 'desde', 'precio_presentacion'], precios)

# ---------------------------------------------------------------- menú y recetas
# código: (nombre, tipo, precio dic, envase para llevar, peso en salón, peso en la app, receta)
BASE = {'PAN': 1, 'MAY': 15}
MENU = {
    'COM-01': ('Combo doble cheddar', 'Combo', 590, 34, 10, 40, {**BASE, 'CAR': 240, 'CHE': 4, 'PAP': 200, 'ACE': 18, 'REF': 500}),
    'HAM-01': ('Clásica', 'Hamburguesa', 390, 18, 25, 11, {**BASE, 'CAR': 120, 'LEC': 1, 'TOM': 40}),
    'HAM-02': ('Con cheddar', 'Hamburguesa', 430, 18, 20, 12, {**BASE, 'CAR': 120, 'CHE': 2}),
    'HAM-03': ('Doble cheddar', 'Hamburguesa', 520, 18, 13, 13, {**BASE, 'CAR': 240, 'CHE': 4}),
    'HAM-04': ('Panceta y huevo', 'Hamburguesa', 510, 18, 12, 10, {**BASE, 'CAR': 150, 'CHE': 1, 'PAC': 40, 'HUE': 1}),
    'HAM-05': ('Cebolla caramelizada', 'Hamburguesa', 480, 18, 12, 7, {**BASE, 'CAR': 150, 'CHE': 1, 'CEB': 110, 'ACE': 8}),
    'HAM-06': ('De garbanzos', 'Hamburguesa', 420, 18, 8, 5, {**BASE, 'GAR': 1, 'LEC': 1, 'TOM': 40}),
    'ACO-01': ('Papas chicas', 'Acompañamiento', 180, 8, 0, 0, {'PAP': 180, 'ACE': 16}),
    'ACO-02': ('Papas grandes', 'Acompañamiento', 260, 10, 0, 0, {'PAP': 320, 'ACE': 28}),
    'ACO-03': ('Papas con cheddar y panceta', 'Acompañamiento', 340, 12, 0, 0, {'PAP': 300, 'ACE': 26, 'CHE': 3, 'PAC': 35}),
    'BEB-01': ('Refresco 500 ml', 'Bebida', 130, 0, 0, 0, {'REF': 500}), 'BEB-02': ('Cerveza 480 ml', 'Bebida', 210, 0, 0, 0, {'CER': 480}),
    'BEB-03': ('Agua', 'Bebida', 100, 0, 0, 0, {'AGU': 1}), 'BEB-04': ('Limonada', 'Bebida', 160, 0, 0, 0, {'LIM': 1})}
guardar('crudo_productos', ['cod_producto', 'producto', 'tipo', 'envase_para_llevar'], [(k, v[0], v[1], v[3]) for k, v in MENU.items()])
guardar('crudo_recetas', ['cod_producto', 'cod_insumo', 'cantidad'], [(k, i, q) for k, v in MENU.items() for i, q in v[6].items()])
guardar('crudo_canales', ['canal', 'comision_pct', 'lleva_envase'], [('Salón', 0, 'NO'), ('Retiro', 0, 'SI'), ('App de delivery', 25, 'SI')])
precio = lambda cod, d: MENU[cod][2] if d < date(2026, 6, 1) else round(MENU[cod][2] * 1.06 / 10) * 10
guardar('crudo_gastos_fijos', ['mes', 'concepto', 'importe'],      # en julio se suma una persona en la cocina
        [(m.isoformat(), c, v2 if m >= date(2026, 7, 1) else v) for m in MESES
         for c, v, v2 in (('Alquiler', 78000, 78000), ('Sueldos y aportes', 528000, 612000), ('Luz, gas y agua', 64000, 69000), ('Mantenimiento, contador y otros', 57000, 57000))])

# ---------------------------------------------------------------- pedidos
SEM = {1: .72, 2: .80, 3: .92, 4: 1.25, 5: 1.48, 6: 1.12}       # lunes cerrado
MESF = {12: 1.05, 1: .90, 2: .93, 3: 1.0, 4: .98, 5: .97, 6: .96, 7: 1.02, 8: .99, 9: 1.02, 10: 1.05, 11: 1.07}
CERRADO = {date(2025, 12, 24), date(2025, 12, 25), date(2025, 12, 31), date(2026, 1, 1), date(2026, 5, 1)}
ALIAS = {'Salón': ['Salón', 'SALON', 'salon ', 'Salón'], 'Retiro': ['Retiro', 'retiro', 'RETIRO'], 'App de delivery': ['App de delivery', 'APP', 'App delivery ', 'app de delivery']}
SAL_, APP_ = [k for k in MENU if MENU[k][4]], [k for k in MENU if MENU[k][5]]
lineas, nid, nped = [], 1000, 0
d = INI
while d <= FIN:
    if d.weekday() == 0 or d in CERRADO: d += timedelta(1); continue
    avance = (d - INI).days / 364
    n = max(8, round(R.gauss(41.5 * SEM[d.weekday()] * MESF[d.month] * (1 + .10 * avance), 3.6)))
    if (d.month, d.day) == (5, 28): n = round(n * 1.6)            # día de la hamburguesa
    app = .27 + .27 * avance                                       # el pedido se muda a la app
    for _ in range(n):
        nped += 1
        canal = R.choices(['Salón', 'Retiro', 'App de delivery'], [1 - app - .16, .16, app])[0]
        hora = R.choices([12, 13, 14, 19, 20, 21, 22, 23], [9, 14, 6, 6, 18, 26, 16, 5] if canal != 'App de delivery' else [6, 9, 4, 8, 22, 28, 17, 6])[0]
        cuando = datetime(d.year, d.month, d.day, hora, R.randrange(60))
        cesta, comen = {}, R.choices([1, 2, 3, 4], [40, 41, 12, 7])[0]
        for _ in range(comen):
            pool, col = (APP_, 5) if canal == 'App de delivery' else (SAL_, 4)
            h = R.choices(pool, [MENU[k][col] for k in pool])[0]; cesta[h] = cesta.get(h, 0) + 1
            if h != 'COM-01':
                if R.random() < (.62 if canal == 'Salón' else .42): b = R.choices(['BEB-01', 'BEB-02', 'BEB-03', 'BEB-04'], [40, 34, 12, 14])[0]; cesta[b] = cesta.get(b, 0) + 1
                if R.random() < .40: a = R.choices(['ACO-01', 'ACO-02', 'ACO-03'], [50, 28, 22])[0]; cesta[a] = cesta.get(a, 0) + 1
        estado = 'Anulado' if R.random() < .011 else 'Cobrado'
        etiqueta = R.choice(ALIAS[canal])
        for cod, q in cesta.items():
            nid += 1
            px = precio(cod, d)
            f = cuando.strftime('%Y-%m-%d %H:%M') if R.random() < .93 else cuando.strftime('%d/%m/%Y %H:%M')
            lineas.append([nid, nped, f, etiqueta, cod.lower() if R.random() < .02 else cod, q, f'{px},00' if R.random() < .05 else px, estado])
    d += timedelta(1)
# errores a propósito: dos noches exportadas dos veces y pruebas del sistema
rep = [l[:] for l in lineas if l[2][:10] in ('2026-03-14', '2026-08-22')]
prueba = [[nid + 1 + i, 900001 + i, f'2026-0{3 + i % 6}-05 11:{10 + i}', 'Salón', 'PRUEBA', 1, 1, 'Cobrado'] for i in range(7)]
corte = next(i for i, l in enumerate(lineas) if l[2][:10] > '2026-03-15' and '/' not in l[2])
lineas = lineas[:corte] + rep + lineas[corte:] + prueba
guardar('crudo_ventas', ['id_linea', 'nro_pedido', 'fecha_hora', 'canal', 'cod_producto', 'cantidad', 'precio_unitario', 'estado'], lineas)
print(len(lineas), 'filas de venta,', nped, 'pedidos')
