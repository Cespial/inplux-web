"""Mezcla del reel «15x»: voz colocada frase a frase + cama musical baja + efectos en los golpes. Sale a −14 LUFS.

    python3 audio.py [es|en]     # → audio/mezcla_<idioma>.wav  (y las pistas sueltas en tmp/)

La voz y sus tiempos vienen de tiempos_<idioma>.json (voz.py). La música se genera una vez (ElevenLabs, caché por hash).
Los efectos se reutilizan de ../construyeron/audio (ya generados para «They built anyway»).
"""
import hashlib, json, subprocess, sys, urllib.request
from pathlib import Path
import numpy as np

D = Path(__file__).parent; AUD, TMP = D / "audio", D / "tmp"; FX = D.parent / "construyeron/audio"; SR = 48000
for p in (AUD, TMP): p.mkdir(exist_ok=True)
MUSICA_V7 = ("Minimal dark electronic underscore for a technology brand film, instrumental, 100 BPM, steady from the first second. "
          "A soft pulsing sub bass on every beat, a quiet ticking hi-hat pattern, a warm sustained analog pad and sparse muted piano notes. "
          "Restrained and confident, slowly growing in brightness, no drops, no big drums, no melody lead, no vocals. Ends on a long sustained warm chord.")


MUSICA = ("Uplifting modern electronic track for a technology event invitation reel, instrumental, 112 BPM, driving from the first second. "
          "A tight punchy kick on every beat, crisp claps on two and four, a bouncy plucked synth arpeggio, a warm analog bass groove and bright airy pads. "
          "Optimistic, energetic and confident, builds subtly and keeps full energy until the very last second, no fade out, no outro, no vocals, no lead melody competing with a voice-over.")
SEG = 46       # segundos de música: fijo, para que todas las tomas e idiomas usen la misma pista


def leer(ruta):
    crudo = subprocess.run(["ffmpeg", "-v", "error", "-i", str(ruta), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(crudo, np.float32).reshape(-1, 2).T.copy()


def escribir(x, ruta): subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", str(ruta)], input=x.T.astype(np.float32).tobytes(), check=True)


def rms(z): return float(np.sqrt((z[z != 0] ** 2).mean())) if (z != 0).any() else 1.0


def musica(seg):
    f = AUD / f"musica_{hashlib.md5(f'{MUSICA}|{seg}'.encode()).hexdigest()[:8]}.mp3"
    if not f.exists():
        key = [l.split("=", 1)[1].strip() for l in (Path.home() / ".config/inplux/elevenlabs.env").read_text().splitlines() if l.startswith("ELEVENLABS_API_KEY=")][0]
        req = urllib.request.Request("https://api.elevenlabs.io/v1/music", method="POST", headers={"xi-api-key": key, "content-type": "application/json"},
                                     data=json.dumps({"prompt": MUSICA, "music_length_ms": seg * 1000}).encode())
        f.write_bytes(urllib.request.urlopen(req, timeout=500).read()); print("música generada:", f.name)
    return leer(f)


def poner(pista, clip, t, vol=1.0):
    p = int(t * SR)
    if p < 0: clip = clip[:, -p:]; p = 0
    m = min(clip.shape[1], pista.shape[1] - p)
    if m > 0: pista[:, p:p + m] += clip[:, :m] * vol


def mezcla(lang):
    T = json.loads((D / f"tiempos_{lang}.json").read_text()); C = T["cues"]; n = int(C["fin"] * SR); r = int(.03 * SR)
    # voz: cada frase, con 40 ms antes y 180 ms de cola, en su sitio
    vz = leer(AUD / T["voz"]); v = np.zeros((2, n), np.float32); baja = np.zeros(n, np.float32)
    for q in T["frases"]:
        a, b = int(max(0, q["i"] - .04) * SR), int((q["f"] + .18) * SR); t = vz[:, a:b].copy()
        t[:, :r] *= np.linspace(0, 1, r, dtype=np.float32); t[:, -r:] *= np.linspace(1, 0, r, dtype=np.float32)
        poner(v, t, q["entra"] - .04); p = int((q["entra"] - .04) * SR); baja[max(0, p - int(.12 * SR)):p + t.shape[1] + int(.2 * SR)] = 1
    k = int(.15 * SR); baja = np.convolve(baja, np.ones(k, np.float32) / k, mode="same")
    # música: cama pareja; entra suave, baja bajo la voz, respira en el cierre y se apaga
    mus = musica(SEG); mus = np.pad(mus, ((0, 0), (0, max(0, n - mus.shape[1]))))[:, :n]
    tt = np.arange(n) / SR; env = np.interp(tt, [0, .5, C["c0"], C["c0"] + .6, C["fin"] - 1.6, C["fin"] - .05], [0, .85, .85, 1.0, 1.0, 0]).astype(np.float32)
    v *= .2 / rms(v); mus = mus * (.085 / rms(mus)) * env * (1 - .5 * baja)
    # efectos en los golpes
    fx = np.zeros((2, n), np.float32); llega = C["g1"] + 1.15
    def e(nombre, t, vol):
        fs = sorted(FX.glob(f"sfx_{nombre}_*.mp3"))
        if fs: c = leer(fs[-1]); poner(fx, c * (.16 / max(1e-4, rms(c))), t, vol)
    e("subida", llega - 1.25, .32); e("golpe", llega - .03, .8)                         # el contador llega a 15x
    for w in ("w1", "w2", "w3", "w4", "w5"): e("pulso", C[w] - .02, .8); e("barrido", C[w] - .14, .2)     # un latido y un corte por sector
    for c, vol in (("o0", .3), ("e0", .3), ("b0", .32), ("p0", .26), ("c0", .3)): e("barrido", C[c] - .12, vol)   # cambios de escena
    e("pulso", C["o1"] - .02, .8)                                                        # «Las oportunidades también.»
    e("golpe", C["e1"] - .03, .9)                                                        # «el gobierno»
    e("subida", C["b0"] - 1.3, .22); e("golpe", C["b0"] + .2, .6)                        # «¿Estás en la Bahía?»
    e("pulso", C["c1"] - .02, .7)                                                        # la fecha
    for nombre, pista in (("voz", v), ("musica", mus), ("efectos", fx)): escribir(pista, TMP / f"pista_{nombre}_{lang}.wav")
    m0 = TMP / f"mezcla0_{lang}.wav"; escribir(v + mus + fx, m0); out = AUD / f"mezcla_{lang}.wav"
    med = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(m0), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    i = float([z for z in med.splitlines() if z.strip().startswith("I:")][-1].split()[1])
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(m0), "-af", f"volume={-14.0 - i:.2f}dB,alimiter=limit=0.62:level=false:attack=3:release=60", "-ar", str(SR), str(out)], check=True)
    print(out, f"({i:.1f} LUFS antes del ajuste, toma {T['toma']})")


if __name__ == "__main__":
    mezcla(sys.argv[1] if len(sys.argv) > 1 else "es")
