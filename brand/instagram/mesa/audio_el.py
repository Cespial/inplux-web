"""Música y efectos de «Hay un puesto en la mesa» con ElevenLabs. Caché por hash en audio/.

    python3 audio_el.py     # dos músicas candidatas (27 s, 120 BPM) y los efectos
"""
import hashlib, json, urllib.request
from pathlib import Path

D = Path(__file__).parent; A = D / "audio"; A.mkdir(exist_ok=True)
KEY = [l.split("=", 1)[1].strip() for l in (Path.home() / ".config/inplux/elevenlabs.env").read_text().splitlines() if l.startswith("ELEVENLABS_API_KEY=")][0]


def post(url, body, timeout=400):
    req = urllib.request.Request(url, method="POST", headers={"xi-api-key": KEY, "content-type": "application/json"}, data=json.dumps(body).encode())
    return urllib.request.urlopen(req, timeout=timeout).read()


MUSICA = {
    "a": ("Warm cinematic instrumental at exactly 120 BPM in 4/4. Starts immediately on beat one with a soft nylon guitar note and a gentle hand-drum pulse, "
          "the drum plays steadily on every beat while strings and a marimba join layer by layer, growing in energy and joy for fourteen seconds, "
          "then everything opens into a calm, intimate resolution: sustained warm strings and a few quiet guitar notes, like friends gathering around a table at night, "
          "fading gently at the end. Human, hopeful, wide. No vocals."),
    "b": ("Epic but warm cinematic instrumental at exactly 120 BPM in 4/4. A steady deep drum on every beat from the very first second, piano and strings rising layer by layer "
          "with growing momentum for fourteen seconds, then a soft landing: a held major chord with gentle piano, calm and welcoming, slowly fading. Awe, warmth, invitation. No vocals."),
}
EFECTOS = {
    "trazo": ("close-up fountain pen nib drawing one long flowing stroke on textured paper, dry, intimate, no music", 1.4),
    "asienta": ("single soft deep felt thump with a tiny paper tap, warm, short, like a stamp landing gently", 0.6),
    "aire": ("slow airy cinematic whoosh rising, soft, no impact", 1.6),
}

if __name__ == "__main__":
    for k, p in MUSICA.items():
        f = A / f"musica_{k}_{hashlib.md5(p.encode()).hexdigest()[:8]}.mp3"
        if f.exists(): print("ya", f.name); continue
        try: f.write_bytes(post("https://api.elevenlabs.io/v1/music", {"prompt": p, "music_length_ms": 27000})); print("ok", f.name, f.stat().st_size, flush=True)
        except Exception as e: print("ERROR música", k, e, flush=True)
    for k, (p, s) in EFECTOS.items():
        f = A / f"sfx_{k}_{hashlib.md5(f'{p}|{s}'.encode()).hexdigest()[:8]}.mp3"
        if f.exists(): print("ya", f.name); continue
        try: f.write_bytes(post("https://api.elevenlabs.io/v1/sound-generation", {"text": p, "duration_seconds": s, "prompt_influence": 0.5}, 200)); print("ok", f.name, flush=True)
        except Exception as e: print("ERROR efecto", k, e, flush=True)
