"""Música y efectos de «15×» (presentación del evento) con ElevenLabs. Caché por hash en audio/.

    python3 audio_el.py     # dos músicas candidatas (32 s, 120 BPM) y los efectos
"""
import hashlib, json, urllib.request
from pathlib import Path

D = Path(__file__).parent; A = D / "audio"; A.mkdir(exist_ok=True)
KEY = [l.split("=", 1)[1].strip() for l in (Path.home() / ".config/inplux/elevenlabs.env").read_text().splitlines() if l.startswith("ELEVENLABS_API_KEY=")][0]


def post(url, body, timeout=400):
    req = urllib.request.Request(url, method="POST", headers={"xi-api-key": KEY, "content-type": "application/json"}, data=json.dumps(body).encode())
    return urllib.request.urlopen(req, timeout=timeout).read()


MUSICA = {
    "a": ("Epic cinematic instrumental at exactly 120 BPM in 4/4. Starts immediately on beat one with a quiet piano note and a low pulse for two bars, "
          "then at four seconds one huge deep drum impact with brass and strings entering, driving percussion on every beat while strings climb layer by layer "
          "until seventeen seconds, then four seconds of calm with only piano and a soft pad, a rising swell, and at twenty-three seconds a big warm resolved "
          "major chord with a final drum hit, held and fading gently. Awe, ambition, dawn. No vocals."),
    "b": ("Cinematic instrumental at exactly 120 BPM in 4/4 with Latin American color. Two quiet bars of nylon guitar and charango, then at four seconds a big "
          "deep drum hit and the full ensemble enters: driving hand percussion on every beat, low strings and brass building steadily to seventeen seconds, "
          "then four calm seconds of solo guitar, a rising swell, and at twenty-three seconds a bright resolved chord with one last drum hit that rings out. "
          "Epic, hopeful, wide. No vocals."),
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
        try: f.write_bytes(post("https://api.elevenlabs.io/v1/music", {"prompt": p, "music_length_ms": 32000})); print("ok", f.name, f.stat().st_size, flush=True)
        except Exception as e: print("ERROR música", k, e, flush=True)
    for k, (p, s) in EFECTOS.items():
        f = A / f"sfx_{k}_{hashlib.md5(f'{p}|{s}'.encode()).hexdigest()[:8]}.mp3"
        if f.exists(): print("ya", f.name); continue
        try: f.write_bytes(post("https://api.elevenlabs.io/v1/sound-generation", {"text": p, "duration_seconds": s, "prompt_influence": 0.5}, 200)); print("ok", f.name, flush=True)
        except Exception as e: print("ERROR efecto", k, e, flush=True)
