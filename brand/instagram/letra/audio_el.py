"""Música y efectos de «Escrita a mano» con ElevenLabs. Caché por hash en audio/.

    python3 audio_el.py            # dos músicas candidatas (44 s) y los efectos
"""
import hashlib, json, urllib.request
from pathlib import Path

D = Path(__file__).parent; A = D / "audio"; A.mkdir(exist_ok=True)
KEY = [l.split("=", 1)[1].strip() for l in (Path.home() / ".config/inplux/elevenlabs.env").read_text().splitlines() if l.startswith("ELEVENLABS_API_KEY=")][0]


def post(url, body, timeout=400):
    req = urllib.request.Request(url, method="POST", headers={"xi-api-key": KEY, "content-type": "application/json"}, data=json.dumps(body).encode())
    return urllib.request.urlopen(req, timeout=timeout).read()


MUSICA = {
    "a": ("Warm, minimal instrumental bed for a short friendly tutorial video. Soft felt piano motif with a light plucked upright bass and "
          "brushed percussion, a few hand claps entering after ten seconds, curious and optimistic, handmade and intimate, 104 BPM, "
          "steady groove from the first second, no vocals, no singing, gentle resolved ending chord."),
    "b": ("Light, tactile instrumental for a craft tutorial: nylon guitar plucks and marimba in a simple hopeful loop, soft shaker and "
          "finger snaps, warm tape texture, Latin American folk color, 104 BPM, steady from the first second, no vocals, no singing, "
          "ends on a soft resolved chord."),
}
EFECTOS = {
    "pluma": ("close-up fountain pen nib scratching one long stroke on textured paper, dry, intimate, no music", 1.6),
    "papel": ("a paper card sliding out of a paper envelope, soft rustle, close microphone, no music", 1.4),
    "pop": ("single soft pop, small rounded interface sound, warm, very short", 0.5),
    "clic": ("single soft computer mouse click, close, dry", 0.5),
    "tecla": ("fast soft keyboard typing burst, laptop keys, dry", 0.8),
    "pase": ("quick soft whoosh of a paper page turning, airy, short", 0.6),
}

if __name__ == "__main__":
    for k, p in MUSICA.items():
        f = A / f"musica_{k}_{hashlib.md5(p.encode()).hexdigest()[:8]}.mp3"
        if f.exists(): print("ya", f.name); continue
        try: f.write_bytes(post("https://api.elevenlabs.io/v1/music", {"prompt": p, "music_length_ms": 44000})); print("ok", f.name, f.stat().st_size, flush=True)
        except Exception as e: print("ERROR música", k, e, flush=True)
    for k, (p, s) in EFECTOS.items():
        f = A / f"sfx_{k}_{hashlib.md5(f'{p}|{s}'.encode()).hexdigest()[:8]}.mp3"
        if f.exists(): print("ya", f.name); continue
        try: f.write_bytes(post("https://api.elevenlabs.io/v1/sound-generation", {"text": p, "duration_seconds": s, "prompt_influence": 0.5}, 200)); print("ok", f.name, flush=True)
        except Exception as e: print("ERROR efecto", k, e, flush=True)
