# «15×» · video de presentación de The State of the Art of AI in LATAM

Estilo **forma constante**: la misma onda `~` de «Mañana / Amanhã» queda en el mismo lugar del cuadro mientras cambian
las imágenes. Aquí la onda significa algo: la cresta es lo que América Latina compra de IA; el valle, lo que recibe de
inversión. Sin voz. 29,5 s, 120 BPM (un golpe = 0,5 s). Dos formatos (16:9, 9:16) y dos idiomas (inglés, español).

## Línea de tiempo

| s | Plano | Texto (EN · ES) |
|---|---|---|
| 0,0 | La onda se traza en tinta | — |
| 2,0 | Carretera, nevado, empedrado, ciudad (16:9) · río, duna, empedrado, ciudad (9:16) | Latin America · América Latina |
| 4,0 | La onda en tinta, con rótulos | **15×** · more than 15% of the world’s paid AI app market / about 1% of global private AI investment · Latin America buys 15× more AI than it funds. |
| 7,5 | Toldos de un mercado | Small business · 6.8% of small firms use AI. |
| 9,0 | Estetoscopio | Health · 2.0 doctors per 1,000 people. OECD average: 3.5. |
| 10,5 | Camino en un cultivo | Agriculture · 78% of the region’s agtechs are in one country: Brazil. |
| 12,0 | Cinta de papel | Finance · 3 in 10 adults still have no financial account. |
| 13,5 | Cordón sobre expedientes | Justice · ≈ 2× · Courts carry twice the cases they resolve in a year. |
| 15,0 | Avenida arbolada | Government · 17.4% of all government spending is public procurement. |
| 16,5 | Papel, la onda al fondo | On December 10, the people building and studying it tell it first-hand. · Santiago Jiménez, Researcher, EAFIT · Cristian Espinal, CTO, INPLUX · Jaime Cano, CEO, INPLUX |
| 20,5 | Niebla sobre la bahía con el puente | December 10, 2026 · San Francisco |
| 22,5 | La onda se posa como adorno sobre el título | The State of the Art of AI in LATAM · Thursday, December 10, 2026 · 7:00 PM · Consulate General of Colombia in San Francisco · 111 Pine St, Suite 1400 · Register at the link |

## Cifras y fuentes (las mismas del carrusel; detalle en `../soon-sf/FUENTES.md` y `../sota-latam/CARRUSEL.md`)

| Cifra | Fuente |
|---|---|
| 15× · más del 15 % del mercado mundial de apps de IA de pago · cerca del 1 % de la inversión privada mundial | ILIA 2026 (CENIA–CEPAL), p. 66, Recuadro 2 |
| 6,8 % de las empresas pequeñas usa IA | ILIA 2026, p. 112 |
| 2,0 médicos por 1.000 habitantes; OCDE 3,5 | OCDE, Health at a Glance: LAC 2023, cap. 8 |
| 78 % de las agtechs en Brasil | Radar Agtech LAC 2026 (nota del IICA, 23-jun-2026) |
| 3 de 10 adultos sin cuenta | Banco Mundial, Global Findex 2025 (69,7 % con cuenta) |
| ≈ 2× en juzgados | CEJA, Índice de Congestión Judicial 2025 (tasa 1,98; en la charla decir «casi dos») |
| 17,4 % del gasto público son compras públicas | OCDE, Government at a Glance: LAC 2024, sección 7.1 (datos de 2021) |

La onda del gancho es una figura, no una gráfica a escala: por eso lleva rótulos y no ejes.

## Cómo se hizo

- `alinear.py` + `planos.json`: alinean cada foto a la onda canónica de `../onda/onda.py`. Novedades en `onda.py`:
  rastreo por color (`canal`: rojo/verde), franja clara (`bandaclara`), tramos que no se deforman (`rigido`) y giro
  forzado de la fuente (`girar`). Las tomas cenitales sirven para los dos formatos (`acostada`).
- `escena.html?f=16x9|9x16&l=en|es[&logo=0][&guia=1]`: escena determinista.
- `montar.py todo [formato] [idioma] [sinlogo] [limpio]` → `out/<idioma>/presentacion-<formato>.mp4`.
- Música: ElevenLabs (`audio_el.py`). La pista no respetó los tiempos pedidos; `montar.py` la reordena (`CORTES`),
  estira las colas y pone debajo de los nombres el pulso suave de la propia pista.
- Imágenes: Midjourney, fotos fijas con acercamiento lento. Son ilustrativas: ningún lugar de América Latina está
  rotulado como sitio real. El plano «San Francisco» (puente en la niebla) también es generado.

## Cambios frente al plan

- 29,5 s (59 golpes) en vez de 30: el gancho dura 7 golpes para que los sectores entren con la subida de la música.
- El plano de San Francisco es niebla con el puente (en vertical, un río de niebla que cruza el puente).
- Finanzas dice «no financial account» (redacción del carrusel), no «bank account».

## Pendientes antes de publicar

- Enlace de registro: el cierre dice «Register at the link / Regístrate en el enlace».
- Visto bueno del Consulado a su logo (hay versión sin logo) y a pautar con su nombre.
- Confirmar la frase «the people building and studying it tell it first-hand» (redacción propia a partir del texto de publicación).
