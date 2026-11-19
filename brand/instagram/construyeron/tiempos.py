"""Guion y tiempos compartidos por pelicula.py y montar.py."""
# clave: (voz y subtítulo en inglés, voz y subtítulo en español)
GUION = {
    "nadie": ("Nobody was watching.", "Nadie estaba mirando."),
    "fondos": ("Not the funds.", "Ni los fondos."),
    "titulares": ("Not the headlines.", "Ni los titulares."),
    "construyeron": ("They built anyway.", "Construyeron de todos modos."),
    "medico": ("For the doctor with five hundred patients.", "Para quien atiende a quinientos pacientes."),
    "juzgado": ("For the court with twice the cases it can close.", "Para el juzgado que carga el doble de lo que resuelve."),
    "alcaldia": ("For the town hall no one had mapped.", "Para la alcaldía que nadie había puesto en el mapa."),
    "arte": ("That is the state of the art.", "Ese es el estado del arte."),
    "fecha": ("December tenth.", "10 de diciembre."),
    "ciudad": ("San Francisco.", "San Francisco."),
    "ven": ("Come meet the people building it.", "Ven a conocer a quienes lo construyen."),
}
# dónde entra cada frase (segundos de película), según el idioma de la voz: las frases en español son más largas
ENTRA = {
    "en": {"nadie": 1.2, "fondos": 3.7, "titulares": 6.6, "construyeron": 8.65, "medico": 15.15, "juzgado": 18.15, "alcaldia": 21.65,
           "arte": 27.0, "fecha": 30.3, "ciudad": 32.2, "ven": 34.2},
    "es": {"nadie": 1.1, "fondos": 3.7, "titulares": 6.15, "construyeron": 7.85, "medico": 15.1, "juzgado": 18.1, "alcaldia": 21.6,
           "arte": 27.0, "fecha": 30.2, "ciudad": 32.15, "ven": 34.2},
}
# el título a pantalla completa: (palabras, segundos después de que entra la frase)
TITULO = {"en": [("They", 0.0), ("built", 0.33), ("anyway.", 0.62)], "es": [("Construyeron", 0.0), ("de todos modos.", 0.95)]}
ROTULOS = {
    "en": dict(inversion="OF GLOBAL AI INVESTMENT", pct="{:.1f}%", medico="2.0 DOCTORS / 1,000 PEOPLE", juzgado="CASELOAD 1.98×", mapa="UNMAPPED"),
    "es": dict(inversion="DE LA INVERSIÓN MUNDIAL EN IA", pct="{:.1f} %", medico="2,0 MÉDICOS / 1.000 HABITANTES", juzgado="CARGA 1,98×", mapa="SIN MAPA"),
}
