# «Mañana / Amanhã» · pieza de forma constante

Estilo: **forma constante** (corte por coincidencia de forma). Una sola figura, la virgulilla `~`, queda en el mismo
lugar del cuadro mientras cambian el tema y la escala. Sin voz; música a 120 BPM (un golpe = 0,5 s). Duración 20,0 s.

## Planos

| Golpes | 16:9 | 9:16 |
|---|---|---|
| 3 | Una onda de tinta se traza sobre papel | igual |
| 2 c/u | carretera en selva · cresta de duna · filo nevado · orilla | río de selva · duna · carretera · orilla |
| 1 c/u | empedrado de ondas · serpiente en la arena | igual |
| 2 | pantalla de píxeles con la onda | igual |
| 2 c/u | río de luces de una ciudad · fibra óptica | igual |
| 2 | la onda sola, en tinta | igual |
| 4 | la onda se encoge y cae: **manana → mañana** | igual |
| 3 | una segunda onda cae: **amanha → amanhã** | igual |
| 3 | debajo, en gris: **tomorrow** | igual |
| 9 | The State of the Art of AI in LATAM · San Francisco · 10 de diciembre de 2026 · Consulado de Colombia · 7:00 p. m. · INPLUX (+ logo del Consulado) | igual |

En vertical la onda va de pie y gira 90° al posarse sobre la letra.

## Cómo se hizo

- `onda.py`: define la onda canónica y alinea cada foto a ella (semejanza por puntos + ajuste fino por columnas).
  `planos.json` guarda la toma y los puntos de cada plano. `python3 onda.py alinear && python3 onda.py hoja`.
- `escena.html`: escena determinista (`window.seek(t)`), `?f=16x9|9x16`, `&logo=0`, `&guia=1` (onda roja).
- `montar.py`: `hoja`, `todo [sinlogo] [limpio]`. Mezcla a −14 LUFS y sin metadatos.
- Imágenes: Midjourney, fotos fijas; ningún lugar rotulado ni identificado como sitio real.

## Cambios frente al plan

- Sin clips de Midjourney Video: panean la cámara y rompen el calce de la onda. Fotos fijas con acercamiento lento.
- La «curva de aprendizaje» se volvió una pantalla de píxeles con la onda; sin osciloscopio ni hamaca.
- 20 s en vez de 22.
