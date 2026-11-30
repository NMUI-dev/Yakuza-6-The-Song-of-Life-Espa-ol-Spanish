# -*- coding: utf-8 -*-
"""(claude1, 27-11-2026) GLOSARIO DE GÉNERO EDITABLE del Yakuza 6, igual que el del Yakuza 5 (pedido del usuario).
  python glosario_genero_y6.py   -> C:\\Mods\\yakuza6\\GLOSARIO_GENERO_Y6.xlsx (lo crea o lo ACTUALIZA conservando lo del usuario)
Filas: una por PERSONAJE con nombre (hablantes_y6.json, juntando sus números P####) y una por cada NÚMERO sin nombre que dice o
recibe alguna frase con género en las escenas (genero_y6.py -> trabajo/genero_2711/escenas_y6.json).
Columnas: A clave (nombre o número), B números, C GÉNERO (H/M/?, editable), D ¿CONFIRMADO? (Sí/No, editable), E de dónde sale,
F foto (retratos profile_*.dds del juego), G escenas, H frases con género (dice / le dicen), I con quién habla, J ejemplo,
K NOTAS, L pruebas del japonés, M PARA DECIDIR (versión HOMBRE / MUJER con lo de antes), N propuesta (oculta).
"""
import collections, json, os, re, sys
sys.path.insert(0, r'C:\Mods\yakuza5\herramientas')
import genero_japones as J
from glosario_genero import dos_versiones, SIGNIF

R = r'C:\Mods\yakuza6'
XLSX = os.path.join(R, 'GLOSARIO_GENERO_Y6.xlsx')
T = os.path.join(R, 'trabajo', 'genero_2711')
HAB = os.path.join(R, 'trabajo', 'revision_steam_0511', 'hablantes_y6.json')
TEX = os.path.join(R, 'trabajo', 'extraido', 'ui', 'c', 'texture')
FOTO_DE = {'Kazuma Kiryu': 'kiryu', 'Haruka Sawamura': 'haruka', 'Shun Akiyama': 'akiyama', 'Daigo Dojima': 'daigo',
           'Makoto Date': 'date', 'Goro Majima': 'majima', 'Taiga Saejima': 'saejima', 'Haruto': 'haruto', 'Haruto Sawamura': 'haruto',
           'Yuta Usami': 'yuta', 'Tsuyoshi Nagumo': 'nagumo', 'Toru Hirose': 'hirose', 'Hirose': 'hirose', 'Kiyomi Matsunaga': 'matsunaga',
           'Big Lo': 'big', 'Takeru Kurusu': 'kurusu', 'Someya': 'someya', 'Sugai': 'sugai'}
COLS = ['Personaje (nombre o número de hablante)', 'Números de hablante', 'GÉNERO (H / M / ?)', '¿CONFIRMADO POR TI? (Sí / No)',
        'Propuesta: de dónde sale', 'Foto del juego', 'Escenas donde habla', 'Frases con género (dice / le dicen)',
        'Habla con', 'Ejemplo de lo que dice', 'NOTAS (tuyas)', 'Pruebas del japonés',
        'PARA DECIDIR: sus frases con lo de antes, en versión HOMBRE y MUJER', 'propuesta de la herramienta (no tocar)']
LL = {'½': '¡', '`': 'í', '|': 'Í'}
leg = lambda t: re.sub(r'<[^>]*>', '', ''.join(LL.get(c, c) for c in (t or ''))).replace('\r\n', ' / ').replace('\n', ' / ').replace('\r', '')


def leer(ruta=XLSX):
    if not os.path.exists(ruta): return {}
    import openpyxl
    out = {}
    for r in openpyxl.load_workbook(ruta, data_only=True).active.iter_rows(min_row=2, values_only=True):
        if not r or not r[0]: continue
        g = (r[2] or '?').strip().upper()[:1]
        out[str(r[0])] = (g if g in 'HM' else '?', str(r[3] or '').strip().lower().startswith('s'), str(r[13] or '') if len(r) > 13 else '')
    return out


def main():
    import openpyxl
    from openpyxl.drawing.image import Image as XImg
    from openpyxl.styles import Alignment, Font, PatternFill
    from PIL import Image
    hab = json.load(open(HAB, encoding='utf-8'))
    it = json.load(open(os.path.join(T, 'escenas_y6.json'), encoding='utf-8'))
    viejo = leer()
    clave = lambda p: (hab[p]['nombre'] if p in hab and hab[p].get('nombre') else p) if p else None
    filas = collections.OrderedDict()
    def fila(k):
        return filas.setdefault(k, {'nums': set(), 'escenas': collections.Counter(), 'dice': 0, 'oye': 0, 'con': collections.Counter(),
                                    'ej': '', 'decidir': [], 'vistos': set(), 'g': '?', 'fuente': ''})
    # fotos: retratos de perfil del juego (pause_profile.bin: clave de la textura y nombre completo), emparejados por nombre
    prof = json.load(open(os.path.join(R, 'trabajo', 'armp_json', 'pause_profile.bin.json'), encoding='utf-8'))
    perfiles = {}
    for i in range(1, prof['ROW_COUNT']):
        for kk, v in prof[str(i)].items():
            if v.get('name'): perfiles[v['name']] = (kk, v.get('explanation') or '')
    nombres_hab = {v['nombre'] for v in hab.values() if v.get('nombre')}
    for n in nombres_hab:
        for full, (kk, ex) in perfiles.items():
            if n == full or n in full.split():
                tx = {'matsunga': 'matsunaga', 'jimy': 'jimy'}.get(kk, kk)
                if os.path.exists(os.path.join(TEX, f'profile_{tx}.dds')): FOTO_DE.setdefault(n, tx)
    genero_hab = {}
    for v in hab.values():
        if v.get('nombre') and v.get('genero') in ('H', 'M'): genero_hab.setdefault(v['nombre'], v['genero'])
    personas = {x['oye'] if x['forma'].startswith('tú:') else x['habla'] for x in it if not x['forma'].startswith('nos:')}
    for x in it:
        for papel, p in (('dice', x['habla']), ('oye', x['oye'])):
            if not p or p not in personas: continue
            k = clave(p); f = fila(k); f['nums'].add(p); f['escenas'][x['tabla']] += 1
            otro = x['oye'] if papel == 'dice' else x['habla']
            if otro: f['con'][clave(otro)] += 1
        quien = x['oye'] if x['forma'].startswith('tú:') else x['habla']
        if not quien or x['forma'].startswith('nos:'): continue
        k = clave(quien); f = fila(k)
        f['dice' if not x['forma'].startswith('tú:') else 'oye'] += 1
        if x['genero_persona'] != '?' and f['g'] == '?': f['g'], f['fuente'] = x['genero_persona'], x['fuente']
        if not f['ej'] and x['habla'] == quien: f['ej'] = leg(x['es'])[:150]
        otra = dos_versiones(x['es'], x['forma'])
        if otra and otra != x['es'] and x['en'] not in f['vistos'] and len(f['decidir']) < 3:
            f['vistos'].add(x['en'])
            h, m = (x['es'], otra) if x['genero_forma'] == 'H' else (otra, x['es'])
            antes = '  |  '.join(leg(a)[:90] for a in x['antes'][-2:] if a)
            papel = f"le dicen a {k} (lo dice {clave(x['habla'])})" if x['forma'].startswith('tú:') else f'{k} dice'
            f['decidir'].append((f'antes: {antes}\n' if antes else '') + f'(escena {x["tabla"]}; {papel})\n'
                                f'  si es HOMBRE: {leg(h)[:160]}\n  si es MUJER:  {leg(m)[:160]}')
    # japonés por número
    ja = collections.defaultdict(lambda: [0, 0, []])
    for x in it:
        p = x['habla']; t = x['ja'] or ''
        for pat, g, que in ((J.YO_H, 0, 'yo de hombre'), (J.YO_M, 1, 'yo de mujer'), (J.FIN_H, 0, 'final de hombre'), (J.FIN_M, 1, 'final de mujer')):
            mm = pat.search(t)
            if mm:
                a = ja[clave(p)]; a[g] += 1
                if len(a[2]) < 3:
                    pal = mm.group(0).strip().rstrip('！!？?。…ー〜♪ 」')
                    sig = next((v for kk, v in SIGNIF.items() if pal.endswith(kk) or pal.startswith(kk)), que)
                    a[2].append(f'«{mm.group(0).strip()}» = {sig}\n   en: {t[:60]}')
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'Personajes'; ws.append(COLS)
    for c in ws[1]: c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor='444444'); c.alignment = Alignment(wrap_text=True, vertical='top')
    amar = PatternFill('solid', fgColor='FFF2CC'); verde = PatternFill('solid', fgColor='D9EAD3')
    tmp = os.path.join(T, 'glosario_fotos'); os.makedirs(tmp, exist_ok=True)
    orden = sorted(filas, key=lambda k: (0 if k in FOTO_DE else 1, -(filas[k]['dice'] + filas[k]['oye']), str(k)))
    for k in orden:
        f = filas[k]; g, fuente = f['g'], f['fuente']
        if g == '?' and k in genero_hab: g, fuente = genero_hab[k], 'hablantes_y6 (revisión del 05-11)'
        a = ja.get(k)
        if g == '?' and a and J.decidir(a[0], a[1]) != '?': g, fuente = J.decidir(a[0], a[1]), 'japonés de este hablante'
        gu, conf, prop_vieja = viejo.get(str(k), (None, False, ''))
        cambio = bool(gu) and not conf and prop_vieja and gu != prop_vieja
        if conf: fuente = 'CONFIRMADO por ti'
        elif cambio: fuente = 'lo cambiaste tú (sin confirmar)'
        jt = ([f'japonés: {a[0]} pruebas de hombre / {a[1]} de mujer'] + a[2]) if a and (a[0] or a[1]) else []
        ws.append([str(k), ', '.join(sorted(f['nums'])[:12]) + (' …' if len(f['nums']) > 12 else ''), gu if (conf or cambio) else g,
                   'Sí' if conf else 'No', fuente or 'sin datos: decide tú (mira la columna M)', '',
                   ', '.join(e for e, _ in f['escenas'].most_common(5)), f"{f['dice']} / {f['oye']}",
                   ', '.join(f'{c} ({n})' for c, n in f['con'].most_common(6)), f['ej'], '', '\n'.join(jt),
                   '\n\n'.join(f['decidir']), g])
        r = ws.max_row
        for c in ws[r]: c.alignment = Alignment(wrap_text=True, vertical='top')
        ws.cell(r, 3).fill = verde if conf else amar
        if k in FOTO_DE and os.path.exists(os.path.join(TEX, f'profile_{FOTO_DE[k]}.dds')):
            im = Image.open(os.path.join(TEX, f'profile_{FOTO_DE[k]}.dds')).convert('RGBA'); bg = Image.new('RGBA', im.size, (60, 60, 60, 255))
            bg.alpha_composite(im); im = bg.convert('RGB'); im.thumbnail((110, 110))
            q = os.path.join(tmp, re.sub(r'\W+', '_', k) + '.png'); im.save(q); ws.add_image(XImg(q), f'F{r}'); ws.row_dimensions[r].height = 86
    if os.path.exists(XLSX):
        notas = {str(r[0]): r[10] for r in openpyxl.load_workbook(XLSX).active.iter_rows(min_row=2, values_only=True) if r and r[0] and len(r) > 10 and r[10]}
        for row in ws.iter_rows(min_row=2):
            if str(row[0].value) in notas: row[10].value = notas[str(row[0].value)]
    for i, w in enumerate([24, 22, 12, 14, 34, 17, 24, 12, 30, 50, 30, 50, 95, 8], 1): ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = w
    ws.column_dimensions['N'].hidden = True; ws.freeze_panes = 'B2'; ws.auto_filter.ref = ws.dimensions
    ay = wb.create_sheet('Cómo usarlo')
    for l in ['GLOSARIO DE GÉNERO - YAKUZA 6 (herramientas\\glosario_genero_y6.py; al rehacerlo se conserva lo tuyo)', '',
              'En el Yakuza 6 cada frase de escena trae un NÚMERO de quien habla (P1234). Kiryu tiene muchos números distintos.',
              'Filas con nombre = personajes ya identificados (juntan todos sus números). Filas «P1234» = números sin nombre.',
              '1. Columna C: H = hombre, M = mujer, ? = no se sabe. 2. Columna D: «Sí» cuando lo confirmes.',
              '3. Para decidir: foto (F), con quién habla (I), japonés (L) y la columna M con la frase en versión HOMBRE y MUJER.',
              '4. Columna K: tus notas. Guarda con el mismo nombre (formato Excel).']:
        ay.append([l])
    ay.column_dimensions['A'].width = 120
    wb.save(XLSX)
    st = collections.Counter(ws.cell(r, 3).value for r in range(2, ws.max_row + 1))
    print(ws.max_row - 1, 'filas', dict(st), 'fotos', len(ws._images), '->', XLSX)


if __name__ == '__main__':
    main()
