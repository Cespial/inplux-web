"""Voz en off de «The future is LATAM» (v3 de la película del evento). Una toma por idioma, con tiempos por frase.

    python3 voz.py            # → audio/voz_<idioma>_<hash>.mp3 + .json
"""
import base64, hashlib, json, sys, urllib.request
from pathlib import Path

D = Path(__file__).parent; A = D / "audio"; A.mkdir(exist_ok=True)
KEY = [l.split("=", 1)[1].strip() for l in (Path.home() / ".config/inplux/elevenlabs.env").read_text().splitlines() if l.startswith("ELEVENLABS_API_KEY=")][0]
VOZ = {"en": "nPczCjzI2devNBz1zQrb",   # Brian, la de «They built anyway»
       "es": "mUi4Dcd9vce2s8KeASWs"}   # Masculina profunda
FRASES = [  # clave, inglés, español
    ("pregunta", "Everyone wants to know where AI goes next.", "Todos quieren saber hacia dónde va la inteligencia artificial."),
    ("futuro", "The future is...", "El futuro es..."),
    ("compra", "A region that buys fifteen times more AI than it funds.", "Una región que compra quince veces más IA de la que financia."),
    ("construye", "So it started building its own.", "Así que empezó a construir la suya."),
    ("hecha", "AI built in Latin America. For Latin America.", "IA hecha en América Latina. Para América Latina."),
    ("fecha", "December tenth. San Francisco.", "Diez de diciembre. San Francisco."),
    ("ven", "Hear it first-hand.", "Escúchalo de primera mano."),
]
AJ = dict(stability=0.4, similarity_boost=0.8, style=0.45, use_speaker_boost=True, speed=0.92)


def decir(idioma):
    col = 1 if idioma == "en" else 2
    texto = " ".join(f[col] for f in FRASES); voz = VOZ[idioma]
    h = hashlib.md5(f"{texto}|{voz}|{AJ}".encode()).hexdigest()[:8]
    mp3, js = A / f"voz_{idioma}_{h}.mp3", A / f"voz_{idioma}_{h}.json"
    if mp3.exists() and js.exists(): return mp3
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{voz}/with-timestamps", method="POST",
        headers={"xi-api-key": KEY, "content-type": "application/json"},
        data=json.dumps({"text": texto, "model_id": "eleven_multilingual_v2", "voice_settings": AJ}).encode())
    r = json.loads(urllib.request.urlopen(req, timeout=180).read())
    mp3.write_bytes(base64.b64decode(r["audio_base64"])); al = r["alignment"]
    frases, pos = [], 0
    for f in FRASES:
        t = f[col]; i = texto.index(t, pos); j = i + len(t.rstrip(".")) - 1; pos = j
        frases.append({"k": f[0], "texto": t, "i": round(al["character_start_times_seconds"][i], 3), "f": round(al["character_end_times_seconds"][j], 3)})
    js.write_text(json.dumps({"idioma": idioma, "frases": frases}, ensure_ascii=False, indent=1)); return mp3


if __name__ == "__main__":
    for i in (sys.argv[1:] or VOZ): print(decir(i).name, flush=True)
