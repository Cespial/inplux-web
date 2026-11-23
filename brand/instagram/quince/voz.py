"""Voz en off del reel «15x» (ElevenLabs, eleven_multilingual_v2) y tiempos del montaje.

    python3 voz.py es juan   # genera la toma «juan» → audio/voz_es_juan_<hash>.mp3 + .json y escribe tiempos_es.json  (caché por hash)
    python3 voz.py es        # genera todas las tomas y escribe tiempos_es.json con la toma por defecto (ELEGIDA)

Cada toma es una voz con sus ajustes. v3–v4 usaron «Masculina profunda» (tomas a y b); el 23-nov Cristian la encontró
demasiado gruesa (tono mediano medido: 70 Hz), y desde v5 se usan voces más claras (Juan ~146 Hz, Carlos latino ~148 Hz).

Una sola toma por lectura da una prosodia pareja. Cada frase se coloca tras una pausa corta (TOPE) y solo se añade silencio en los cambios de escena,
y de ahí salen los tiempos de entrada de cada texto (cues) que usan escena.html y montar.py.
"""
import base64, hashlib, json, shutil, subprocess, sys, urllib.request
from pathlib import Path

D = Path(__file__).parent; A = D / "audio"; A.mkdir(exist_ok=True)
PROFUNDA, JUAN, CARLOS = "mUi4Dcd9vce2s8KeASWs", "VvYiNBPylZtUh8Bf6u8l", "HS2CYGdwIZKfFA3zZ6Jp"
TOMAS = {"a": (PROFUNDA, dict(stability=0.42, similarity_boost=0.8, style=0.38, use_speaker_boost=True, speed=1.12)),   # v4: más intención
         "b": (PROFUNDA, dict(stability=0.6, similarity_boost=0.8, style=0.2, use_speaker_boost=True, speed=1.15)),     # v4: más sobria
         "juan": (JUAN, dict(stability=0.45, similarity_boost=0.8, style=0.32, use_speaker_boost=True, speed=1.08)),    # v5: joven, cercano
         "carlos": (CARLOS, dict(stability=0.5, similarity_boost=0.8, style=0.25, use_speaker_boost=True, speed=1.1))}  # v5: narrador sereno
TOMAS["carlosco"] = ("Y4HwpMNrBWN5dFKi5Lw8", dict(stability=0.45, similarity_boost=0.8, style=0.35, use_speaker_boost=True, speed=1.1))   # v7: grave natural (77 Hz) y más brillante
TOMAS["a+2"] = (*TOMAS["a"], 2)   # v6: la misma toma a, 2 semitonos más aguda (Cristian: «ligeramente menos gruesa»)
TOMAS["a+3"] = (*TOMAS["a"], 3)   # v6: 3 semitonos
TOMAS["carlos4"] = ("Y4HwpMNrBWN5dFKi5Lw8", dict(stability=0.35, similarity_boost=0.8, style=0.45, speed=1.05))   # v8: Carlos en eleven_v4, guion hablado
MODELO = {"carlos4": "eleven_v4"}   # las demás tomas: eleven_multilingual_v2 (entona plano: ~2,8 semitonos de variación vs ~5 en v4)
ELEGIDA = "carlos4"   # v6 (tono subido por proceso) sonó robótica: no usar a+2 / a+3
# (clave, texto, silencio que se AÑADE antes, además de la pausa natural de la lectura)
FRASES = {"es": [   # v8: guion hablado (más conversacional); pausas añadidas cortas, solo para alcanzar a leer cada sector
    ("gancho", "¿Sabías que América Latina compra quince veces más IA de la que financia?", 0.3),
    ("o1", "La demanda ya está...", 0.25), ("o2", "y las oportunidades también.", 0),
    ("w1", "En las pymes,", 0.25), ("w2", "en salud,", 0.4), ("w3", "en el agro,", 0.4), ("w4", "en finanzas,", 0.4), ("w5", "en justicia.", 0.4),
    ("gob1", "Y el mayor comprador de la región,", 0.45), ("gob2", "el gobierno,", 0), ("gob3", "ya está preparando su estrategia de IA.", 0),
    ("b1", "¿Estás en la Bahía?", 0.4), ("b2", "Ven y mira cómo va la inteligencia artificial en América Latina.", 0),
    ("pon", "Te vamos a contar las oportunidades que estamos viendo desde adentro, construyéndola.", 0.15),
    ("fecha", "Nos vemos el jueves diez de diciembre,", 0.4),
    ("sede", "en el Consulado de Colombia en San Francisco.", 0),
    ("cta", "¡Regístrate en el enlace de la bio!", 0.05)],
  "es_escrito": [   # v3–v7: guion escrito
    ("gancho", "América Latina compra quince veces más IA de la que financia.", 0.45),
    ("o1", "La demanda ya está.", 0.4), ("o2", "Las oportunidades también.", 0.05),
    ("w1", "Pymes.", 0.35), ("w2", "Salud.", 0.55), ("w3", "Agro.", 0.55), ("w4", "Finanzas.", 0.55), ("w5", "Justicia.", 0.55),
    ("gob1", "Y el mayor comprador de la región,", 0.75), ("gob2", "el gobierno,", 0), ("gob3", "ya prepara su estrategia de inteligencia artificial.", 0.1),
    ("b1", "¿Estás en la Bahía?", 0.5), ("b2", "Ven a ver cómo va la inteligencia artificial en América Latina.", 0.05),
    ("pon", "Te mostramos las oportunidades que vemos quienes la construimos.", 0.35),
    ("fecha", "Jueves diez de diciembre.", 0.9),
    ("sede", "Consulado de Colombia en San Francisco.", 0),
    ("cta", "Regístrate en el enlace de la bio.", 0.1)]}
PALABRAS = {"es": dict(quince="quince", veces="veces"), "es_escrito": dict(quince="quince", veces="veces")}
TOPE = 0.4                          # la pausa natural entre frases no pasa de esto (lo demás es silencio que se recorta)
COLA = 1.8                          # el cierre se queda quieto este tiempo después de la última palabra


def texto(lang): return " ".join(f[1] for f in FRASES[lang])


def decir(lang, toma):
    voz, aj, *tono = TOMAS[toma]; t = texto(lang); m = MODELO.get(toma, "eleven_multilingual_v2")
    h = hashlib.md5((f"{t}|{voz}|{aj}" + ("" if m == "eleven_multilingual_v2" else f"|{m}")).encode()).hexdigest()[:8]
    if tono:                          # sube el tono N semitonos sin cambiar la velocidad: los tiempos de la toma base siguen valiendo
        base = toma.split("+")[0]; bm, bj = decir(lang, base); r = 2 ** (tono[0] / 12)
        mp3, js = A / f"voz_{lang}_{base}_{h}_t{tono[0]}.mp3", A / f"voz_{lang}_{base}_{h}_t{tono[0]}.json"
        if not mp3.exists():
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", bm, "-af", f"asetrate=44100*{r},aresample=44100,atempo={1/r}", "-b:a", "192k", mp3], check=True)
            shutil.copy(bj, js)
        return mp3, js
    mp3, js = A / f"voz_{lang}_{toma}_{h}.mp3", A / f"voz_{lang}_{toma}_{h}.json"
    if mp3.exists() and js.exists(): return mp3, js
    key = [l.split("=", 1)[1].strip() for l in (Path.home() / ".config/inplux/elevenlabs.env").read_text().splitlines() if l.startswith("ELEVENLABS_API_KEY=")][0]
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{voz}/with-timestamps", method="POST",
        headers={"xi-api-key": key, "content-type": "application/json"},
        data=json.dumps({"text": t, "model_id": m, "language_code": "es", "voice_settings": aj}).encode())
    r = json.loads(urllib.request.urlopen(req, timeout=180).read())
    mp3.write_bytes(base64.b64decode(r["audio_base64"])); js.write_text(json.dumps(r["alignment"])); return mp3, js


def tiempos(lang, toma):
    mp3, js = decir(lang, toma); al = json.loads(js.read_text()); ini, fin = al["character_start_times_seconds"], al["character_end_times_seconds"]
    t = texto(lang); pos = 0; fr = []; cur = 0.0
    for k, s, extra in FRASES[lang]:
        i = t.index(s, pos); j = i + len(s) - 1; pos = j
        while not t[j].isalnum(): j -= 1                      # la frase acaba en su última letra, no en el punto
        fr.append(dict(k=k, texto=s, i=round(ini[i], 3), f=round(fin[j], 3), c=i, extra=extra))
    en = {}                                                   # dónde entra cada frase en el montaje
    def pal(nombre):                                          # tiempo de una palabra dentro de su frase, ya colocada
        w = PALABRAS[lang][nombre]; c = t.index(w); q = [x for x in fr if x["c"] <= c][-1]; return en[q["k"]] + ini[c] - q["i"]
    C = {}; ant = None
    for q in fr:
        k = q["k"]; e = q["extra"] if ant is None else cur + min(q["i"] - ant["f"], TOPE) + q["extra"]   # pausa natural, con tope
        if k == "fecha": e = max(e, C["c0"] + 1.0)           # el título del evento se ve antes de que se diga la fecha
        en[k] = round(e, 3); cur = e + q["f"] - q["i"]; ant = q
        if k == "gancho":
            C["g0"] = max(.2, e - .1); C["g1"] = max(C["g0"] + .25, pal("quince") - .95); C["g2"] = pal("veces") - .05; C["g3"] = cur - .4
        elif k == "o1": C["o0"] = e - .28
        elif k == "o2": C["o1"] = e - .06
        elif k in ("w1", "w2", "w3", "w4", "w5"): C[k] = e - .1
        elif k == "gob1": C["e0"] = e - .28
        elif k == "gob2": C["e1"] = e - .06
        elif k == "gob3": C["e2"] = e - .06
        elif k == "b1": C["b0"] = e - .28
        elif k == "b2": C["b1"] = e - .06
        elif k == "pon": C["p0"] = e - .28; C["p1"] = e + 1.2; C["c0"] = max(cur + .4, C["p1"] + 1.4)   # los nombres se alcanzan a leer
        elif k == "fecha": C["c1"] = e - .06; C["c2"] = e + .7
        elif k == "sede": C["c3"] = e - .06; C["c4"] = cur + .15
        elif k == "cta": C["c5"] = e - .06; C["fin"] = cur + COLA
    C = {k: round(v, 3) for k, v in C.items()}
    return dict(lang=lang, toma=toma, voz=mp3.name, cues=C, frases=[dict(k=q["k"], texto=q["texto"], i=q["i"], f=q["f"], entra=en[q["k"]]) for q in fr])


if __name__ == "__main__":
    lang = sys.argv[1] if len(sys.argv) > 1 else "es"
    elegida = sys.argv[2] if len(sys.argv) > 2 else None
    for tm in ([elegida] if elegida else TOMAS):
        r = tiempos(lang, tm); print(tm, r["voz"], "duración del reel:", r["cues"]["fin"], "s", flush=True)
    elegida = elegida or ELEGIDA
    (D / f"tiempos_{lang}.json").write_text(json.dumps(tiempos(lang, elegida), ensure_ascii=False, indent=1)); print("tiempos →", f"tiempos_{lang}.json (toma {elegida})")
