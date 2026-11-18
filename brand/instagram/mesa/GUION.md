# «Hay un puesto en la mesa» · video de presentación de The State of the Art of AI in LATAM

Reemplaza a «15×» (`../presentacion/`), que Cristian descartó porque las imágenes quedaron deformadas.

## La regla

**Nada se deforma.** La forma constante es un círculo, centrado y del mismo tamaño en todos los planos, siempre visto
desde arriba. Cada imagen solo se mueve, se escala de forma pareja o se gira (son tomas cenitales: no tienen «arriba»).
Si un plano no trae un círculo de verdad o no cubre el cuadro, se descarta. No hay texto ni cifras sobre las imágenes.

Así lo hacen los referentes (lanzamientos de Fable 5.2, Sonnet 5.5 y Haiku 5.5): la forma ya existe en cada imagen,
una sola familia de imágenes con sentido, vida dentro del plano y el nombre solo al final.

## Línea de tiempo (24 s, 120 BPM)

| s | Plano | Origen |
|---|---|---|
| 0,0 | Taza de café | video real · Pexels 7744417 |
| 2,0 | Arepa en el budare | Midjourney |
| 3,0 | Mate | Midjourney |
| 4,0 | Manos en el torno de alfarero | video real · Pexels 5633941 |
| 5,0 | Sombrero vueltiao | Midjourney |
| 6,0 | Tocadiscos | video real · Pexels 6620640 |
| 7,0 | Círculo central de una cancha de tierra, con jugadores | video real · Pexels 37541116 |
| 8,0 | Círculo central de una cancha de césped | video real · Pexels 17721497 |
| 8,5 | Glorieta | video real · Pexels 31855544 |
| 9,5 | Fuente de una plaza | video real · Pexels 7775229 |
| 10,0 | Oblea de chips | Midjourney |
| 10,5 | Lente | Midjourney |
| 11,0 | Luna llena | video real · Pexels 36489318 |
| 12,0 | Mesa redonda de noche, con gente y velas | video real · Pexels 29420599 |
| 14,5 | Mesa redonda con un puesto libre | Midjourney |
| 16,0 | Círculo en tinta sobre papel: «Hay un puesto para ti.» / «There’s a seat for you.» | tarjeta |
| 18,5 | El círculo se encoge a un anillo sobre el título: The State of the Art of AI in LATAM · jueves 10 de diciembre de 2026 · 7:00 p. m. · Consulado General de Colombia en San Francisco · 111 Pine St, Suite 1400 · Regístrate en el enlace | tarjeta |

Las tomas de Pexels se usan bajo la licencia de Pexels (uso libre, sin atribución obligatoria): https://www.pexels.com/license/ ·
cada clip está en `https://www.pexels.com/video/<id>/`. Los originales quedan en `archivo/` (fuera del repositorio).
Ninguna imagen está rotulada como un lugar concreto; no se afirma dónde fueron grabadas.

## Cómo se hizo

- `circulo.py`: mide el círculo de cada clip (ajuste al borde circular; seguimiento cuadro a cuadro si la cámara se
  mueve) y lo lleva al círculo del formato con una semejanza. `planos.json` guarda archivo, tramo y círculo de cada plano.
  `python3 circulo.py hoja` dibuja el círculo guía sobre cada plano.
- `tarjetas.html`: la frase y el cierre. `montar.py todo [formato] [en|es] [sinlogo]`.
- Música: ElevenLabs (`audio_el.py`, candidata b), con el silencio inicial fuera y la cola del golpe final estirada.

## Pendientes antes de publicar

- Enlace de registro («Regístrate en el enlace»).
- Visto bueno del Consulado a su logo (hay versión sin logo) y a pautar con su nombre.
