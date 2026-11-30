# -*- coding: utf-8 -*-
"""(claude1, 27-11-2026) GÉNERO en las ESCENAS del Yakuza 6 (sound_auth_subtitles_speech_list_*), igual que la revisión del
Yakuza 5 del 27-11 (pedido del usuario). Cada fila trae el NÚMERO de quien habla (columna 1); la misma tabla existe en inglés
(trabajo/armp_json), en el español publicado (trabajo/genero_2711/es_json, de entrega_v1.0.5) y en JAPONÉS (genero_2711/ja_json,
del juego: data/db/ja), con las mismas filas.
Género de cada número:
  1. hablantes_y6.json (revisión del 05-11: nombre y pista por número),
  2. el japonés de ese número (yakuza5/herramientas/genero_japones.py: 俺/僕 contra あたし, finales; 3 pruebas y 85 %).
Quien escucha: el número de al lado (antes o después) que no sea el mismo.
  python genero_y6.py   -> trabajo/genero_2711/escenas_y6.json + resumen
"""
import collections, json, os, re, sys
sys.path.insert(0, r'C:\Mods\yakuza5\herramientas')
from genero_cinematicas import candidatas
import genero_japones as J

R = r'C:\Mods\yakuza6\trabajo'
EN, ES, JA = os.path.join(R, 'armp_json'), os.path.join(R, 'genero_2711', 'es_json'), os.path.join(R, 'genero_2711', 'ja_json')
HAB = os.path.join(R, 'revision_steam_0511', 'hablantes_y6.json')
SAL = os.path.join(R, 'genero_2711', 'escenas_y6.json')


def filas(p):
    d = json.load(open(p, encoding='utf-8')); out = []
    for i in range(1, d.get('ROW_COUNT', 0)):
        r = d.get(str(i), {}).get('', {})
        if isinstance(r.get('4'), str): out.append((i, r.get('1'), r['4']))
    return out


def pruebas_ja(t):
    h = m = 0; ej = []
    for pat, g, que in ((J.YO_H, 'H', 'yo de hombre'), (J.YO_M, 'M', 'yo de mujer'), (J.FIN_H, 'H', 'final de hombre'),
                        (J.FIN_M, 'M', 'final de mujer')):
        x = pat.search(t)
        if x:
            if g == 'H': h += 1
            else: m += 1
            ej.append(f'«{x.group(0).strip()}» ({que}): {t[:50]}')
    return h, m, ej


def main():
    hab = json.load(open(HAB, encoding='utf-8'))
    tablas = sorted(f for f in os.listdir(EN) if f.startswith('sound_auth_subtitles_speech_list_') and f.endswith('.json'))
    datos = {}; ja_num = collections.defaultdict(lambda: [0, 0, []])
    for f in tablas:
        if not (os.path.exists(os.path.join(ES, f)) and os.path.exists(os.path.join(JA, f))): continue
        en = filas(os.path.join(EN, f))
        es_d = {i: (n, t) for i, n, t in filas(os.path.join(ES, f))}; ja_d = {i: (n, t) for i, n, t in filas(os.path.join(JA, f))}
        malas = sum(1 for i, n, _ in en if i not in es_d or (i in ja_d and ja_d[i][0] != n))
        if malas: print('AVISO', f, malas, 'filas sin pareja'); 
        en = [x for x in en if x[0] in es_d]
        es = [(i, n, es_d[i][1]) for i, n, _ in en]
        ja = [(i, n, ja_d[i][1] if i in ja_d and ja_d[i][0] == n else '') for i, n, _ in en]
        datos[f] = (en, es, ja)
        for (_, n, _), (_, _, tj) in zip(en, ja):
            h, m, ej = pruebas_ja(tj); a = ja_num[n]; a[0] += h; a[1] += m
            if len(a[2]) < 3: a[2] += ej[:3 - len(a[2])]

    def genero(n):
        k = f'P{n}'
        if k in hab and hab[k].get('genero') in ('H', 'M'): return hab[k]['genero'], f"hablantes_y6: {hab[k]['nombre']} ({hab[k].get('pista', '')[:60]})"
        h, m, ej = ja_num.get(n, (0, 0, []))
        g = J.decidir(h, m)
        if g != '?': return g, f'japonés del número {k}: ' + '; '.join(ej[:2])
        return '?', ''

    items = []; st = collections.Counter()
    for f, (en, es, ja) in datos.items():
        nums = [x[1] for x in en]
        for k, ((i, n, ten), (_, _, tes), (_, _, tja)) in enumerate(zip(en, es, ja)):
            c = candidatas(tes)
            if not c: continue
            oye = None
            for j in list(range(k - 1, max(-1, k - 4), -1)) + list(range(k + 1, min(len(nums), k + 4))):
                if nums[j] != n: oye = nums[j]; break
            gq, fq = genero(n); go, fo = genero(oye) if oye is not None else ('?', '')
            for forma, g in c:
                tu = forma.startswith('tú:')
                gp, fp, per = (go, fo, oye) if tu else (gq, fq, n)
                est = 'plural' if forma.startswith('nos:') else ('?' if gp == '?' else ('bien' if gp == g else 'CHOCA'))
                st[est] += 1
                items.append({'tabla': f.replace('sound_auth_subtitles_speech_list_', '').replace('.bin.json', ''), 'fila': i,
                              'habla': f'P{n}', 'oye': f'P{oye}' if oye is not None else None, 'forma': forma, 'genero_forma': g,
                              'persona': f'P{per}' if per is not None else None, 'genero_persona': gp, 'fuente': fp, 'estado': est,
                              'en': ten, 'es': tes, 'ja': tja,
                              'antes': [f'[P{en[j][1]}] {es[j][2]}' for j in range(max(0, k - 2), k)],
                              'despues': [f'[P{en[j][1]}] {es[j][2]}' for j in range(k + 1, min(len(en), k + 3))]})
    json.dump(items, open(SAL, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    nums = {x[1] for v in datos.values() for x in v[0]}
    sin = [n for n in nums if genero(n)[0] == '?']
    print('tablas', len(datos), '| números de hablante', len(nums), '| sin género', len(sin), '|', dict(st), '->', SAL)


if __name__ == '__main__':
    main()
