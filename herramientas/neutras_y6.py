# -*- coding: utf-8 -*-
r"""(claude1, 29-11-2026) Yakuza 6: frases con género de personas SIN sexo comprobado (estado «?» o «CHOCA» de
trabajo/genero_2711/escenas_y6.json, salida de genero_y6.py) que el INGLÉS no marca (ma'am, sir, he, she...). Regla del
usuario (29-11, Yakuza 5): si no se sabe el sexo, la frase va en NEUTRO; el género solo donde el juego lo dice.
  python -I -X utf8 neutras_y6.py   -> trabajo/genero_2711/neutras_y6_<sub|resto>.json (clave «tabla#fila», con contexto)
"""
import json, os, re

R = os.path.join('C:' + os.sep, 'Mods', 'yakuza6', 'trabajo', 'genero_2711')
MARCA = re.compile(r"\b(ma'?am|sir|mister|mr|mrs|ms|miss|lady|ladies|gentlem[ae]n|madam|woman|women|man|men|girl|gal|boy|guy|"
                   r"lad|lass|son|daughter|mother|father|mom|dad|brother|sister|bro|sis|he|she|him|her|his|hers|king|queen|"
                   r"princess|prince|wife|husband|boyfriend|girlfriend|grandpa|grandma|uncle|aunt|old-timer|dude)\b", re.I)


def main():
    d = json.load(open(os.path.join(R, 'escenas_y6.json'), encoding='utf-8'))
    hechos = set()
    for f in ('arreglos_y6.json', 'arreglos_saltos_y6.json'):
        hechos |= {k for k in json.load(open(os.path.join(R, f), encoding='utf-8')) if not k.startswith('_')}
    out = {'sub': {}, 'resto': {}}
    for x in d:
        if x['estado'] not in ('?', 'CHOCA') or MARCA.search(x['en']): continue
        k = f"{x['tabla']}#{x['fila']}"
        if k in hechos: continue
        grupo = out['sub' if x['tabla'].startswith('sub') else 'resto']
        o = grupo.setdefault(k, {'clave': k, 'en': x['en'], 'es': x['es'], 'ja': x['ja'], 'palabra': [], 'habla': x['habla'],
                                 'oye': x['oye'], 'antes': x['antes'], 'despues': x['despues']})
        o['palabra'].append(x['forma'])
    for g, v in out.items():
        json.dump(list(v.values()), open(os.path.join(R, f'neutras_y6_{g}.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(g, len(v))


if __name__ == '__main__':
    main()
