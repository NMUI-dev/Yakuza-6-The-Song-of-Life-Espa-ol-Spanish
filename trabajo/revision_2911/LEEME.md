# Yakuza 6 v1.0.6 (29-11-2026): género según quién habla de verdad

La misma revisión que el Yakuza 5 v1.0.11, con la regla del usuario del 29-11: si el juego no dice el sexo de un
personaje, la frase va en NEUTRO; el género solo donde el juego lo dice.

- **Quién habla:** en las escenas, cada subtítulo lleva el número de quien habla (`genero_y6.py`, con el japonés de
  `db/ja`). La voz de cada número dice el sexo: `speech_*_f_*` = mujer. `neutras_y6.py` saca las frases con palabras de
  género de personajes sin sexo comprobado (escenas, chat en vivo, mahjong, calle, misiones); 3 ayudantes las revisaron
  con el japonés y la voz (`validar_neutras_y6.py` comprueba cada respuesta).
- **Arreglos (92 filas del textos.csv):** 6 con el sexo equivocado (madre de Shizuko, la Mama, la mensajera P2373, Sora,
  Hiji, Amano), 29 neutros, 2 subtítulos demasiado anchos y 55 saltos de renglón de más.
- **Saltos de renglón de más:** el inglés trae a veces un `\r` suelto (sin `\n`) que no hace salto; la herramienta lo
  pasó a salto de verdad. `saltos_sueltos.py` lo quita: junta con espacio, sin espacio si es una palabra partida
  («pimiento» + «s») o delante de un signo, y reparte las palabras si la línea queda más larga que antes.
  OJO (29-11): su primera versión pegaba siempre los trozos («hacecasi», «Apuestoa»); `armar_v106.py meter` lista ahora
  las palabras de los arreglos que no salen en ninguna otra parte de la traducción, para verlas una a una.
- **Cómo se meten:** `armar_v106.py copiar|meter|aplicar|comparar`. Meter: cada arreglo por su texto INGLÉS en el
  textos.csv (el juego escribe la í como «`» y la Í como «|»); aplicar con la herramienta pública; comparar celda a
  celda con la v1.0.5 publicada (toda diferencia tiene que ser un arreglo) y extraer otra vez lo armado (ida y vuelta).
- **Número:** `version_v106.py` (instalador, .bat y LEEME; cifras sacadas de las listas).

Archivos: `arreglos_*.json` (clave: `tabla#fila` de escena, `archivo.bin.json|/ruta` o `csv#id` -> [texto que debe
estar, texto nuevo, quién y por qué]).
