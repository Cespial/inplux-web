# «The future is LATAM» · v3 de la película del evento (27-nov-2026)

Para pautar el fin de semana del 28–29 nov. Evento: The State of the Art of AI in LATAM, jue 10-dic-2026, 7 p. m.,
Consulado General de Colombia en San Francisco. Registro: https://partiful.com/e/zr8KTPlQGDiTzZBUxA3U

Referente: @saifgrafics (instagram.com/p/DgH_vLlM1TX, 29 s): tarjetas blancas a pantalla completa palabra por palabra,
trama de puntos, cortes al golpe y un final que empalma con el principio. Idea de Cristian: «el futuro es…» y un coro
de «LATAM» dicho por muchas voces; luego LATAM e IA. Sin mencionar cupos.

## Voz en off (Brian en inglés · Masculina profunda en español)

| Inglés | Español |
|---|---|
| Everyone wants to know where AI goes next. | Todos quieren saber hacia dónde va la inteligencia artificial. |
| The future is… | El futuro es… |
| *(coro: 18 voces dicen «Latam», «Latin America», «Latinoamérica», «América Latina»)* | *(igual)* |
| A region that buys fifteen times more AI than it funds. | Una región que compra quince veces más IA de la que financia. |
| So it started building its own. | Así que empezó a construir la suya. |
| AI built in Latin America. For Latin America. | IA hecha en América Latina. Para América Latina. |
| December tenth. San Francisco. | Diez de diciembre. San Francisco. |
| Hear it first-hand. | Escúchalo de primera mano. |

Cifra: 15× = la región tiene más del 15 % del mercado mundial de apps de IA de pago y ≈1 % de la inversión privada
(ILIA 2026, CENIA–CEPAL, p. 66). Es la misma del carrusel; va con la fuente en pantalla.

## Estructura (inglés; el español entra un poco más tarde y dura 31 s)

| s | Tramo |
|---|---|
| 0–2,6 | La Tierra de noche (NASA Black Marble), la pregunta palabra por palabra |
| 2,6–4 | Tarjeta blanca «The future is…» |
| 4–8,9 | Coro: 18 voces, una por corte, cada vez más rápido. Tarjeta negra, tarjeta blanca o ciudad en trama, con la palabra que dice esa voz |
| 8,9–10 | Todas encimadas, parpadeo de 1/8 s |
| 10 | Caída: LATAM enorme en teal sobre la Tierra en trama |
| 10,5–14,3 | Tarjeta blanca: contador 0 → 15× con la fuente |
| 14,3–16 | Pantallas reales de Gobia, Kelsen y Tribai |
| 16–19,5 | Ráfaga de manos y ciudades (Medellín, Bogotá, CDMX, Barranquilla): «Built in Latin America. / For Latin America.» |
| 19,5–22 | Santiago, Cristian y Jaime en trama |
| 22 | Golpe final: Golden Gate y San Francisco en color, «December 10 · San Francisco» |
| 24,6–29 | Cierre: símbolo en partículas, título, fecha, sede, «RSVP at the link», placa del Consulado; funde a negro y empalma con el inicio |

## El coro

Primero se intentó con voces reales: 148 videos de YouTube con filtro Creative Commons (CAF, BID, LatAm Startups,
Global Startups…). YouTube bloqueó la descarga desde este equipo («Sign in to confirm you're not a bot») y no se saltó
ese control. Se construyó con 18 voces de ElevenLabs (`coro_el.py`): 8 en español con acento colombiano o
latinoamericano y 10 en inglés (EE. UU., Reino Unido, Australia). Cada voz dice una frase corta y se recorta solo la
palabra con los tiempos por carácter. «LATAM» se escribe «Latam» para que no lo lean como sigla.
`buscar.py` queda listo por si se retoman voces reales CC BY (transcribe con Whisper y recorta cada mención).

## Salidas

`out/<en|es>/latam-9x16.mp4` (Reels, Stories) y `latam-4x5.mp4` (feed, recorte central). Copias limpias en el Escritorio.
