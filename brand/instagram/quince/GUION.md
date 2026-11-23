# «15x» · reel de The State of the Art of AI in LATAM (v3)

Rehecho a partir de `INPLUX_15x_reel_v2_ES.mp4` (texto animado sobre negro, 17 s, sin voz). La v3 conserva el diseño y el orden,
pone video real de fondo (a pantalla completa, tenue, en duotono tinta → teal), suma voz en off y la escena de ponentes.
1080 × 1920, 30 cuadros por segundo. Los tiempos los fija la voz (`voz.py` → `tiempos_es.json`).

| Escena | En pantalla | Voz («Masculina profunda») | Fondo |
|---|---|---|---|
| 1 · gancho | América Latina compra · **15x** · veces más IA de la que financia. · Fuente: ILIA 2026 (CENIA–CEPAL) | América Latina compra quince veces más IA de la que financia. | Medellín desde el aire |
| 2 · quién | ¿Quién la está comprando? · Pymes · Salud · Agro · Finanzas · Justicia | ¿Quién la está comprando? Pymes. Salud. Agro. Finanzas. Justicia. | Un plano por palabra: mercado, pasillo de hospital, cultivo, pantalla de mercado, carpetas |
| 3 · gobierno | El mayor comprador de la región: **el gobierno.** | Y el mayor comprador de la región: el gobierno. | Plaza de pueblo desde el aire |
| 4 · ponentes | Lo conversan: Santiago Jiménez (Investigador, EAFIT) · Cristian Espinal (CTO, INPLUX) · Jaime Cano (CEO, INPLUX) | Lo conversan Santiago Jiménez, Cristian Espinal y Jaime Cano. | Sala con micrófonos |
| 5 · cierre | The State of the Art of AI in LATAM · Jueves 10 de diciembre · 7:00 pm PT · Charla y panel · Consulado General de Colombia en San Francisco · 111 Pine Street, Suite 1400 · Cupos limitados · Regístrate en el enlace de la bio | Jueves diez de diciembre. Consulado de Colombia en San Francisco. Regístrate en el enlace de la bio. | Golden Gate desde el aire |

## Cambios frente a la v2

- «El mayor comprador **de IA** de la región» pasó a «El mayor comprador de la región»: la fuente (OCDE) habla de compras públicas en general, no de IA.
- Todo el contenido queda entre y = 236 y y = 1.460 (lo demás lo tapa la interfaz de Instagram).
- Se añadió la fuente del dato en la primera escena y la escena de ponentes (solo nombre y cargo).
- La línea de voz de los ponentes es redacción propia; el resto es el texto del reel.

## Cómo se arma

    python3 fondos.py            # baja los originales (4K cuando existe) y deja la copia vertical
    python3 voz.py es [a|b]      # tomas de voz y tiempos (la toma elegida queda en tiempos_es.json)
    python3 audio.py es          # mezcla: voz + cama musical + efectos, a −14 LUFS
    python3 montar.py hoja es    # hoja de planos con la guía de zonas seguras
    python3 montar.py video es   # out/15x_es.mp4

El inglés ya tiene textos en `escena.html`; falta su guion de voz en `voz.py` (`FRASES["en"]`).
