"""Sonido, subtítulos, cierre y versiones de «They built anyway».

    python3 montar.py audio                         # voz + música reordenada + efectos → tmp/mezcla.wav
    python3 montar.py todo [16x9|9x16] [es|en] [sinlogo]   # → out/<idioma>/they-built-anyway-<formato>.mp4
    python3 montar.py tira                          # tiras de cuadros de lo ya montado → tmp/tira_*.jpg

Necesita tmp/pelicula.mp4 (pelicula.py). La película va de 0 a 34 s; aquí se le añaden los subtítulos (por idioma y
formato) y el cierre de 6 s con las partículas que forman el símbolo.
"""
import glob, json, subprocess, sys
from pathlib import Path

import cv2
import numpy as np

import motor as m

D = Path(__file__).resolve().parent
TMP, OUT, AUD, A = D / "tmp", D / "out", D / "audio", D / "assets"
OUT.mkdir(exist_ok=True)
FPS, FIN, DUR = 30, 34.0, 40.0
VOZ = "brian"
# dónde entra cada frase de la voz (segundos de película)
ENTRA = {"nadie": 1.2, "fondos": 3.7, "titulares": 6.6, "construyeron": 8.65, "medico": 15.15, "juzgado": 18.15, "alcaldia": 21.65,
         "arte": 27.0, "fecha": 30.3, "ciudad": 31.7, "ven": 33.25}
MUSICA = "musica_a"      # 120 BPM, golpes en x,09 s; tramo sereno 8–16 s, hueco 16–18 s, caída en 18,09 s, golpe final en 38,08 s
# (inicio, fin en la pista, duración en la pieza o None): la caída cae en 10,0 s; se repiten dos compases para que el golpe final caiga en 34,0 s
CORTES = [(8.09, 28.09, None), (24.09, 38.09, None), (38.09, 41.6, 6.0)]
EFECTOS = [("pulso", 0.0, 0.9), ("pulso", 1.0, 0.7), ("pulso", 2.0, 0.7), ("subida", 8.0, 0.55), ("golpe", 9.97, 0.9), ("barrido", 10.98, 0.35), ("barrido", 11.98, 0.35),
           ("barrido", 12.98, 0.35), ("barrido", 13.98, 0.35), ("falla", 14.6, 0.4), ("caida", 14.97, 0.7), ("clic", 18.0, 0.35), ("clic", 21.5, 0.35),
           ("barrido", 24.4, 0.4), ("tecleo", 26.5, 0.4), ("barrido", 29.75, 0.5), ("golpe", 29.97, 0.6), ("subida", 32.0, 0.45), ("golpe", 33.97, 1.0)]
IDIOMAS = ("es", "en")
TAM = {"16x9": (1920, 1080), "9x16": (1080, 1920)}
CIERRE = {
    "es": dict(cuando="Jueves 10 de diciembre de 2026 · 7:00 p. m.", donde="Consulado General de Colombia en San Francisco", calle="111 Pine St, Suite 1400", cta="Regístrate en el enlace"),
    "en": dict(cuando="Thursday, December 10, 2026 · 7:00 PM", donde="Consulate General of Colombia in San Francisco", calle="111 Pine St, Suite 1400", cta="Register at the link"),
}

sal = lambda x: 1 - (1 - min(1.0, max(0.0, x))) ** 3


def sh(*a): subprocess.run([str(x) for x in a], check=True)


def voz():
    js = json.loads(Path(sorted(glob.glob(str(AUD / f"voz_{VOZ}_*.json")))[-1]).read_text()); mp3 = sorted(glob.glob(str(AUD / f"voz_{VOZ}_*.mp3")))[-1]
    return js["frases"], mp3


def subtitulos(l):
    """[(inicio, fin, texto)] en segundos de película."""
    fr, _ = voz(); out = []
    for f in fr: out.append((ENTRA[f["k"]], ENTRA[f["k"]] + (f["f"] - f["i"]) + 0.3, f["es"] if l == "es" else f["en"]))
    for i in range(len(out) - 1):                              # ninguno pisa al siguiente
        if out[i][1] > out[i + 1][0] - 0.04: out[i] = (out[i][0], out[i + 1][0] - 0.04, out[i][2])
    return out


def leer(ruta, sr=48000):
    crudo = subprocess.run(["ffmpeg", "-v", "error", "-i", str(ruta), "-ac", "2", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(crudo, np.float32).reshape(-1, 2).T.copy()


def audio():
    import librosa
    sr = 48000; n = int(DUR * sr); fr, mp3 = voz()
    # música: recortes unidos con fundidos de 30 ms; la cola se estira
    x = leer(sorted(AUD.glob(MUSICA + "_*.mp3"))[-1]); f = int(0.03 * sr); mus = np.zeros((2, 0), np.float32)
    for a, b, d in CORTES:
        t = x[:, int(a * sr):int(b * sr) + f]
        if d: t = np.stack([librosa.effects.time_stretch(c, rate=(b - a) / d, n_fft=4096) for c in t])
        t = t.astype(np.float32)
        if mus.shape[1]:
            r = np.linspace(0, 1, f, dtype=np.float32); mus[:, -f:] = mus[:, -f:] * (1 - r) + t[:, :f] * r; t = t[:, f:]
        mus = np.concatenate([mus, t], 1)
    mus = np.pad(mus, ((0, 0), (0, max(0, n - mus.shape[1]))))[:, :n]
    # envolvente: la apertura va contenida y sube hacia la caída; al final se apaga
    tt = np.arange(n) / sr; env = np.interp(tt, [0, 0.4, 7.5, 9.9, 10.0, 37.0, 40.0], [0.0, 0.6, 0.7, 0.85, 1.0, 1.0, 0.0]).astype(np.float32)
    # la música baja bajo la voz
    v = np.zeros((2, n), np.float32); vz = leer(mp3); baja = np.zeros(n, np.float32)
    for q in fr:
        a, b = int(max(0, q["i"] - 0.05) * sr), int((q["f"] + 0.18) * sr); t = vz[:, a:b].copy(); r = int(0.03 * sr)
        t[:, :r] *= np.linspace(0, 1, r, dtype=np.float32); t[:, -r:] *= np.linspace(1, 0, r, dtype=np.float32)
        p = int((ENTRA[q["k"]] - 0.05) * sr); v[:, p:p + t.shape[1]] += t[:, :max(0, n - p)]; baja[max(0, p - int(0.1 * sr)):p + t.shape[1] + int(0.15 * sr)] = 1.0
    k = int(0.12 * sr); baja = np.convolve(baja, np.ones(k, np.float32) / k, mode="same")
    mus = mus * env * (1 - 0.58 * baja)
    # la voz se lleva a un nivel fijo antes de mezclar
    def rms(z): return float(np.sqrt((z[z != 0] ** 2).mean())) if (z != 0).any() else 1.0
    v *= 0.2 / rms(v); mus *= 0.15 / rms(mus[:, int(10 * sr):int(34 * sr)])
    fx = np.zeros((2, n), np.float32)
    for nombre, t, vol in EFECTOS:
        fs = sorted(AUD.glob(f"sfx_{nombre}_*.mp3"))
        if not fs: continue
        e = leer(fs[-1]); e *= vol * 0.16 / max(1e-4, rms(e)); p = int(t * sr); fx[:, p:p + e.shape[1]] += e[:, :max(0, n - p)]
    mezcla = v + mus + fx
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "2", "-i", "-", str(TMP / "mezcla0.wav")], input=mezcla.T.tobytes(), check=True)
    for nombre, pista in (("voz", v), ("musica", mus), ("efectos", fx)):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "2", "-i", "-", str(TMP / f"pista_{nombre}.wav")], input=pista.T.tobytes(), check=True)
    med = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(TMP / "mezcla0.wav"), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    i = float([z for z in med.splitlines() if z.strip().startswith("I:")][-1].split()[1])
    sh("ffmpeg", "-y", "-v", "error", "-i", TMP / "mezcla0.wav", "-af", f"volume={-14.0 - i:.2f}dB,alimiter=limit=0.85:level=false", "-ar", "48000", TMP / "mezcla.wav")
    print(TMP / "mezcla.wav", f"(medida {i:.1f} LUFS antes del ajuste)")


# ---------- cierre ----------
_PART, _LOGO = {}, None
def placa_consulado(alto):
    """El logo del Consulado sobre una placa blanca (va sobre negro)."""
    global _LOGO
    if _LOGO is None: _LOGO = cv2.imread(str(A / "consulado-sf.png"), cv2.IMREAD_UNCHANGED)
    k = (alto - 36) / _LOGO.shape[0]; lg = cv2.resize(_LOGO, (int(_LOGO.shape[1] * k), alto - 36), interpolation=cv2.INTER_AREA)
    w = lg.shape[1] + 56; p = np.zeros((alto, w, 4), np.float32); mk = np.zeros((alto, w), np.uint8)
    cv2.rectangle(mk, (18, 0), (w - 18, alto), 255, -1); cv2.rectangle(mk, (0, 18), (w, alto - 18), 255, -1)
    for c in ((18, 18), (w - 18, 18), (18, alto - 18), (w - 18, alto - 18)): cv2.circle(mk, c, 18, 255, -1, cv2.LINE_AA)
    p[..., :3] = 246; p[..., 3] = mk / 255.0; a = lg[..., 3:4].astype(np.float32) / 255.0
    p[18:18 + lg.shape[0], 28:28 + lg.shape[1], :3] = p[18:18 + lg.shape[0], 28:28 + lg.shape[1], :3] * (1 - a) + lg[..., :3] * a; return p


def cierre(f, l, logo, u):
    """Cuadro del cierre a los u segundos de empezar (u ≥ 0)."""
    w, h = TAM[f]; V = f == "9x16"; T = CIERRE[l]
    if f not in _PART: _PART[f] = m.Particulas(tam=230 if not V else 300, cx=960, cy=250 if not V else 540)
    p = _PART[f].cuadro(u, 1.5)
    if V: im = np.zeros((h, w, 3), np.uint8); im[20:1100] = p[:, 420:1500]; ys = dict(sim=560, wm=760, t1=960, t2=1066, f1=1210, f2=1272, f3=1334, cta=1450, pl=1600); ts = dict(wm=44, t=96, f=40, cta=48, pl=180)
    else: im = p.copy(); ys = dict(sim=250, wm=400, t1=556, f1=664, f2=722, cta=812, pl=930); ts = dict(wm=36, t=100, f=40, cta=46, pl=150)
    cx = w / 2
    m.texto(im, "INPLUX", cx, ys["wm"], ts["wm"], 700, m.BLANCO, sal((u - 1.5) / 0.5), "mm", 0.2)
    a = sal((u - 1.8) / 0.6)
    if V: m.texto(im, "The State of the Art", cx, ys["t1"], ts["t"], 600, m.BLANCO, a); m.texto(im, "of AI in LATAM", cx, ys["t2"], ts["t"], 600, m.BLANCO, a)
    else: m.texto(im, "The State of the Art of AI in LATAM", cx, ys["t1"], ts["t"], 600, m.BLANCO, a)
    a = sal((u - 2.2) / 0.6) * 0.86; gris = (205, 205, 205)
    if V:
        for k, tx in (("f1", T["cuando"]), ("f2", T["donde"]), ("f3", T["calle"])): m.texto(im, tx, cx, ys[k], ts["f"], 500, gris, a)
    else: m.texto(im, T["cuando"], cx, ys["f1"], ts["f"], 500, gris, a); m.texto(im, f"{T['donde']} · {T['calle']}", cx, ys["f2"], ts["f"], 500, gris, a)
    m.texto(im, T["cta"], cx, ys["cta"], ts["cta"], 700, m.TEAL, sal((u - 2.6) / 0.6))
    if logo:
        pl = placa_consulado(ts["pl"]); a = sal((u - 2.9) / 0.6); ph, pw = pl.shape[:2]; x0, y0 = int(cx - pw / 2), int(ys["pl"] - ph / 2)
        mk = pl[..., 3:4] * a; im[y0:y0 + ph, x0:x0 + pw] = (im[y0:y0 + ph, x0:x0 + pw] * (1 - mk) + pl[..., :3] * mk).astype(np.uint8)
    return m.grano(im, int(u * FPS), 4.0) if not V else im


def version(f, l, logo):
    w, h = TAM[f]; V = f == "9x16"; subs = subtitulos(l); suf = "" if logo else "-sin-logo-consulado"; (OUT / l).mkdir(exist_ok=True)
    final = OUT / l / f"they-built-anyway-{f}{suf}.mp4"; cap = cv2.VideoCapture(str(TMP / "pelicula.mp4"))
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-", "-i", str(TMP / "mezcla.wav"),
                           "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-maxrate", "14M", "-bufsize", "28M", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k",
                           "-t", str(DUR), "-map_metadata", "-1", "-fflags", "+bitexact", "-movflags", "+faststart", str(final)], stdin=subprocess.PIPE)
    y_film = (h - 608) // 2; sy, st = (1004, 42) if not V else (y_film + 608 - 40, 32)
    for n in range(int(DUR * FPS)):
        t = n / FPS
        if t < FIN:
            ok, fr = cap.read()
            if not ok: fr = np.zeros((1080, 1920, 3), np.uint8)
            if V: im = np.zeros((h, w, 3), np.uint8); im[y_film:y_film + 608] = cv2.resize(fr, (1080, 608), interpolation=cv2.INTER_AREA)
            else: im = fr
            for a, b, tx in subs:
                if a <= t < b: m.texto(im, tx, w / 2, sy, st, 500, m.BLANCO, sal((t - a) / 0.12) * (1 - sal((t - b + 0.14) / 0.14)) * 0.96, "mm", sombra=0.7)
            if t > FIN - 0.2: im = (im.astype(np.float32) * (1 - sal((t - FIN + 0.2) / 0.2))).astype(np.uint8)
        else:
            im = cierre(f, l, logo, t - FIN)
            for a, b, tx in subs:                                    # la última frase termina sobre el cierre
                if a <= t < b: m.texto(im, tx, w / 2, 400 if not V else 760, st, 500, m.BLANCO, (1 - sal((t - b + 0.14) / 0.14)) * 0.96, "mm")
        ff.stdin.write(np.ascontiguousarray(im).tobytes())
    ff.stdin.close(); ff.wait(); cap.release()
    if logo and l == "en": sh("ffmpeg", "-y", "-v", "error", "-ss", "5.6", "-i", final, "-frames:v", "1", "-q:v", "2", "-map_metadata", "-1", OUT / f"portada-{f}.jpg")
    print("listo:", final, flush=True)


def tira():
    for l in IDIOMAS:
        for f in TAM:
            v = OUT / l / f"they-built-anyway-{f}.mp4"
            if v.exists(): sh("ffmpeg", "-v", "error", "-y", "-i", v, "-vf", f"fps=2,scale={'320:180' if f == '16x9' else '180:320'},tile=10x8", "-frames:v", "1", TMP / f"tira_{f}_{l}.jpg")


if __name__ == "__main__":
    a = sys.argv[1:]; cmd = a[0] if a else "todo"
    if cmd == "audio": audio()
    elif cmd == "tira": tira()
    else:
        fs = [x for x in a if x in TAM] or list(TAM); ls = [x for x in a if x in IDIOMAS] or list(IDIOMAS)
        if not (TMP / "mezcla.wav").exists(): audio()
        for l in ls:
            for f in fs: version(f, l, "sinlogo" not in a)
