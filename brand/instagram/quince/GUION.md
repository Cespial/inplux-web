# «15x» · reel de The State of the Art of AI in LATAM (v8)

## Voz v8 (23-nov): Carlos colombiano, eleven_v4, guion hablado

La pantalla no cambia; la voz dice el guion en tono de conversación:

> ¿Sabías que América Latina compra quince veces más IA de la que financia? La demanda ya está... y las oportunidades también.
> En las pymes, en salud, en el agro, en finanzas, en justicia. Y el mayor comprador de la región, el gobierno, ya está preparando su estrategia de IA.
> ¿Estás en la Bahía? Ven y mira cómo va la inteligencia artificial en América Latina.
> Te vamos a contar las oportunidades que estamos viendo desde adentro, construyéndola.
> Nos vemos el jueves diez de diciembre, en el Consulado de Colombia en San Francisco. ¡Regístrate en el enlace de la bio!

Por qué: con eleven_multilingual_v2 la entonación variaba ~2,8 semitonos (sonaba plana, «robotizada»); con eleven_v4 varía ~5.
La música pasa a 112 BPM con pulso (antes: cama oscura a 100 BPM). Subir el tono por proceso (v6) sonó robótico: descartado.

---

# Guion escrito (v4)

Rehecho a partir de `INPLUX_15x_reel_v2_ES.mp4` (texto animado sobre negro, 17 s, sin voz). 1080 × 1920, 30 cuadros por segundo.
Video real de fondo (a pantalla completa, tenue, en duotono tinta → teal), voz en off y texto que entra con cada palabra.
Los tiempos los fija la voz (`voz.py` → `tiempos_es.json`).

Para quién: latinos en San Francisco y la Bahía a quienes les importa la IA. Qué se llevan: ver de primera mano cómo va la IA
en América Latina y dónde están las oportunidades, contadas por quienes la construyen allá.

| Escena | En pantalla | Voz («Masculina profunda») | Fondo |
|---|---|---|---|
| 1 · gancho | América Latina compra · **15x** · veces más IA de la que financia. · Fuente: ILIA 2026 (CENIA–CEPAL) | América Latina compra quince veces más IA de la que financia. | Medellín desde el aire |
| 2 · giro | La demanda ya está. · **Las oportunidades también.** | La demanda ya está. Las oportunidades también. | Bogotá, Ciudad de México, Medellín (tres cortes) |
| 3 · oportunidades | Una por pantalla, con su dato: Pymes (solo el 6,8 % de las empresas pequeñas usa IA) · Salud (2 médicos por cada 1.000 habitantes) · Agro (el 78 % de las agtech está en un solo país) · Finanzas (3 de cada 10 adultos no tienen cuenta) · Justicia (los juzgados cargan casi el doble de lo que resuelven) | Pymes. Salud. Agro. Finanzas. Justicia. | Un plano por sector |
| 4 · gobierno | El mayor comprador de la región: **el gobierno.** · El 85 % de los países ya tiene o prepara su estrategia de IA. · Compras públicas: 6,6 % del PIB de la región (OCDE) | Y el mayor comprador de la región, el gobierno, ya prepara su estrategia de inteligencia artificial. | Plaza de pueblo; Villa de Leyva |
| 5 · invitación | **¿Estás en la Bahía?** · Ven a ver cómo va la IA en América Latina. | ¿Estás en la Bahía? Ven a ver cómo va la inteligencia artificial en América Latina. | San Francisco desde el aire |
| 6 · quiénes | Las oportunidades que vemos quienes la construimos. · Santiago Jiménez (Investigador, EAFIT) · Cristian Espinal (CTO, INPLUX) · Jaime Cano (CEO, INPLUX) | Te mostramos las oportunidades que vemos quienes la construimos. | Código en pantalla; sala con micrófonos |
| 7 · cierre | The State of the Art of AI in LATAM · Jueves 10 de diciembre · 7:00 pm PT · Charla y panel · Consulado General de Colombia en San Francisco · 111 Pine Street, Suite 1400 · Cupos limitados · Regístrate en el enlace de la bio | Jueves diez de diciembre. Consulado de Colombia en San Francisco. Regístrate en el enlace de la bio. | Golden Gate desde el aire |

## Cómo se matizó lo del gobierno

No se afirma que el gobierno sea el mayor comprador **de IA**. Se dicen dos cosas que la fuente sí respalda y se deja que el público las una:
el Estado es el mayor comprador de la región (compras públicas = 6,6 % del PIB, OCDE) y el 85 % de los países ya tiene o prepara
su estrategia nacional de IA (ILIA 2026). Otras formas de decirlo, si se quiere cambiar:

- «El comprador más grande de la región, el gobierno, apenas empieza a comprar IA.» (más fuerte; «apenas empieza» es lectura propia)
- «La mayor oportunidad puede estar en el comprador más grande: el gobierno.» (más prudente)

## Cambios frente a la v3

- Narrativa de oportunidades: cada sector es una pantalla con su dato; antes era una lista.
- Escenas nuevas: el giro («La demanda ya está. Las oportunidades también.»), la invitación a la Bahía y «quienes la construimos».
- Más ritmo: 15 planos de fondo (antes 9), entradas de golpe, acercamiento más rápido en los planos cortos.
- Redacción propia (por confirmar): «La demanda ya está. Las oportunidades también.», «¿Estás en la Bahía? Ven a ver cómo va la IA en América Latina.»
  y «Las oportunidades que vemos quienes la construimos.»

## Cómo se arma

    python3 fondos.py            # baja los originales (4K cuando existe) y deja la copia vertical
    python3 voz.py es [a|b]      # tomas de voz y tiempos (la toma elegida queda en tiempos_es.json)
    python3 audio.py es          # mezcla: voz + cama musical + efectos, a −14 LUFS
    python3 montar.py hoja es    # hoja de planos con la guía de zonas seguras
    python3 montar.py video es   # out/15x_es.mp4

El inglés ya tiene textos en `escena.html`; falta su guion de voz en `voz.py` (`FRASES["en"]`).
