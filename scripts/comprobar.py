"""Recalcula las cifras principales desde los archivos crudos, sin SQL, y las compara con resultados/*.csv.

Uso:  python3 scripts/comprobar.py
"""
import csv, os
from collections import defaultdict as dd
from datetime import datetime
from decimal import Decimal as D, ROUND_HALF_UP

B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
leer = lambda n: list(csv.DictReader(open(f'{B}/{n}.csv', encoding='utf-8')))
crudo = lambda n: leer('datos/crudo/crudo_' + n)
c2 = lambda x: x.quantize(D('0.01'), ROUND_HALF_UP)
ins = {i['cod_insumo']: i for i in crudo('insumos')}; pr = dd(list)
for p in crudo('precios_insumos'): pr[p['cod_insumo']].append((p['desde'], D(p['precio_presentacion'])))
precio = lambda i, mes: max(x for x in pr[i] if x[0] <= mes)[1] / D(ins[i]['rinde'])
costo = {}
for mes in [f'2025-12-01'] + [f'2026-{m:02d}-01' for m in range(1, 12)]:
    for r in crudo('recetas'): costo[r['cod_producto'], mes] = costo.get((r['cod_producto'], mes), D(0)) + D(r['cantidad']) * precio(r['cod_insumo'], mes)
prod = {p['cod_producto']: p for p in crudo('productos')}
vistos, V, fuera = set(), [], dd(int)
for r in crudo('ventas'):
    cod = r['cod_producto'].strip().upper()
    if cod == 'PRUEBA': fuera['prueba'] += 1; continue
    if r['id_linea'] in vistos: fuera['repetida'] += 1; continue
    vistos.add(r['id_linea'])
    if r['estado'] == 'Anulado': fuera['anulada'] += 1; continue
    f = r['fecha_hora']; f = datetime.strptime(f, '%Y-%m-%d %H:%M' if f[4] == '-' else '%d/%m/%Y %H:%M')
    can = {'a': 'App', 'r': 'Retiro', 's': 'Salón'}[r['canal'].strip().lower()[0]]
    q = int(r['cantidad']); v = q * D(r['precio_unitario'].replace(',', '.'))
    ing = c2(q * c2(costo[cod, f.strftime('%Y-%m-01')])); com = c2(v / 4) if can == 'App' else D(0); env = q * D(prod[cod]['envase_para_llevar']) if can != 'Salón' else D(0)
    V.append(dict(ped=r['nro_pedido'], mes=f.strftime('%Y-%m-01'), can=can, cod=cod, q=q, v=v, ing=ing, com=com, env=env, queda=v - ing - com - env))
S = lambda k, c=lambda x: True: sum(x[k] for x in V if c(x))
mal = 0


def igual(que, a, b, tol='0.006'):
    global mal
    ok = abs(D(str(a)) - D(str(b))) <= D(tol); mal += not ok
    print('  ok ' if ok else ' MAL ', que, a if ok else f'{a} contra {b}')


for r in leer('resultados/03_vendio_mas_quedo_menos'):
    c = {'D': lambda x: x['mes'] < '2026-06-01', 'J': lambda x: x['mes'] >= '2026-06-01', 'L': lambda x: True}[r['periodo'][0]]
    igual(r['periodo'] + ', venta', S('v', c), r['venta']); igual(r['periodo'] + ', queda', S('queda', c), r['queda']); igual(r['periodo'] + ', pedidos', len({x['ped'] for x in V if c(x)}), r['pedidos'])
for r in leer('resultados/04_el_menu'):
    cod = next(k for k, p in prod.items() if p['producto'] == r['producto'])
    igual(r['producto'] + ', queda', S('queda', lambda x: x['cod'] == cod), r['queda']); igual(r['producto'] + ', unidades', S('q', lambda x: x['cod'] == cod), r['unidades'])
fijos = dd(D)
for g in crudo('gastos_fijos'): fijos[g['mes']] += D(g['importe'])
for r in leer('resultados/06_cuando_empieza_a_ganar'): igual('Resultado de ' + r['mes'][:7], S('queda', lambda x: x['mes'] == r['mes'][:10]) - fijos[r['mes'][:10]], r['resultado'])
print(len(V), 'líneas válidas; afuera:', dict(fuera)); print('Todo coincide' if not mal else f'{mal} diferencias'); raise SystemExit(bool(mal))
