# -*- coding: utf-8 -*-
r"""(claude1, 29-11-2026) Comprueba un arreglos_neutras_y6_<grupo>.json contra su lista neutras_y6_<grupo>.json:
cada clave existe en la lista, el «trozo actual» sale UNA vez en el español, los saltos de renglón (\r\n) y las marcas
<...> {...} siguen iguales, y la frase no crece más de 12 letras. Las «_dejadas» tienen que ser de la lista y no repetirse.
  python -I -X utf8 validar_neutras_y6.py sub|resto
"""
import json, os, re, sys

R = os.path.join('C:' + os.sep, 'Mods', 'yakuza6', 'trabajo', 'genero_2711')
g = sys.argv[1]
lista = {x['clave']: x for x in json.load(open(os.path.join(R, f'neutras_y6_{g}.json'), encoding='utf-8'))}
a = json.load(open(os.path.join(R, f'arreglos_neutras_y6_{g}.json'), encoding='utf-8'))
dej = a.get('_dejadas', {}); arr = {k: v for k, v in a.items() if not k.startswith('_')}
mal = []
for k, v in arr.items():
    if k not in lista: mal.append(f'{k}: no está en la lista'); continue
    if len(v) != 3: mal.append(f'{k}: hacen falta 3 valores'); continue
    es = lista[k]['es']; antes, ahora = v[0], v[1]
    if es.count(antes) != 1: mal.append(f'{k}: el trozo actual sale {es.count(antes)} veces'); continue
    nuevo = es.replace(antes, ahora, 1)
    if nuevo.count('\n') != es.count('\n') or nuevo.count('\r') != es.count('\r'): mal.append(f'{k}: cambian los saltos de renglón')
    if re.findall(r'<[^>]*>|\{[^}]*\}', nuevo) != re.findall(r'<[^>]*>|\{[^}]*\}', es): mal.append(f'{k}: cambian las marcas')
    if len(nuevo) - len(es) > 12: mal.append(f'{k}: crece {len(nuevo) - len(es)} letras')
for k in dej:
    if k not in lista: mal.append(f'_dejadas {k}: no está en la lista')
    if k in arr: mal.append(f'{k}: está cambiada y dejada a la vez')
falta = [k for k in lista if k not in arr and k not in dej]
print(f'{g}: {len(arr)} cambiadas, {len(dej)} dejadas, {len(falta)} sin decidir, {len(mal)} fallos')
for m in mal: print('  FALLO', m)
for k in falta[:20]: print('  SIN DECIDIR', k)
sys.exit(1 if mal or falta else 0)
