# Reel «El punto» · INPLUX

Adaptación del patrón del reel «28 years of design» de @tohidgolkar (190 mil me gusta y 47 mil envíos al 2-dic-2026).
Se copia la estructura y el ritmo, no sus piezas: el punto rojo es aquí el punto teal y el retrato en trama es la galería de bustos romanos, que ya es el sello de la cuenta.
La disección completa está en `ANALISIS.md`.

- 31,2 s · 1080×1920 · 30 fps · 120 BPM (un tiempo = 0,5 s). Sin voz: se entiende sin sonido.
- `punto.html` dibuja cada cuadro con `render(t)`. Para verlo en vivo, servir la carpeta y abrir `punto.html?preview`.
- `node render.mjs video` → `out/punto_mudo.mp4` (≈45 s) · `node render.mjs cuadros 1.9,26.5` → PNG sueltos.
- `node musica.mjs` → `out/musica.wav` (sintetizada aquí, sin muestras de terceros).

## Escenas

| Tiempo | Escena | El punto |
|---|---|---|
| 0–2,5 | «5.447 documentos · leídos para responder una pregunta» | Flota, cae y es el separador de miles; late con el pulso |
| 2,5–5,0 | «Hola, somos INPLUX.» | Punto tras «Hola»; salta y cierra «INPLUX.» (deja una coma de tinta) |
| 5,0–7,0 | «Construımos buscadores» y sube a la esquina | Tilde de la i de «Construimos» |
| 7,0–10,3 | 2.660 laudos arbitrales · 2.787 providencias del Consejo de Estado · 1985–2026 · 5.447 en un solo buscador (laudos.co) | Separador de miles que no se mueve mientras ruedan los dígitos; recorre la línea de tiempo |
| 10,3–10,9 | El punto es un interruptor y apaga la luz: el negro se abre desde la perilla | Perilla |
| 10,9–14,3 | «asistentes»: panel de Tribai. Pregunta por el art. 383 ET → Vigente · 88 % Alta · 7/7 coincidencias · 4 fuentes verificadas | Cursor que escribe; luego indicador de «Vigente» |
| 14,3–20,0 | «productos»: Tribai, Gobia, Porkia, con su sector y dominio | Tilde de la última i de cada nombre (en Gobia emite anillos de ubicación) |
| 20,0–23,2 | El punto se duplica: 1, 2, 4, 16, 64, 256, 1.024, 5.447 documentos | Uno teal entre todos |
| 23,2–27,5 | Onda por el campo de puntos; los puntos forman la galería de bustos en trama. «5.447 documentos. La siguiente pregunta es la suya.» | Punto final de «suya» |
| 27,5–31,2 | INPLUX · Buscadores · Asistentes · Productos · inplux.co | El punto de «inplux.co» |

## Fuentes de las cifras
`src/content/work.ts` (verificadas el 11-ago-2026 contra laudos.co y tribai.co): Laudos 5.447 = 2.660 laudos + 2.787 Consejo de Estado, cobertura 1985–2026; Tribai: panel publicado «Art. 383 ET · Vigente / Confianza 88 % · Alta / Cálculo 7/7 coincidencias / 4 fuentes verificadas».

## Por decidir antes de publicar
- Laudos es de INPLUX con REDEK: el texto de la publicación lo dice; Cristian decide si también va en pantalla.
- El panel de Tribai es el que publica el sitio, no una consulta corrida hoy. Si se quiere «prueba en vivo», cambiar por una consulta real con fecha.
- Volver a verificar las cifras en laudos.co el día que se publique.
- Música: la sintetizada no la ha oído nadie (Claude no oye). Alternativa: subir la versión muda y poner audio de la biblioteca de Instagram a 120 BPM.
