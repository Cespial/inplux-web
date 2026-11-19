# «They built anyway» · película de 44 s para The State of the Art of AI in LATAM

Referentes: *Behind the Scenes — For digital builders* (Chris Mansour) y el spot de *Blackbox AI* (Roy Rayfer).
De ellos se toma el oficio: manifiesto en voz en off, archivo real, corte al golpe, tratamientos gráficos y diseño de
sonido. No se usa ninguna imagen suya, ni famosos, ni material con derechos.

## Versiones

| Carpeta | Voz | Subtítulos y rótulos |
|---|---|---|
| `voz-es/` | Español («Masculina profunda») | Español |
| `voz-en-sub-es/` | Inglés («Brian») | Subtítulos en español; rótulos y título grande en inglés |
| `voz-en/` | Inglés («Brian») | Inglés |

## Voz en off

| Inglés | Español |
|---|---|
| Nobody was watching. | Nadie estaba mirando. |
| Not the funds. | Ni los fondos. |
| Not the headlines. | Ni los titulares. |
| They built anyway. | Construyeron de todos modos. |
| For the doctor with five hundred patients. | Para quien atiende a quinientos pacientes. |
| For the court with twice the cases it can close. | Para el juzgado que carga el doble de lo que resuelve. |
| For the town hall no one had mapped. | Para la alcaldía que nadie había puesto en el mapa. |
| That is the state of the art. | Ese es el estado del arte. |
| December tenth. San Francisco. | Diez de diciembre. San Francisco. |
| Come meet the people building it. | Ven a conocer a quienes lo construyen. |

Los tiempos de entrada de cada frase están en `tiempos.py` (las frases en español son más largas y entran un poco antes).
Quedó grabada y sin usar una frase más («So we mapped it.» / «Así que la pusimos en el mapa.»), pensada para el plano de Gobia.

## Estructura (120 BPM; la caída de la música cae en 10,0 s y el golpe final en 38,0 s)

| s | Acto | Imagen |
|---|---|---|
| 0–3,5 | Frío | La Tierra de noche con Sudamérica encendida (NASA) |
| 3,5–10 | Nadie miraba | Pantalla de bolsa con el «1.1%», sala de juntas vacía, rotativas, oficina de noche; la imagen se va a negro y entra el título a pantalla completa, palabra por palabra: «They built anyway.» / «Construyeron de todos modos.» |
| 10–15 | Construyeron | Ráfaga de 24 planos: 16 de un cuarto de segundo y, en el último segundo, 8 de un octavo. Manos, soldadura, código, chispas, servidores, Medellín, Bogotá, Ciudad de México, un mercado. Cada plano entra con un golpe de acercamiento; la imagen se sacude en la caída |
| 15–24,5 | Para quién | Estetoscopio y pasillo de hospital · torre de expedientes, fichas y archivo · plaza de Villa de Leyva y plaza desde el aire |
| 24,5–30 | El trabajo | Pantallas reales de Gobia, Kelsen y Tribai en macro oscuro; las tres como tarjetas |
| 30–34 | Invitación | Golden Gate y San Francisco, en color por primera vez |
| 34–38 | Quiénes | Santiago Jiménez (Investigador, EAFIT), Cristian Espinal (CTO, INPLUX) y Jaime Cano (CEO, INPLUX), en retrato de trama de puntos; cada uno entra con un golpe. En vertical, uno por uno a pantalla completa y luego los tres |
| 38–44 | Cierre | Partículas que forman el símbolo de INPLUX; título, fecha, sede y registro |

## Cómo se hizo (todo con código; sin After Effects)

- `voz_el.py` → una toma por voz con tiempos; `montar.py` coloca cada frase.
- `archivo.py` + `clips.txt` → clips de Pexels normalizados a 1080p. `grabar_productos.py` → pantallas reales a doble densidad.
- `motor.py` → blanco y negro, umbral, trama de puntos, ASCII, recuadros con seguimiento, globo, pantallas en perspectiva, partículas.
- `tiempos.py` → guion, entradas de la voz, título y rótulos por idioma.
- `pelicula.py en|es` → la lista de corte (`CORTE`, `RAFAGA`) y el render de la película con los rótulos de ese idioma.
- `montar.py` → mezcla (la música baja bajo la voz; efectos por corte), subtítulos y cierre por formato e idioma.
- Regla: ninguna toma real se deforma; solo cambia de tono, de trama o de escala pareja.

## Pendientes antes de publicar

- Foto de Santiago en alta: la actual mide 200 px; la trama la disimula, pero con una de 800 px o más quedaría igual de nítido que los otros dos.

- Enlace de registro («Regístrate en el enlace»).
- Visto bueno del Consulado a su logo (hay versión sin logo) y a pautar con su nombre.
- Oírlo: la voz, la música y los efectos se revisaron con medidas, no de oído.
