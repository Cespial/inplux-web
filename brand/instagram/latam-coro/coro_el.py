"""Coro de «LATAM» con voces de ElevenLabs: cada voz dice una frase corta y se recorta solo la palabra de la región.

    python3 coro_el.py        # → coro/clips/el_<n>_<voz>.wav + coro/seleccion.json

Los tiempos por carácter de /with-timestamps marcan la palabra; el corte se ajusta al valle de energía más cercano.
Voces sintéticas (no son personas reales); no se usan las dos voces clonadas de la cuenta.
"""
import base64, hashlib, json, subprocess, urllib.request
from pathlib import Path
import numpy as np

D = Path(__file__).parent; CL = D / "coro" / "clips"; CL.mkdir(parents=True, exist_ok=True); CA = D / "coro" / "tomas"; CA.mkdir(exist_ok=True)
KEY = [l.split("=", 1)[1].strip() for l in (Path.home() / ".config/inplux/elevenlabs.env").read_text().splitlines() if l.startswith("ELEVENLABS_API_KEY=")][0]
SR = 48000
# (voz, id, frase, palabra que se recorta, patrón): orden = orden de entrada en el coro
CORO = [
    ("brian",     "nPczCjzI2devNBz1zQrb", "The future is Latam.", "Latam", "latam"),
    ("sebastian", "bnes5tb6xZ5GxqUjhUSq", "El futuro es Latinoamérica.", "Latinoamérica", "latinoamerica"),
    ("sarah",     "EXAVITQu4vr4xnSDxMaL", "It's Latam.", "Latam", "latam"),
    ("andrea",    "qHkrJuifPpn95wK3rm2A", "Es América Latina.", "América Latina", "america latina"),
    ("george",    "JBFqnCBsd6RMkjVDRZzb", "The answer is Latin America.", "Latin America", "latin america"),
    ("carlos",    "Y4HwpMNrBWN5dFKi5Lw8", "El futuro es Latam.", "Latam", "latam"),
    ("jessica",   "cgSgspJ2msm6clMCkdW9", "Watch Latam.", "Latam", "latam"),
    ("sofia",     "b2htR0pMe28pYwCY9gnP", "Viene de Latinoamérica.", "Latinoamérica", "latinoamerica"),
    ("charlie",   "IKne3meq5aSn9XLyUdCD", "Next stop, Latam.", "Latam", "latam"),
    ("juan",      "VvYiNBPylZtUh8Bf6u8l", "Es Latam.", "Latam", "latam"),
    ("lily",      "pFZP5JQG7iQjIQuC4Bku", "It's Latin America.", "Latin America", "latin america"),
    ("dipemo",    "j7XQZUnVCfhpa94EsaJS", "Desde América Latina.", "América Latina", "america latina"),
    ("liam",      "TX3LPaxmHKxFdv7VOQHJ", "Latam!", "Latam", "latam"),
    ("femenina",  "4AyNk1zpz22CLxr7q7fO", "Es Latam.", "Latam", "latam"),
    ("daniel",    "onwK4e9ZLuTAKqWW03F9", "It's Latam.", "Latam", "latam"),
    ("carlos_la", "HS2CYGdwIZKfFA3zZ6Jp", "Latam.", "Latam", "latam"),
    ("alice",     "Xb7hH8MSUJpSbSDYk0k2", "Latam.", "Latam", "latam"),
    ("bill",      "pqHfZKP75CvOlQylNhV4", "Latam.", "Latam", "latam"),
]
AJ = dict(stability=0.35, similarity_boost=0.8, style=0.5, use_speaker_boost=True)


def toma(voz, frase):
    h = hashlib.md5(f"{voz}|{frase}|{AJ}".encode()).hexdigest()[:8]; mp3, js = CA / f"{h}.mp3", CA / f"{h}.json"
    if not mp3.exists():
        req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{voz}/with-timestamps", method="POST",
            headers={"xi-api-key": KEY, "content-type": "application/json"},
            data=json.dumps({"text": frase, "model_id": "eleven_multilingual_v2", "voice_settings": AJ}).encode())
        r = json.loads(urllib.request.urlopen(req, timeout=120).read())
        mp3.write_bytes(base64.b64decode(r["audio_base64"])); js.write_text(json.dumps(r["alignment"]))
    return mp3, json.loads(js.read_text())


def leer(ruta):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(ruta), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def recortar(x, i, f):
    h = SR // 200; e = 20 * np.log10(np.sqrt(np.convolve(x ** 2, np.ones(h) / h, "same"))[::h] + 1e-6); piso = max(np.percentile(e, 5), e.max() - 45)
    a, b = int(i * 200), int(f * 200)
    a = max(0, a - 4)   # 20 ms antes del primer carácter: las palabras van pegadas, no se busca silencio hacia atrás
    while b < len(e) - 1 and e[b] > piso + 6 and b - int(f * 200) < 60: b += 1
    y = x[a * h:(b + 1) * h].copy(); fd = int(0.008 * SR); y[:fd] *= np.linspace(0, 1, fd); y[-fd:] *= np.linspace(1, 0, fd); return y


sel = []
for n, (nom, voz, frase, pal, pat) in enumerate(CORO):
    mp3, al = toma(voz, frase); i0 = frase.index(pal); j0 = i0 + len(pal) - 1
    x = leer(mp3); y = recortar(x, al["character_start_times_seconds"][i0], al["character_end_times_seconds"][j0])
    out = CL / f"el_{n:02d}_{nom}.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", str(out)], input=y.tobytes(), check=True)
    sel.append({"clip": out.stem, "pat": pat, "voz": nom, "frase": frase, "dur": round(len(y) / SR, 2)}); print(out.name, sel[-1]["dur"], flush=True)
(D / "coro" / "seleccion.json").write_text(json.dumps(sel, ensure_ascii=False, indent=1))
