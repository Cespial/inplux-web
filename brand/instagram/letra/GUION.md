# «Escrita a mano» · invitación a The State of the Art of AI in LATAM

Reel 9:16 de 42 s. Referente: anuncio de Runway «así usé Claude para volver mi letra una tipografía» (38 s).
Idea propia: **las invitaciones importantes se escriben a mano; nosotros hacemos software, así que le enseñamos a
escribir.** El tutorial termina en la invitación misma, escrita con la letra recién fabricada.

Evento: jueves 10 de diciembre de 2026, 7:00 p. m., Consulado de Colombia en San Francisco (111 Pine St, Suite 1400).

## Guion (locución ElevenLabs, voz «Sebastián paisa», acelerada 5 % en la mezcla)

| s | Locución | Imagen |
|---|---|---|
| 0,3 | Así usamos Claude | Siete «planetas» con el mismo horizonte: Pacífico, cafetales, niebla del Golden Gate, selva, salar, Medellín de noche, páramo |
| 1,2 | para crear una tipografía, | Rejilla de tipografías; entra «INPLUX Mano» y el cursor la elige |
| 2,5 | y convertir | Ficha de la tipografía (2 estilos, 353 glifos) |
| 3,2 | estos subtítulos… en estos. | «estos subtítulos» en Rethink Sans → «estos.» en la letra nueva, con temblor |
| 5,5 | ¿Para qué? Para escribirte una invitación a mano. | Video: manos que se acercan a un sobre |
| 8,5 | Primero pedimos a un modelo de imagen | Video: pluma trazando |
| 10,2 | una hoja con cada letra, números y signos. | El pedido se teclea y aparece la hoja real; acercamiento |
| 13,4 | Pero escribimos desde América Latina: | Tierra de noche, Sudamérica |
| 15,5 | faltaban la eñe, las tildes, y el signo que abre la pregunta. | Casillas vacías que se llenan: Ñ ñ · á é í ó ú · ¿ ¡ ü |
| 19,5 | La pedimos tres veces, | Las tres hojas |
| 20,9 | para que ninguna letra se repita igual. | Tres «a» distintas que se superponen |
| 23,0 | Claude limpió cada trazo, | La «a» de la hoja (píxeles) → la «a» limpia |
| 24,2 | lo volvió vector | Contorno y nodos reales del glifo |
| 25,0 | y armó la fuente: | «Trabajando… 5 min 55 s» |
| 25,9 | seis minutos. | Los archivos OTF, TTF y WOFF2 |
| 27,1 | Y le pedimos subtitular este video con esa letra. | Miniaturas del propio video; una crece y se subtitula |
| 30,0 | Ahora sí: estás invitado. | Video: la tarjeta sale del sobre |
| 32,0 | The State of the Art of AI in LATAM. Diez de diciembre, siete de la noche, Consulado de Colombia en San Francisco. | La invitación se escribe sobre la tarjeta |
| 39,1 | (música) | Cierre blanco: INPLUX + Consulado, LATAM, fecha, hora, lugar, «Reserva tu lugar» |

## Lo que el video afirma y cómo ocurrió (17-nov-2026)

- **«Pedimos a un modelo de imagen una hoja con cada letra»**: un pedido a ChatGPT imagen; devolvió 90 caracteres en
  cuadrícula de 10 × 9 (`hoja/originales/hoja1.png`).
- **«Faltaban la eñe, las tildes y el signo que abre la pregunta»**: cierto. Se pidió «cada letra del abecedario» en
  español y llegó sin Ñ, sin vocales con tilde y sin ¿ ¡. Se pidieron aparte (`hoja2-es.png`).
- **«La pedimos tres veces»**: `hoja1`, `hoja3` y `hoja4` son tres pasadas de la misma mano; dan las 3 variantes por carácter.
- **«Claude limpió cada trazo, lo volvió vector y armó la fuente: seis minutos»**: `fuente.py` (rejilla → casilla →
  potrace → fontTools), 19:08:01 → 19:13:56 = 5 min 55 s (`tmp/tiempos.txt`). 353 glifos por peso, interletraje por
  perfiles de tinta (5.315 pares), rotación de variantes con `calt`.
- **«Subtitular este video con esa letra»**: los subtítulos manuscritos usan `fuente/anim/INPLUXMano-R{0,1,2}`; el
  temblor es el cambio de variante a 8 cuadros por segundo, no un filtro.
- La letra es **diseñada, de nadie**: el guion no dice «nuestra letra».

## Cómo se rehace

```
python3 fuente.py            # tipografía desde las hojas
python3 voz_el.py todo sebastian   # locución con tiempos por palabra (otras: juan, sofia)
python3 audio_el.py          # música (a, b) y efectos
python3 preparar.py && python3 preparar.py clips
python3 montar.py hoja       # hoja de golpes
python3 montar.py todo       # reel con logo del Consulado
python3 montar.py todo sinlogo   # mismo reel, cierre sin el logo del Consulado
```

## Pendientes antes de publicar

- Enlace de registro (el cierre dice «enlace en el perfil»).
- Visto bueno del Consulado al uso de su logo y a la pauta; archivo oficial del logo (el actual sale de su Instagram).
- Elegir voz definitiva (pruebas en `audio/prueba-*`): Sebastián paisa (en uso), Juan o Sofía.

Interno (no publicar): hojas de glifos con ChatGPT imagen; tipografía armada con Claude; planos e imágenes de
Midjourney (foto fija y Video); voz, música y efectos de ElevenLabs.
