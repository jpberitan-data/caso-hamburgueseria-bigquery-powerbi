"""Arma datos/fuentes/precios_sipc.csv desde las planillas mensuales de Defensa del Consumidor (SIPC, Ministerio de Economía).

Uso:  python3 scripts/leer_precios_sipc.py <carpeta con precios_enero_2026.ods, precios_abril_2026.ods, ...>
Cada planilla trae el precio promedio de mercado (PPdM) del mes y el del mes anterior.
Febrero y mayo de 2026 quedaron afuera porque no conseguí su planilla: en esos meses sigue rigiendo el último precio.
"""
import csv, os, sys, zipfile
import xml.etree.ElementTree as ET

N = {'t': '{urn:oasis:names:tc:opendocument:xmlns:table:1.0}', 'o': '{urn:oasis:names:tc:opendocument:xmlns:office:1.0}', 'x': '{urn:oasis:names:tc:opendocument:xmlns:text:1.0}'}
QUE = {'30': 'CAR', '244': 'PAP', '238': 'LEC', '253': 'TOM', '109': 'MAY', '86': 'HUE', '3': 'ACE', '32': 'CER', '63': 'REF'}
PLAN = [('enero', 1), ('abril', 4), ('julio', 7), ('agosto', 8), ('octubre', 10), ('noviembre', 11)]


def leer(ruta):
    raiz = ET.fromstring(zipfile.ZipFile(ruta).read('content.xml'))
    for tr in next(raiz.iter(N['t'] + 'table')).iter(N['t'] + 'table-row'):
        fila = []
        for c in tr:
            v = c.get(N['o'] + 'value') or ' '.join(''.join(p.itertext()) for p in c.iter(N['x'] + 'p'))
            fila += [v] * min(int(c.get(N['t'] + 'number-columns-repeated', '1')), 60)
        yield fila


dic = {}
for mes, n in PLAN:
    filas = list(leer(f'{sys.argv[1]}/precios_{mes}_2026.ods')); cab = filas[0]
    hoy, ant = cab.index('PPdM'), next(i for i, c in enumerate(cab) if c.startswith('PPdM_'))
    for f in filas[1:]:
        if f and f[0] in QUE:
            a = '2025-12-01' if n == 1 else f'2026-{n - 1:02d}-01'
            for d, v in ((a, f[ant]), (f'2026-{n:02d}-01', f[hoy])):
                k, v = (QUE[f[0]], d), round(float(v), 2)
                assert dic.get(k, v) == v or abs(dic[k] - v) < .02, (k, dic[k], v)      # dos planillas tienen que decir lo mismo
                dic[k] = v
sal = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'datos', 'fuentes', 'precios_sipc.csv')
with open(sal, 'w', encoding='utf-8', newline='') as fh:
    w = csv.writer(fh, lineterminator='\n'); w.writerow(['cod_insumo', 'desde', 'precio'])
    w.writerows((k, d, v) for (k, d), v in sorted(dic.items()))
print(len(dic), 'precios')
