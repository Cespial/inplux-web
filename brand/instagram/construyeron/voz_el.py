"""Voz en off de «They built anyway» (ElevenLabs, eleven_multilingual_v2), una sola toma por voz con tiempos por palabra.

    python3 voz_el.py            # las voces candidatas → audio/voz_<clave>_<hash>.mp3 + .json

Una toma completa por voz da una prosodia pareja; montar.py la corta por frases con los tiempos y pone cada frase en su sitio.
No se pide `output_format` (da 403 en este plan).
"""
import base64, hashlib, json, sys, urllib.request
from pathlib import Path

D = Path(__file__).parent; A = D / "audio"; A.mkdir(exist_ok=True)
KEY = [l.split("=", 1)[1].strip() for l in (Path.home() / ".config/inplux/elevenlabs.env").read_text().splitlines() if l.startswith("ELEVENLABS_API_KEY=")][0]
CANDIDATAS = {"profunda": "mUi4Dcd9vce2s8KeASWs",   # «Masculina profunda», la que Cristian eligió en Tres oficios v2
              "brian": "nPczCjzI2devNBz1zQrb",      # Brian · Deep, Resonant
              "george": "JBFqnCBsd6RMkjVDRZzb"}     # George · Warm, Captivating Storyteller (británico)
FRASES = [  # (clave, voz en inglés, subtítulo en español)
    ("nadie", "Nobody was watching.", "Nadie estaba mirando."),
    ("fondos", "Not the funds.", "Ni los fondos."),
    ("titulares", "Not the headlines.", "Ni los titulares."),
    ("construyeron", "They built anyway.", "Construyeron de todos modos."),
    ("medico", "For the doctor with five hundred patients.", "Para quien atiende a quinientos pacientes."),
    ("juzgado", "For the court with twice the cases it can close.", "Para el juzgado con el doble de casos de los que puede cerrar."),
    ("alcaldia", "For the town hall no one had mapped.", "Para la alcaldía que nadie había puesto en el mapa."),
    ("arte", "That is the state of the art.", "Ese es el estado del arte."),
    ("fecha", "December tenth.", "10 de diciembre."),
    ("ciudad", "San Francisco.", "San Francisco."),
    ("ven", "Come meet the people building it.", "Ven a conocer a quienes lo construyen."),
]
TEXTO = " ".join(f[1] for f in FRASES)
AJ = dict(stability=0.4, similarity_boost=0.8, style=0.4, use_speaker_boost=True, speed=0.9)


def decir(clave):
    voz = CANDIDATAS[clave]; h = hashlib.md5(f"{TEXTO}|{voz}|{AJ}".encode()).hexdigest()[:8]
    mp3, js = A / f"voz_{clave}_{h}.mp3", A / f"voz_{clave}_{h}.json"
    if mp3.exists() and js.exists(): return mp3
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{voz}/with-timestamps", method="POST",
        headers={"xi-api-key": KEY, "content-type": "application/json"},
        data=json.dumps({"text": TEXTO, "model_id": "eleven_multilingual_v2", "language_code": "en", "voice_settings": AJ}).encode())
    try: r = json.loads(urllib.request.urlopen(req, timeout=180).read())
    except urllib.error.HTTPError as e:
        if e.code != 400: raise
        cuerpo = json.loads(req.data); cuerpo.pop("language_code"); req.data = json.dumps(cuerpo).encode()      # el modelo no acepta language_code
        r = json.loads(urllib.request.urlopen(req, timeout=180).read())
    mp3.write_bytes(base64.b64decode(r["audio_base64"])); al = r["alignment"]
    # frases: cada una empieza en su primer carácter y acaba en el último (se recorre el texto en orden)
    frases, pos = [], 0
    for k, en, es in FRASES:
        i = TEXTO.index(en, pos); j = i + len(en) - 1; pos = j
        frases.append({"k": k, "en": en, "es": es, "i": round(al["character_start_times_seconds"][i], 3), "f": round(al["character_end_times_seconds"][j], 3)})
    js.write_text(json.dumps({"voz": clave, "frases": frases, "fin": al["character_end_times_seconds"][-1]}, ensure_ascii=False, indent=1)); return mp3


if __name__ == "__main__":
    for c in (sys.argv[1:] or CANDIDATAS):
        try: print(decir(c).name, flush=True)
        except Exception as e: print("ERROR", c, e, getattr(e, "read", lambda: b"")()[:300], flush=True)
