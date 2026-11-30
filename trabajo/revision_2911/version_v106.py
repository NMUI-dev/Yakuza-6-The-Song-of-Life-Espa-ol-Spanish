# -*- coding: utf-8 -*-
"""(claude1, 29-11-2026) Pone el número v1.0.6 al Yakuza 6 de entrega_en_curso (instalar.ps1, .bat, LEEME) y el bloque
«CAMBIOS EN LA v1.0.6». Las cifras salen de las listas de arreglos (no a mano) y se comprueba que sumen las filas de
cambios_v106.json. Copia de lo de antes en textos_antes/. Se puede lanzar dos veces (la segunda no cambia nada).
Uso: python -I -X utf8 version_v106.py
"""
import json, shutil, sys
from pathlib import Path

aqui = Path(__file__).resolve().parent
E = Path(r'C:\Mods\yakuza6\entrega_en_curso')
G = Path(r'C:\Mods\yakuza6\trabajo\genero_2711')


def leer(f): return {k: v for k, v in json.load(open(G / f, encoding='utf-8')).items() if not k.startswith('_')}


notas = {}
for f in ['arreglos_y6.json', 'arreglos_neutras_y6_sub.json', 'arreglos_neutras_y6_resto.json',
          'arreglos_neutras_y6_otros.json', 'arreglos_extra_y6.json']:
    notas.update({k: ' '.join(map(str, v[2:])) for k, v in leer(f).items()})
ancho = [k for k, n in notas.items() if n.startswith('ANCHO')]
neutro = [k for k, n in notas.items() if n.startswith('neutro')]
error = [k for k in notas if k not in ancho and k not in neutro]
saltos = leer('arreglos_saltos_y6.json')
filas = len(json.load(open(aqui / 'cambios_v106.json', encoding='utf-8')))
total = len(error) + len(neutro) + len(ancho) + len(saltos)
print(f'género mal: {len(error)} | neutro: {len(neutro)} | anchos: {len(ancho)} | saltos: {len(saltos)} | total {total} | filas CSV {filas}')
if total != filas or len(error) != 6: sys.exit('PARO: las cifras no cuadran con cambios_v106.json')

BLOQUE = f'''CAMBIOS EN LA v1.0.6 (29-11-2026; género según QUIÉN habla de verdad)
- Revisado el género de las frases según quién habla y a quién (el juego guarda en cada subtítulo el número de quien
  habla; se miró su voz y el japonés). Corregidas {len(error)} con el sexo equivocado: la madre de Shizuko («orgullosa»),
  la Mama del bar («avergonzada»), una mensajera («No estoy segura»), Sora («Tú también eres bastante lindo»),
  Kiryu a Hiji («humana») y a Amano («¿Estás segura?»).
- Personajes de los que el juego no dice si son hombre o mujer (espectadores del Chat en vivo, jugadores de mahjong,
  gente sin nombre): {len(neutro)} frases en neutro («Todo listo», «¿Seguro que esto está bien?», «No digas tonterías.»).
- {len(saltos)} textos con un salto de renglón de más: salían partidos en un renglón de más o con una palabra
  cortada («pimiento / s verdes»).
- {len(ancho)} subtítulos demasiado anchos, repartidos en dos renglones.
'''
CAMBIOS = [
    ('LEEME.txt', 'YAKUZA 6: THE SONG OF LIFE - TRADUCCIÓN AL ESPAÑOL v1.0.5 (06-11-2026)',
     'YAKUZA 6: THE SONG OF LIFE - TRADUCCIÓN AL ESPAÑOL v1.0.6 (29-11-2026)'),
    ('LEEME.txt', 'CAMBIOS EN LA v1.0.5 (revisión de TODA', BLOQUE + 'CAMBIOS EN LA v1.0.5 (revisión de TODA'),
    ('LEEME.txt', 'ACTUALIZAR DESDE CUALQUIER VERSIÓN ANTERIOR (v1.0 a v1.0.4)',
     'ACTUALIZAR DESDE CUALQUIER VERSIÓN ANTERIOR (v1.0 a v1.0.5)'),
    ('LEEME.txt', 'QUÉ TRADUCE (v1.0.5)', 'QUÉ TRADUCE (v1.0.6)'),
    ('instalar.ps1', '# Yakuza 6: The Song of Life - Traducción al español v1.0.5 (06-11-2026)',
     '# Yakuza 6: The Song of Life - Traducción al español v1.0.6 (29-11-2026)'),
    ('instalar.ps1', '$VERSION = "1.0.5"', '$VERSION = "1.0.6"'),
    ('INSTALAR o QUITAR.bat', 'rem Yakuza 6 - Traduccion al espanol v1.0.5: instalar o quitar',
     'rem Yakuza 6 - Traduccion al espanol v1.0.6: instalar o quitar'),
]
copias = aqui / 'textos_antes'; copias.mkdir(exist_ok=True)
for nombre in sorted({c[0] for c in CAMBIOS}):
    p = E / nombre; raw = p.read_bytes()
    bom = raw.startswith(b'\xef\xbb\xbf'); s = raw.decode('utf-8-sig')
    crlf = '\r\n' in s
    if not (copias / nombre).exists(): shutil.copy(p, copias / nombre)
    for f, a, b in CAMBIOS:
        if f != nombre: continue
        a2, b2 = (a.replace('\n', '\r\n'), b.replace('\n', '\r\n')) if crlf else (a, b)
        if b2 in s: continue   # ya puesto
        if s.count(a2) != 1: sys.exit(f'PARO: «{a[:50]}» sale {s.count(a2)} veces en {nombre}')
        s = s.replace(a2, b2)
    p.write_bytes((b'\xef\xbb\xbf' if bom else b'') + s.encode('utf-8'))
    print('puesto:', nombre)
quedan = [n for n in ('LEEME.txt', 'instalar.ps1', 'INSTALAR o QUITAR.bat')
          if 'v1.0.5 (06' in (E / n).read_text(encoding='utf-8-sig') or '"1.0.5"' in (E / n).read_text(encoding='utf-8-sig')]
print('siguen con 1.0.5 en la cabecera:', quedan or 'ninguno')
