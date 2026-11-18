"""Locución de «Escrita a mano» (ElevenLabs, eleven_multilingual_v2) con tiempos por carácter. Caché por hash en audio/.

    python3 voz_el.py prueba            # gancho + invitación con las voces candidatas → audio/prueba-*.mp3
    python3 voz_el.py todo <clave|id>   # todas las frases del guion con la voz elegida → audio/voz_*.mp3 + .json

El punto `with-timestamps` devuelve el audio en base64 y la alineación carácter a carácter; `palabras()` la
agrupa en palabras para el motor de subtítulos. No se pide `output_format` (da 403 en este plan).
"""
import base64, hashlib, json, sys, urllib.request
from pathlib import Path

D = Path(__file__).parent; A = D / "audio"; A.mkdir(exist_ok=True)
KEY = [l.split("=", 1)[1].strip() for l in (Path.home() / ".config/inplux/elevenlabs.env").read_text().splitlines() if l.startswith("ELEVENLABS_API_KEY=")][0]
CANDIDATAS = {
    "cristian": "RV9A52wGdd2eEnrbWenm",    # Cristian (Me), clonada
    "juan": "VvYiNBPylZtUh8Bf6u8l",        # Juan · Friendly & Effortless
    "sebastian": "bnes5tb6xZ5GxqUjhUSq",   # Sebastián paisa
    "sofia": "b2htR0pMe28pYwCY9gnP",       # Sofía · Michi paisa
}
# Guion v1. Todo lo que afirma ocurrió así al hacer la tipografía (ver tmp/tiempos.txt).
FRASES = {
    "f1": "Así usamos Claude para crear una tipografía, y convertir estos subtítulos... en estos.",
    "f2": "¿Para qué? Para escribirte una invitación a mano.",
    "f3": "Primero pedimos a un modelo de imagen una hoja con cada letra, números y signos.",
    "f4": "Pero escribimos desde América Latina: faltaban la eñe, las tildes, y el signo que abre la pregunta.",
    "f5": "La pedimos tres veces, para que ninguna letra se repita igual.",
    "f6": "Claude limpió cada trazo, lo volvió vector y armó la fuente: seis minutos.",
    "f7": "Y le pedimos subtitular este video con esa letra.",
    "f8": "Ahora sí: estás invitado. The State of the Art of AI in LATAM. Diez de diciembre, siete de la noche, Consulado de Colombia en San Francisco.",
}
AJ = dict(stability=0.46, similarity_boost=0.8, style=0.28, use_speaker_boost=True, speed=1.06)


def decir(texto, voz, nombre):
    h = hashlib.md5(f"{texto}|{voz}|{AJ}".encode()).hexdigest()[:8]
    mp3, js = A / f"{nombre}_{h}.mp3", A / f"{nombre}_{h}.json"
    if mp3.exists() and js.exists(): return mp3
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{voz}/with-timestamps", method="POST",
        headers={"xi-api-key": KEY, "content-type": "application/json"},
        data=json.dumps({"text": texto, "model_id": "eleven_multilingual_v2", "voice_settings": AJ}).encode())
    r = json.loads(urllib.request.urlopen(req, timeout=180).read())
    mp3.write_bytes(base64.b64decode(r["audio_base64"]))
    al = r.get("normalized_alignment") or r["alignment"]
    js.write_text(json.dumps({"texto": texto, "palabras": palabras(r["alignment"]), "fin": al["character_end_times_seconds"][-1]}, ensure_ascii=False, indent=1))
    return mp3


def palabras(al):
    """Alineación por carácter → [{p, i, f}] por palabra (la puntuación queda pegada a su palabra)."""
    out, act = [], None
    for c, i, f in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
        if c.isspace():
            if act: out.append(act); act = None
            continue
        if act is None: act = {"p": "", "i": round(i, 3), "f": round(f, 3)}
        act["p"] += c; act["f"] = round(f, 3)
    if act: out.append(act)
    return out


if __name__ == "__main__":
    if sys.argv[1] == "prueba":
        for n, v in CANDIDATAS.items():
            for k in ("f1", "f2", "f8"):
                try: print(decir(FRASES[k], v, f"prueba-{n}-{k}").name, flush=True)
                except Exception as e: print("ERROR", n, k, e, flush=True)
    else:
        v = CANDIDATAS.get(sys.argv[2], sys.argv[2])
        for k, t in FRASES.items(): print(decir(t, v, f"voz_{k}").name, flush=True)
