"""Música y efectos de «They built anyway» con ElevenLabs. Caché por hash en audio/.

    python3 audio_el.py     # dos músicas candidatas (44 s) y la caja de efectos
"""
import hashlib, json, urllib.request
from pathlib import Path

D = Path(__file__).parent; A = D / "audio"; A.mkdir(exist_ok=True)
KEY = [l.split("=", 1)[1].strip() for l in (Path.home() / ".config/inplux/elevenlabs.env").read_text().splitlines() if l.startswith("ELEVENLABS_API_KEY=")][0]


def post(url, body, timeout=500):
    req = urllib.request.Request(url, method="POST", headers={"xi-api-key": KEY, "content-type": "application/json"}, data=json.dumps(body).encode())
    return urllib.request.urlopen(req, timeout=timeout).read()


MUSICA = {
    "a": ("Dark cinematic trailer score at exactly 120 BPM in 4/4, instrumental. It opens with a low sustained drone and a slow deep heartbeat pulse, sparse and tense, "
          "a single distant piano note. Then a massive percussion impact and the track erupts: driving taiko drums and a pulsing synth bass on every eighth note, "
          "staccato strings, relentless and urgent. Later the drums thin out into a determined, emotional string theme that keeps rising, "
          "and it ends on one huge final impact followed by a long warm resolved chord that fades. Epic, serious, hopeful. No vocals, no choir words."),
    "b": ("Modern epic brand film score at exactly 120 BPM in 4/4, instrumental, in the style of a technology manifesto commercial. "
          "Begins almost silent: a deep sub pulse, ticking clock-like percussion and a dark ambient pad. A riser builds into a hard drop with punchy hybrid drums, "
          "glitchy rhythmic synth stabs on every eighth note and a heavy bass. Then it opens into wide cinematic strings and piano, noble and ascending, "
          "ending with a single deep boom and a sustained bright chord. Powerful, precise, inspiring. No vocals."),
}
EFECTOS = {   # nombre: (descripción, segundos)
    "golpe": ("massive deep cinematic trailer impact boom with long sub bass tail, no music", 3.0),
    "subida": ("cinematic riser whoosh building tension, rising pitch, ends abruptly, no impact", 2.0),
    "barrido": ("fast short cinematic whoosh swish transition, airy, no impact", 0.6),
    "clic": ("single crisp mechanical camera shutter click, very short, dry", 0.5),
    "falla": ("short digital glitch stutter data burst, crisp, dry", 0.6),
    "caida": ("deep sub bass drop downlifter, dark, short tail", 1.8),
    "tecleo": ("fast mechanical keyboard typing burst, close, dry, no music", 1.5),
    "pulso": ("single low heartbeat thump, deep, dark, soft", 0.8),
}

if __name__ == "__main__":
    for k, p in MUSICA.items():
        f = A / f"musica_{k}_{hashlib.md5(p.encode()).hexdigest()[:8]}.mp3"
        if f.exists(): print("ya", f.name); continue
        for intento in range(3):
            try: f.write_bytes(post("https://api.elevenlabs.io/v1/music", {"prompt": p, "music_length_ms": 44000})); print("ok", f.name, f.stat().st_size, flush=True); break
            except Exception as e: print("ERROR música", k, intento, e, flush=True)
    for k, (p, s) in EFECTOS.items():
        f = A / f"sfx_{k}_{hashlib.md5(f'{p}|{s}'.encode()).hexdigest()[:8]}.mp3"
        if f.exists(): print("ya", f.name); continue
        for intento in range(3):
            try: f.write_bytes(post("https://api.elevenlabs.io/v1/sound-generation", {"text": p, "duration_seconds": s, "prompt_influence": 0.5}, 200)); print("ok", f.name, flush=True); break
            except Exception as e: print("ERROR efecto", k, intento, e, flush=True)
