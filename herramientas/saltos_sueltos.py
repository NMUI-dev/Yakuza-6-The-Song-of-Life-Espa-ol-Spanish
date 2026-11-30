# -*- coding: utf-8 -*-
"""(claude1, 27-11-2026) SALTOS DE RENGLÓN DE MÁS en el español del Yakuza 6.
El inglés del juego trae a veces un «\\r» SUELTO (sin «\\n») a mitad de frase («What do you think\\r I should do?»): no hace
salto. La herramienta de la traducción lo convirtió en «\\r\\n» (salto de verdad): en español sale un renglón de más partido
(«¿Qué crees / que debería hacer?») y a veces una palabra partida («pimiento / s verdes»). Visto el 27-11: 55 textos.
Arreglo: los saltos del inglés, en orden, son «\\r\\n» (de verdad) o «\\r» (suelto); si el español tiene los mismos saltos en el
mismo orden, se quitan los que en inglés eran sueltos (se pega el texto: «pimiento» + «s» = «pimientos»).
  python saltos_sueltos.py   -> trabajo/genero_2711/arreglos_saltos_y6.json (+ lista)
"""
import json, os, re

R = r'C:\Mods\yakuza6\trabajo'
EN, ES = os.path.join(R, 'armp_json'), os.path.join(R, 'genero_2711', 'es_json')
TABLAS = ['sound_auth_subtitles_speech_list_main12.bin.json', 'sound_auth_subtitles_speech_list_main01.bin.json',
          'item.bin.json', 'pause_mail.bin.json', 'pause_profile.bin.json', 'sound_auth.bin.json']


def textos(o, ruta=''):
    if isinstance(o, dict):
        for k, v in o.items(): yield from textos(v, ruta + '/' + k)
    elif isinstance(o, str): yield ruta, o


# (29-11) FALLO de la primera versión: pegaba SIEMPRE los trozos y salían «hacecasi», «Apuestoa», «Dragónde»; y al
# quitar el salto la línea podía quedar más larga que antes («...cortadas finas y fritas hasta», 56 letras). Ahora:
#  - si un trozo ya trae el espacio, se junta tal cual; si no, solo se pega si la palabra pegada existe en el resto de la
#    traducción («pimiento»+«s» = «pimientos»); si no existe, se junta con un espacio;
#  - si la línea más larga queda más larga que la más larga de antes, se reparten las mismas palabras entre los renglones
#    de verdad para que la más larga sea lo más corta posible (como revision_contexto_0611/equilibrar_lineas.py).
import csv, itertools
csv.field_size_limit(10 ** 9)
_VOCAB = None
ETQ = re.compile(r'<[^>]*>')
CSV_ANTES = [os.path.join(R, 'revision_2911', 'textos_antes_v106.csv'),
             os.path.join(os.path.dirname(R), 'entrega_v1.0.5', 'Herramientas para traduccion', 'trabajo', 'textos.csv')]


def vocab():
    global _VOCAB
    if _VOCAB is None:
        p = next(x for x in CSV_ANTES if os.path.exists(x))
        _VOCAB = set()
        for f in csv.DictReader(open(p, encoding='utf-8-sig', newline=''), delimiter=';'):
            _VOCAB.update(w.lower() for w in re.findall(r'\w+', f['espanol']))
    return _VOCAB


def juntar(izq, der):
    if izq.endswith(' ') or der.startswith(' ') or not izq or not der: return izq + der
    a, b = re.search(r'([\w`|]*)$', izq).group(1), re.match(r'([\w`|]*)', der).group(1)
    if not a or not b: return izq + der                       # «oportunidad» + «,» = «oportunidad,»
    de = lambda w: w.replace('`', 'í').replace('|', 'Í').lower()
    # se pega si la palabra pegada existe en la traducción, o si el trozo de la derecha es un final suelto que no es
    # palabra («pimiento» + «s»: «pimientos» solo sale aquí); «hace» + «casi», «Apuesto» + «a» llevan espacio
    if de(a + b) in vocab() or (len(b) <= 2 and b.islower() and (de(b) not in vocab() or b not in ('a', 'e', 'o', 'u', 'y', 'al', 'de', 'el', 'en', 'la', 'le', 'lo', 'me', 'mi', 'ni', 'no', 'se', 'si', 'su', 'te', 'tu', 'un', 'ya'))): return izq + der
    return izq + ' ' + der


def ancho(s): return len(ETQ.sub('', s))


TOPE_TABLA = [0]   # línea inglesa más larga de la tabla que se está mirando (la pone main)


def repartir(texto, antes):
    lineas = texto.split('\r\n')
    tope = max([ancho(x) for x in antes.split('\r\n')] + [TOPE_TABLA[0]])
    if len(lineas) < 2 or max(ancho(x) for x in lineas) <= tope: return texto
    palabras = ' '.join(x.strip(' ') for x in lineas).split(' ')
    mejor = None
    for cortes in itertools.combinations(range(1, len(palabras)), len(lineas) - 1):
        ls = [' '.join(palabras[a:b]) for a, b in zip((0,) + cortes, cortes + (len(palabras),))]
        m = max(ancho(x) for x in ls)
        if mejor is None or m < mejor[0]: mejor = (m, ls)
    return '\r\n'.join(mejor[1])


def arreglar(en, es):
    tok = re.findall(r'\r\n|\r', en)
    if 'r' not in ''.join('r' if t == '\r' else 'n' for t in tok): return None
    partes = es.split('\r\n')
    if len(partes) - 1 != len(tok): return None   # no cuadra: se deja para mirar a mano
    out = partes[0]
    for t, p in zip(tok, partes[1:]): out = out + '\r\n' + p if t == '\r\n' else juntar(out, p)
    return repartir(out, es)


def main():
    res = {'_que': 'Saltos de renglón de más (\\r suelto del inglés convertido en salto): tabla|ruta -> [antes, ahora]'}
    sin = []
    for f in TABLAS:
        if not os.path.exists(os.path.join(ES, f)): continue
        en = dict(textos(json.load(open(os.path.join(EN, f), encoding='utf-8'))))
        es = dict(textos(json.load(open(os.path.join(ES, f), encoding='utf-8'))))
        TOPE_TABLA[0] = max(ancho(x.replace('\r', '')) for t in en.values() for x in t.split('\r\n'))
        for r, t in en.items():
            if not re.search(r'\r(?!\n)', t) or r not in es or es[r].count('\r\n') <= t.count('\r\n'): continue
            nuevo = arreglar(t, es[r])
            if nuevo is None: sin.append((f, r, t, es[r])); continue
            res[f'{f}|{r}'] = [es[r], nuevo]
    json.dump(res, open(os.path.join(R, 'genero_2711', 'arreglos_saltos_y6.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(len(res) - 1, 'arreglados;', len(sin), 'sin cuadrar (a mano)')
    for f, r, t, e in sin: print('  A MANO', f, r, repr(t[:80]), '||', repr(e[:80]))
    return res


if __name__ == '__main__':
    r = main()
    for k, (a, b) in list(r.items())[1:8]: print(repr(a[:90]), '\n   ->', repr(b[:90]))
