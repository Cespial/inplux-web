# «They built anyway» · película de 40 s para The State of the Art of AI in LATAM

Referentes: *Behind the Scenes — For digital builders* (Chris Mansour) y el spot de *Blackbox AI* (Roy Rayfer).
De ellos se toma el oficio: manifiesto en voz en off, archivo real, corte al golpe, tratamientos gráficos y diseño de
sonido. No se usa ninguna imagen suya, ni famosos, ni material con derechos.

## Voz en off (inglés) y subtítulos

| s | Voz | Subtítulo en español |
|---|---|---|
| 1,2 | Nobody was watching. | Nadie estaba mirando. |
| 3,7 | Not the funds. | Ni los fondos. |
| 6,6 | Not the headlines. | Ni los titulares. |
| 8,7 | They built anyway. | Construyeron de todos modos. |
| 15,2 | For the doctor with five hundred patients. | Para quien atiende a quinientos pacientes. |
| 18,2 | For the court with twice the cases it can close. | Para el juzgado con el doble de casos de los que puede cerrar. |
| 21,7 | For the town hall no one had mapped. | Para la alcaldía que nadie había puesto en el mapa. |
| 27,0 | That is the state of the art. | Ese es el estado del arte. |
| 30,3 | December tenth. San Francisco. | 10 de diciembre. San Francisco. |
| 33,3 | Come meet the people building it. | Ven a conocer a quienes lo construyen. |

## Estructura (120 BPM; la caída de la música cae en 10,0 s y el golpe final en 34,0 s)

| s | Acto | Imagen |
|---|---|---|
| 0–3,5 | Frío | La Tierra de noche con Sudamérica encendida (NASA) |
| 3,5–10 | Nadie miraba | Pantalla de bolsa con el «1.1%», sala de juntas vacía, rotativas, oficina de noche, negro |
| 10–15 | Construyeron | Ráfaga de 20 planos de 0,25 s: manos, soldadura, código, chispas, servidores, Medellín, Bogotá, Ciudad de México, un mercado |
| 15–24,5 | Para quién | Estetoscopio y pasillo de hospital · torre de expedientes, fichas y archivo · plaza de Villa de Leyva y plaza desde el aire |
| 24,5–30 | El trabajo | Pantallas reales de Gobia, Kelsen y Tribai en macro oscuro; las tres como tarjetas |
| 30–34 | Invitación | Golden Gate y San Francisco, en color por primera vez |
| 34–40 | Cierre | Partículas que forman el símbolo de INPLUX; título, fecha, sede y registro |

## Cómo se hizo (todo con código; sin After Effects)

- `voz_el.py` → una toma por voz con tiempos; `montar.py` coloca cada frase.
- `archivo.py` + `clips.txt` → clips de Pexels normalizados a 1080p. `grabar_productos.py` → pantallas reales a doble densidad.
- `motor.py` → blanco y negro, umbral, trama de puntos, ASCII, recuadros con seguimiento, globo, pantallas en perspectiva, partículas.
- `pelicula.py` → la lista de corte (`CORTE`, `RAFAGA`) y el render de la película sin texto.
- `montar.py` → mezcla (la música baja bajo la voz; efectos por corte), subtítulos y cierre por formato e idioma.
- Regla: ninguna toma real se deforma; solo cambia de tono, de trama o de escala pareja.

## Pendientes antes de publicar

- Enlace de registro («Regístrate en el enlace»).
- Visto bueno del Consulado a su logo (hay versión sin logo) y a pautar con su nombre.
- Oírlo: la voz, la música y los efectos se revisaron con medidas, no de oído.
