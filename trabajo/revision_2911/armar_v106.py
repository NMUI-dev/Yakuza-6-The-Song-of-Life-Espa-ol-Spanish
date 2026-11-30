# -*- coding: utf-8 -*-
r"""(claude1, 29-11-2026) Yakuza 6: arreglos de GÉNERO, NEUTROS y SALTOS DE RENGLÓN sobre la v1.0.5 publicada (pedido del
usuario: la misma revisión que el Yakuza 5). NO es una versión numerada ni publicada todavía.
  copiar    entrega_v1.0.5 -> entrega_en_curso (una vez; la v1.0.5 no se toca)
  meter     los arreglos de trabajo/genero_2711 en el textos.csv de entrega_en_curso, por su texto INGLÉS (el CSV junta las
            celdas con el mismo inglés: en todas es la misma frase de la misma persona o un neutro, que vale para todos).
            Comprueba que cada trozo esté UNA vez, guarda la lista de filas cambiadas (cambios_v106.json) y el CSV de antes.
  aplicar   (20-40 min) la herramienta pública -> salida -> archivos
  comparar  1) db_e celda a celda contra la v1.0.5: toda diferencia tiene que ser un cambio de cambios_v106.json;
            2) ida y vuelta: «extraer» de lo armado tiene que dar el mismo español que el CSV metido (incluye talk.par).
Uso: python -I -X utf8 armar_v106.py copiar|meter|aplicar|comparar
"""
import csv, glob, hashlib, json, os, shutil, subprocess, sys
from pathlib import Path

aqui = Path(__file__).resolve().parent
Y6 = Path('C:/Mods/yakuza6')
PUBLICADA = Y6 / 'entrega_v1.0.5'
NUEVA = Y6 / 'entrega_en_curso'
HERR = NUEVA / 'Herramientas para traduccion'
CSV = HERR / 'trabajo' / 'textos.csv'
INGLES = Y6 / 'trabajo' / 'faltan_c2' / 'orig_en'
G = Y6 / 'trabajo' / 'genero_2711'
ARMP = Y6 / 'trabajo' / 'armp_json'
REARMP = HERR / 'programas' / 'reARMP' / 'reARMP.py'
LISTAS = ['arreglos_y6.json', 'arreglos_saltos_y6.json', 'arreglos_neutras_y6_sub.json', 'arreglos_neutras_y6_resto.json',
          'arreglos_neutras_y6_otros.json', 'arreglos_extra_y6.json']
csv.field_size_limit(10 ** 9)
JUEGO = str.maketrans({'Í': '|', 'í': '`'})      # la herramienta escribe la í en la casilla de «`»
DELJUEGO = str.maketrans({'|': 'Í', '`': 'í'})


def norm(s): return s.replace('\r\n', '\n').replace('\r', '\n')


def herramienta(orden):
    extra = ['--a-archivos'] if orden == 'aplicar' else []
    r = subprocess.run([sys.executable, '-X', 'utf8', 'herramienta_traduccion.py', orden, '--ingles', str(INGLES)] + extra,
                       cwd=HERR, stdin=subprocess.DEVNULL)
    if r.returncode: sys.exit('la herramienta falló en «%s»' % orden)


def leer_csv():
    filas = list(csv.reader(open(CSV, encoding='utf-8-sig', newline=''), delimiter=';'))
    return filas[0], filas[1:]


def ingles_de(clave):
    """Texto inglés de una clave de arreglo: «tabla#fila» (escenas), «archivo.bin.json|/ruta» (saltos) o «csv#id»."""
    if clave.startswith('csv#'): return ('id', clave[4:])
    if '|' in clave:
        f, ruta = clave.split('|', 1); x = json.load(open(ARMP / f, encoding='utf-8'))
        for k in ruta.split('/')[1:]: x = x[k] if isinstance(x, dict) else x[int(k)]
        return ('en', x)
    tabla, fila = clave.rsplit('#', 1)
    f = ARMP / f'sound_auth_subtitles_speech_list_{tabla}.bin.json'
    if not f.exists(): f = ARMP / f'{tabla}.bin.json'
    d = json.load(open(f, encoding='utf-8'))
    return ('en', d[fila]['']['4'])


def meter():
    cab, filas = leer_csv(); i_id, i_en, i_es = cab.index('id'), cab.index('ingles'), cab.index('espanol')
    por_en = {}; por_id = {f[i_id]: f for f in filas}
    for f in filas: por_en.setdefault(norm(f[i_en]), []).append(f)
    antes = {f[i_id]: f[i_es] for f in filas}
    mal, puestos = [], 0
    for lista in LISTAS:
        p = G / lista
        if not p.exists(): mal.append(f'falta {lista}'); continue
        for clave, v in json.load(open(p, encoding='utf-8')).items():
            if clave.startswith('_'): continue
            trozo, nuevo = v[0], v[1]
            tipo, valor = ingles_de(clave)
            fs = [por_id[valor]] if tipo == 'id' else por_en.get(norm(valor), [])
            if len(fs) != 1: mal.append(f'{lista} {clave}: {len(fs)} filas en el CSV'); continue
            # (las listas salen del juego, que escribe la í como «`» y la Í como «|»; el CSV lleva la letra normal)
            f = fs[0]; es = norm(f[i_es]); t, n = norm(trozo).translate(DELJUEGO), norm(nuevo).translate(DELJUEGO)
            if es.count(t) == 1: f[i_es] = es.replace(t, n, 1); puestos += 1
            elif n in es and t not in es: puestos += 1           # (ya puesto por otra clave con el mismo inglés)
            else: mal.append(f'{lista} {clave}: el trozo sale {es.count(t)} veces: {trozo[:50]!r}')
    if mal:
        for m in mal: print('  FALLO', m)
        sys.exit(f'PARO: {len(mal)} arreglos no entran (el CSV no se ha tocado)')
    if not (aqui / 'textos_antes_v106.csv').exists(): shutil.copy(CSV, aqui / 'textos_antes_v106.csv')
    with open(CSV, 'w', encoding='utf-8-sig', newline='') as o:
        w = csv.writer(o, delimiter=';', quoting=csv.QUOTE_ALL); w.writerow(cab); w.writerows(filas)
    cambios = {f[i_id]: [f[i_en], antes[f[i_id]], f[i_es]] for f in filas if f[i_es] != antes[f[i_id]]}
    json.dump(cambios, open(aqui / 'cambios_v106.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'arreglos puestos: {puestos} | filas del CSV cambiadas: {len(cambios)} | copia: textos_antes_v106.csv')
    # (29-11) la primera tanda de saltos pegó palabras («hacecasi», «Apuestoa», «Dragónde») y nadie lo vio: se listan las
    # palabras de los arreglos que no salen en NINGUNA otra parte de la traducción, para mirarlas una a una
    import re
    vocab = set()
    for f in csv.DictReader(open(aqui / 'textos_antes_v106.csv', encoding='utf-8-sig', newline=''), delimiter=';'):
        vocab.update(w.lower() for w in re.findall(r'\w+', f['espanol']))
    raras = {k: [w for w in re.findall(r'\w+', b) if w.lower() not in vocab] for k, (_, _, b) in cambios.items()}
    raras = {k: v for k, v in raras.items() if v}
    print(f'palabras que no salen en ninguna otra parte (mirar que no estén pegadas): {len(raras)}')
    for k, v in raras.items(): print('   ', k, v)


def md5(p): return hashlib.md5(open(p, 'rb').read()).hexdigest()


def exportar(bin_, destino):
    destino.mkdir(parents=True, exist_ok=True); shutil.copy(bin_, destino / bin_.name)
    subprocess.run([sys.executable, str(REARMP), bin_.name], cwd=destino, check=True, stdout=subprocess.DEVNULL,
                   stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL)
    return json.load(open(destino / (bin_.name + '.json'), encoding='utf-8'))


def hojas(x, ruta=''):
    if isinstance(x, dict):
        for k, v in x.items(): yield from hojas(v, ruta + '/' + k)
    elif isinstance(x, list):
        for k, v in enumerate(x): yield from hojas(v, ruta + '/' + str(k))
    else: yield ruta, x


def comparar():
    cambios = json.load(open(aqui / 'cambios_v106.json', encoding='utf-8'))
    esperado = {}
    for en, a, b in cambios.values():
        for sep in ('\n', '\r\n'):
            esperado.setdefault(norm(a).translate(JUEGO).replace('\n', sep), set()).add(norm(b).translate(JUEGO).replace('\n', sep))
    tmp = Path(os.environ.get('TEMP', '.')) / 'comparar_v106'; shutil.rmtree(tmp, ignore_errors=True)
    distintas = [Path(p).name for p in sorted(glob.glob(str(PUBLICADA / 'archivos' / 'db_e' / '*.bin')))
                 if md5(p) != md5(NUEVA / 'archivos' / 'db_e' / Path(p).name)]
    ok, raros = 0, []
    for t in distintas:
        a = dict(hojas(exportar(PUBLICADA / 'archivos' / 'db_e' / t, tmp / 'a'))); b = dict(hojas(exportar(NUEVA / 'archivos' / 'db_e' / t, tmp / 'b')))
        for k in sorted(set(a) | set(b)):
            if a.get(k) == b.get(k): continue
            if (k.endswith(('/button', '/limit_time')) and 'live_chat' in t) or k.endswith('/TEXT_COUNT'): ok += 1
            elif isinstance(a.get(k), str) and b.get(k) in esperado.get(a.get(k), ()): ok += 1
            else: raros.append((t, k, a.get(k), b.get(k)))
    otros = [n for n in ('talk.par', 'font.par', 'ui.par') if md5(PUBLICADA / 'archivos' / n) != md5(NUEVA / 'archivos' / n)]
    print(f'db_e: {len(distintas)} tablas distintas | celdas esperadas: {ok} | INESPERADAS: {len(raros)} | otros cambiados: {otros}')
    for r in raros[:30]: print('  ', r[0], r[1], repr(r[2])[:70], '->', repr(r[3])[:70])
    # ida y vuelta: extraer de lo armado y comparar el español con el CSV metido
    metido = {f[0]: f for f in leer_csv()[1]}
    shutil.copy(CSV, aqui / 'textos_metido_v106.csv')
    herramienta('extraer')
    cab, filas = leer_csv(); i_id, i_es = cab.index('id'), cab.index('espanol')
    shutil.copy(CSV, aqui / 'textos_ida_y_vuelta_v106.csv'); shutil.copy(aqui / 'textos_metido_v106.csv', CSV)
    sacado = {f[i_id]: f[i_es] for f in filas}
    dif = [k for k, f in metido.items() if norm(sacado.get(k, '')) != norm(f[i_es])]
    print(f'ida y vuelta: {len(metido)} filas, {len(dif)} distintas')
    for k in dif[:15]: print('   ', k, repr(metido[k][i_es][:60]), '->', repr(sacado.get(k, '')[:60]))
    return not raros and not dif


paso = sys.argv[1] if len(sys.argv) > 1 else ''
if paso == 'copiar':
    if NUEVA.exists(): sys.exit(f'{NUEVA} ya existe: no se copia encima')
    shutil.copytree(PUBLICADA, NUEVA); shutil.rmtree(HERR / 'salida', ignore_errors=True); print('copiada')
elif paso == 'meter': meter()
elif paso == 'aplicar': herramienta('aplicar')
elif paso == 'comparar': sys.exit(0 if comparar() else 1)
else: sys.exit(__doc__)
