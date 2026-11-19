"""Sonido, subtítulos, cierre y versiones de «They built anyway».

    python3 montar.py audio [en|es]                 # voz + música reordenada + efectos → tmp/mezcla_<voz>.wav
    python3 montar.py todo [16x9|9x16] [voz-es|voz-en-sub-es|voz-en] [sinlogo]   # → out/<versión>/they-built-anyway-<formato>.mp4
    python3 montar.py tira                          # tiras de cuadros de lo ya montado → tmp/tira_*.jpg

Tres versiones: voz en español con subtítulos en español · voz en inglés con subtítulos en español · voz en inglés con
subtítulos en inglés. Necesita tmp/pelicula_<voz>.mp4 (pelicula.py). La película va de 0 a 34 s; aquí se le añaden los
subtítulos, los tres retratos (34–38 s) y el cierre de 6 s con las partículas que forman el símbolo.
"""
import glob, json, subprocess, sys
from pathlib import Path

import cv2
import numpy as np

import motor as m
import tiempos as T

D = Path(__file__).resolve().parent
TMP, OUT, AUD, A = D / "tmp", D / "out", D / "audio", D / "assets"
OUT.mkdir(exist_ok=True)
FPS, FIN, PON, DUR = 30, 34.0, 38.0, 44.0      # fin de la película · fin de los retratos (ahí cae el golpe final) · duración
VERSIONES = {"voz-es": ("es", "es"), "voz-en-sub-es": ("en", "es"), "voz-en": ("en", "en")}      # carpeta: (idioma de la voz, idioma de los subtítulos)
MUSICA = "musica_a"      # 120 BPM, golpes en x,09 s; tramo sereno 8–16 s, hueco 16–18 s, caída en 18,09 s, golpe final en 38,08 s
# (inicio, fin en la pista, duración en la pieza o None): la caída cae en 10,0 s; se repiten dos veces dos compases para que el golpe final caiga en 38,0 s
CORTES = [(8.09, 28.09, None), (24.09, 34.09, None), (30.09, 38.09, None), (38.09, 41.6, 6.0)]
EFECTOS = [("pulso", 0.0, 0.5), ("pulso", 1.0, 0.55), ("pulso", 2.0, 0.6), ("pulso", 3.0, 0.65), ("pulso", 4.0, 0.7), ("pulso", 5.0, 0.78), ("pulso", 6.0, 0.86), ("pulso", 7.0, 0.95),
           ("subida", 8.0, 0.55), ("golpe", 9.97, 0.9), ("barrido", 10.98, 0.35), ("barrido", 11.98, 0.35), ("barrido", 12.98, 0.35), ("falla", 13.97, 0.45), ("caida", 14.97, 0.7),
           ("golpe", 17.97, 0.42), ("golpe", 21.47, 0.42), ("barrido", 24.4, 0.4), ("tecleo", 26.5, 0.4), ("subida", 28.0, 0.45), ("barrido", 29.75, 0.5), ("golpe", 29.97, 0.6),
           ("caida", 33.97, 0.6), ("clic", 34.0, 0.5), ("clic", 35.0, 0.5), ("clic", 36.0, 0.5), ("subida", 36.0, 0.5), ("golpe", 37.97, 1.0)]
IDIOMAS = ("es", "en")
TAM = {"16x9": (1920, 1080), "9x16": (1080, 1920)}
CIERRE = {
    "es": dict(cuando="Jueves 10 de diciembre de 2026 · 7:00 p. m.", donde="Consulado General de Colombia en San Francisco", calle="111 Pine St, Suite 1400", cta="Regístrate en el enlace"),
    "en": dict(cuando="Thursday, December 10, 2026 · 7:00 PM", donde="Consulate General of Colombia in San Francisco", calle="111 Pine St, Suite 1400", cta="Register at the link"),
}

sal = lambda x: 1 - (1 - min(1.0, max(0.0, x))) ** 3


def sh(*a): subprocess.run([str(x) for x in a], check=True)


def voz(lv):
    """Frases de la voz en ese idioma ([{k, i, f}], en segundos de la toma) y el archivo de audio."""
    if lv == "en": js, mp3 = sorted(glob.glob(str(AUD / "voz_brian_*.json")))[-1], sorted(glob.glob(str(AUD / "voz_brian_*.mp3")))[-1]
    else: js, mp3 = AUD / "vozes_profunda.json", AUD / "vozes_profunda.mp3"
    return [q for q in json.loads(Path(js).read_text())["frases"] if q["k"] in T.GUION], mp3


def subtitulos(lv, ls):
    """[(inicio, fin, texto)] en segundos de película. Si la voz y los subtítulos van en el mismo idioma, el título grande ya dice su frase."""
    fr, _ = voz(lv); E = T.ENTRA[lv]; out = []
    for q in fr:
        if q["k"] == "construyeron" and lv == ls: continue
        out.append((E[q["k"]], E[q["k"]] + (q["f"] - q["i"]) + 0.3, T.GUION[q["k"]][0 if ls == "en" else 1]))
    for i in range(len(out) - 1):                              # ninguno pisa al siguiente
        if out[i][1] > out[i + 1][0] - 0.04: out[i] = (out[i][0], out[i + 1][0] - 0.04, out[i][2])
    return out


def leer(ruta, sr=48000):
    crudo = subprocess.run(["ffmpeg", "-v", "error", "-i", str(ruta), "-ac", "2", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(crudo, np.float32).reshape(-1, 2).T.copy()


def audio(lv):
    import librosa
    sr = 48000; n = int(DUR * sr); fr, mp3 = voz(lv); ENTRA = T.ENTRA[lv]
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
    tt = np.arange(n) / sr; env = np.interp(tt, [0, 0.4, 7.5, 9.9, 10.0, 41.0, 44.0], [0.0, 0.6, 0.7, 0.85, 1.0, 1.0, 0.0]).astype(np.float32)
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
    v *= 0.2 / rms(v); mus *= 0.15 / rms(mus[:, int(10 * sr):int(38 * sr)])
    fx = np.zeros((2, n), np.float32)
    for nombre, t, vol in EFECTOS:
        fs = sorted(AUD.glob(f"sfx_{nombre}_*.mp3"))
        if not fs: continue
        e = leer(fs[-1]); e *= vol * 0.16 / max(1e-4, rms(e)); p = int(t * sr); fx[:, p:p + e.shape[1]] += e[:, :max(0, n - p)]
    mezcla = v + mus + fx
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "2", "-i", "-", str(TMP / f"mezcla0_{lv}.wav")], input=mezcla.T.tobytes(), check=True)
    for nombre, pista in (("voz", v), ("musica", mus), ("efectos", fx)):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "2", "-i", "-", str(TMP / f"pista_{nombre}_{lv}.wav")], input=pista.T.tobytes(), check=True)
    med = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(TMP / f"mezcla0_{lv}.wav"), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    i = float([z for z in med.splitlines() if z.strip().startswith("I:")][-1].split()[1])
    sh("ffmpeg", "-y", "-v", "error", "-i", TMP / f"mezcla0_{lv}.wav", "-af", f"volume={-14.0 - i:.2f}dB,alimiter=limit=0.85:level=false", "-ar", "48000", TMP / f"mezcla_{lv}.wav")
    print(TMP / f"mezcla_{lv}.wav", f"(medida {i:.1f} LUFS antes del ajuste)")


# ---------- los tres ponentes ----------
PONENTES = [("santiago", "Santiago Jiménez", {"es": "INVESTIGADOR · EAFIT", "en": "RESEARCHER · EAFIT"}),
            ("cristian", "Cristian Espinal", {"es": "CTO · INPLUX", "en": "CTO · INPLUX"}),
            ("jaime", "Jaime Cano", {"es": "CEO · INPLUX", "en": "CEO · INPLUX"})]
# cabeza de cada recorte, como fracción de su alto: (borde superior, alto de la cabeza). Sirve para que los tres queden a la misma escala.
CABEZA = {"santiago": (0.04, 0.345), "cristian": (0.10, 0.27), "jaime": (0.09, 0.27)}
_RET = {}
def retrato(nombre, alto, celda=9):
    """Retrato en trama de puntos sobre negro (alto × 0,75·alto), con la cabeza a la misma altura y tamaño en los tres."""
    k = (nombre, alto, celda)
    if k in _RET: return _RET[k]
    src = cv2.imread(str(A / "ponentes" / f"{nombre}.png"), cv2.IMREAD_UNCHANGED); a = src[..., 3].astype(np.float32) / 255.0
    g = cv2.cvtColor(src[..., :3], cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
    lo, hi = np.percentile(g[a > 0.5], 3), np.percentile(g[a > 0.5], 99); g = np.clip((g - lo) / (hi - lo), 0, 1) ** 1.25
    ancho = int(alto * 0.75); top, cab = CABEZA[nombre]; esc = (0.25 * alto) / (cab * src.shape[0])        # la cabeza ocupa un cuarto del alto
    w2, h2 = int(src.shape[1] * esc), int(src.shape[0] * esc); inter = cv2.INTER_AREA if esc < 1 else cv2.INTER_CUBIC
    g = cv2.resize(g, (w2, h2), interpolation=inter); a = cv2.resize(a, (w2, h2), interpolation=inter)
    if esc > 1.5: g = cv2.GaussianBlur(g, (0, 0), esc * 0.3)                                                # la foto pequeña se suaviza antes de tramarla
    desv = np.clip(1 - (np.arange(h2) - h2 * 0.72) / (h2 * 0.26), 0, 1)[:, None]                             # el cuerpo se va a negro hacia abajo
    luz = np.clip((0.07 + 0.93 * np.clip(g, 0, 1)) * np.clip(a, 0, 1) * desv, 0, 1); lienzo = np.zeros((alto, ancho), np.float32)
    y0 = int(0.09 * alto - top * h2); x0 = (ancho - w2) // 2
    ya, yb, xa, xb = max(0, y0), min(alto, y0 + h2), max(0, x0), min(ancho, x0 + w2); lienzo[ya:yb, xa:xb] = luz[ya - y0:yb - y0, xa - x0:xb - x0]
    c = celda; yy, xx = np.mgrid[0:alto, 0:ancho].astype(np.float32); dist = np.hypot((xx % c) - (c - 1) / 2, (yy % c) - (c - 1) / 2)
    p = cv2.resize(lienzo, (ancho // c, alto // c), interpolation=cv2.INTER_AREA); r = np.sqrt(np.clip(p, 0, 1)) * c * 0.6
    r = np.repeat(np.repeat(r, c, 0), c, 1); r = np.pad(r, ((0, alto - r.shape[0]), (0, ancho - r.shape[1])), mode="edge")
    puntos = np.clip(r - dist + 0.5, 0, 1) * (r > 0.75)                       # sin puntos fantasma en el fondo
    _RET[k] = puntos * (0.45 + 0.55 * np.clip(lienzo * 1.25, 0, 1)); return _RET[k]      # el punto también cambia de brillo: conserva los rasgos


def pegar(im, capa, cx, y0, alfa=1.0, col=m.BLANCO):
    h, w = capa.shape; x0 = int(cx - w / 2); ya, yb, xa, xb = max(0, y0), min(im.shape[0], y0 + h), max(0, x0), min(im.shape[1], x0 + w)
    mk = capa[ya - y0:yb - y0, xa - x0:xb - x0, None] * alfa; im[ya:yb, xa:xb] = (im[ya:yb, xa:xb] * (1 - mk) + np.array(col, np.float32) * mk).astype(np.uint8)


def ponentes(f, l, u):
    """34–38 s: Santiago, Cristian y Jaime. u = segundos desde que empieza el tramo. Cada uno entra con un golpe."""
    w, h = TAM[f]; V = f == "9x16"; im = np.zeros((h, w, 3), np.uint8)
    if V and u < 3.0:                                         # en vertical, uno por uno a pantalla completa; al final, los tres
        i = int(u); n, nom, rol = PONENTES[i]; k = u - i; a = sal(k / 0.12)
        pegar(im, retrato(n, 1280, 8), w / 2, int(170 - 14 * (1 - a)), a)
        m.texto(im, nom, w / 2, 1530, 96, 600, m.BLANCO, a); m.texto(im, rol[l], w / 2, 1626, 36, 600, m.TEAL, a, "mm", 0.2)
        m.texto(im, f"0{i + 1} / 03", w / 2, 110, 28, 600, (150, 150, 150), a, "mm", 0.2)
        if k < 0.07: im = np.clip(im.astype(np.float32) + 70 * (1 - k / 0.07), 0, 255).astype(np.uint8)
    else:
        alto, y0, cols, tn, tr, yn, yr = (480, 560, (190, 540, 890), 38, 20, 1090, 1140) if V else (760, 70, (330, 960, 1590), 58, 27, 880, 946)
        for i, (n, nom, rol) in enumerate(PONENTES):
            k = u - (0 if V else i)
            if k < 0: continue
            a = sal(k / 0.12); pegar(im, retrato(n, alto, 4 if V else 6), cols[i], int(y0 - 10 * (1 - a)), a)
            if V:
                nn = nom.split(" "); m.texto(im, nn[0], cols[i], yn, tn, 600, m.BLANCO, a); m.texto(im, nn[1], cols[i], yn + 44, tn, 600, m.BLANCO, a); m.texto(im, rol[l], cols[i], yr + 34, tr, 600, m.TEAL, a, "mm", 0.14)
            else: m.texto(im, nom, cols[i], yn, tn, 600, m.BLANCO, a); m.texto(im, rol[l], cols[i], yr, tr, 600, m.TEAL, a, "mm", 0.2)
            if not V and k < 0.07: im = np.clip(im.astype(np.float32) + 55 * (1 - k / 0.07), 0, 255).astype(np.uint8)
    return m.grano(im, int(u * FPS), 4.0) if not V else im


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


def version(f, carpeta, logo):
    lv, l = VERSIONES[carpeta]; w, h = TAM[f]; V = f == "9x16"; subs = subtitulos(lv, l); suf = "" if logo else "-sin-logo-consulado"; (OUT / carpeta).mkdir(exist_ok=True)
    final = OUT / carpeta / f"they-built-anyway-{f}{suf}.mp4"; cap = cv2.VideoCapture(str(TMP / f"pelicula_{lv}.mp4"))
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-", "-i", str(TMP / f"mezcla_{lv}.wav"),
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
        elif t < PON:
            im = ponentes(f, l, t - FIN)
            for a, b, tx in subs:                                    # «Come meet the people building it.» va sobre los retratos
                if a <= t < b: m.texto(im, tx, w / 2, 1024 if not V else 1770, 42 if not V else 36, 500, m.BLANCO, sal((t - a) / 0.12) * (1 - sal((t - b + 0.14) / 0.14)) * 0.96, "mm")
        else: im = cierre(f, l, logo, t - PON)
        ff.stdin.write(np.ascontiguousarray(im).tobytes())
    ff.stdin.close(); ff.wait(); cap.release()
    if logo and lv == l: sh("ffmpeg", "-y", "-v", "error", "-ss", "9.7", "-i", final, "-frames:v", "1", "-q:v", "2", "-map_metadata", "-1", OUT / f"portada-{f}-{l}.jpg")   # el título grande
    print("listo:", final, flush=True)


def tira():
    for c in VERSIONES:
        for f in TAM:
            v = OUT / c / f"they-built-anyway-{f}.mp4"
            if v.exists(): sh("ffmpeg", "-v", "error", "-y", "-i", v, "-vf", f"fps=2,scale={'320:180' if f == '16x9' else '180:320'},tile=11x8", "-frames:v", "1", TMP / f"tira_{f}_{c}.jpg")


if __name__ == "__main__":
    a = sys.argv[1:]; cmd = a[0] if a else "todo"
    if cmd == "audio":
        for lv in ([x for x in a if x in ("en", "es")] or ["en", "es"]): audio(lv)
    elif cmd == "tira": tira()
    else:
        fs = [x for x in a if x in TAM] or list(TAM); cs = [x for x in a if x in VERSIONES] or list(VERSIONES)
        for lv in {VERSIONES[c][0] for c in cs}:
            if not (TMP / f"mezcla_{lv}.wav").exists(): audio(lv)
        for c in cs:
            for f in fs: version(f, c, "sinlogo" not in a)
