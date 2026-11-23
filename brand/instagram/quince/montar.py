"""Reel «15x» (1080 × 1920, 30 cuadros por segundo): video real de fondo, tenue y en duotono, bajo el texto animado de escena.html.

    python3 montar.py hoja [es|en]      # revision/hoja-de-planos-<idioma>.jpg  (un cuadro por golpe, con la guía de zonas seguras)
    python3 montar.py video [es|en]     # out/15x_<idioma>.mp4  (con audio si existe audio/mezcla_<idioma>.wav)

Capas: fondo (archivo/v_<plano>.mp4 de fondos.py) → graduado y velo → texto (Chromium, fondo transparente) → audio.
Los tiempos salen de tiempos_<idioma>.json (los escribe voz.py); si no existe se usan los PROVISIONAL de este archivo.
Solo se recorta, se mueve y se escala parejo: ninguna toma se deforma.
"""
import json, subprocess, sys
from pathlib import Path
import cv2, numpy as np

D = Path(__file__).parent; A, TMP, OUT, REV, AUD = D / "archivo", D / "tmp", D / "out", D / "revision", D / "audio"
for p in (TMP, OUT, REV, AUD): p.mkdir(exist_ok=True)
W, H, FPS = 1080, 1920, 30
TINTA = np.array([12, 12, 11], np.float32)            # BLACK de la marca
LUZ = np.array([50, 112, 106], np.float32)            # tope del duotono: teal apagado, ~36 % de luminancia
SURCOS = D.parent / "presentacion/mj/originales/mj-surcos-v-0.jpg"   # agro: imagen fija (generada), con acercamiento lento
# plano: (gamma, velo en la zona de texto)  · gamma > 1 oscurece los medios
AJUSTE = {"medellin": (1.15, .52), "pymes": (1.1, .5), "salud": (1.5, .5), "agro": (1.0, .55), "finanzas": (0.95, .5),
          "justicia": (1.3, .5), "gobierno": (1.2, .5), "sala": (1.0, .46), "puente": (1.25, .5),
          "bogota": (1.15, .5), "cdmx": (1.15, .5), "medellin3": (1.15, .5), "pueblo": (1.25, .46), "sf": (1.2, .5), "codigo": (0.9, .36)}
PROVISIONAL = dict(g0=.3, g1=1.0, g2=2.8, g3=3.5, o0=4.6, o1=6.0, w1=7.6, w2=8.8, w3=10.0, w4=11.2, w5=12.4, e0=13.8, e1=15.2, e2=16.2,
                   b0=18.6, b1=19.6, p0=22.4, p1=23.8, c0=25.6, c1=26.8, c2=27.5, c3=28.2, c4=29.5, c5=30.1, fin=32.5)   # hasta que exista la voz
ESCALA0 = W / 1152                                     # el fondo trae 6,7 % de margen para el acercamiento


def cues(lang):
    f = D / f"tiempos_{lang}.json"
    if f.exists(): return json.loads(f.read_text())["cues"]
    return dict(PROVISIONAL)


def planos(C):
    """Tramos de fondo: (inicio, fin, plano). El fondo corta con las ideas: tres ciudades en el giro, un plano por sector."""
    m = (C["o0"] + C["o1"]) / 2
    return [(0, C["o0"], "medellin"), (C["o0"], m, "bogota"), (m, C["o1"], "cdmx"), (C["o1"], C["w1"], "medellin3"),
            (C["w1"], C["w2"], "pymes"), (C["w2"], C["w3"], "salud"), (C["w3"], C["w4"], "agro"), (C["w4"], C["w5"], "finanzas"), (C["w5"], C["e0"], "justicia"),
            (C["e0"], C["e2"], "gobierno"), (C["e2"], C["b0"], "pueblo"), (C["b0"], C["p0"], "sf"),
            (C["p0"], C["p1"], "codigo"), (C["p1"], C["c0"], "sala"), (C["c0"], C["fin"], "puente")]


class Fondo:
    """Lee un plano cuadro a cuadro y lo entrega graduado."""
    _velo = None

    def __init__(self, nombre):
        self.n = nombre; self.g, self.v = AJUSTE[nombre]; self.k = -1; self.cuadro = None
        if nombre == "agro":
            im = cv2.imread(str(SURCOS)); s = 1152 / im.shape[1]; im = cv2.resize(im, (1152, round(im.shape[0] * s)), interpolation=cv2.INTER_AREA)
            y = (im.shape[0] - 2048) // 2; self.fijo = im[y:y + 2048]; self.cap = None; ref = self.fijo
        else:
            self.fijo = None; self.cap = cv2.VideoCapture(str(A / f"v_{nombre}.mp4")); ok, ref = self.cap.read(); self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
        g = cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY).astype(np.float32)
        self.lo, self.hi = np.percentile(g, 1.5), np.percentile(g, 99)

    def leer(self, k):
        if self.fijo is not None: return self.fijo
        while self.k < k:
            ok, c = self.cap.read()
            if not ok: break                                  # si el plano se acaba se queda en el último cuadro
            self.cuadro = c; self.k += 1
        return self.cuadro

    def cuadro_graduado(self, tau, rng, dur=6.0):
        src = self.leer(int(round(tau * FPS)))
        s = ESCALA0 + (1 - ESCALA0) * min(1.0, tau / max(dur, 1.0)) * (1.0 if dur < 5 else .7)   # acercamiento parejo: los planos cortos avanzan más rápido
        M = np.float32([[s, 0, W / 2 - s * 1152 / 2], [0, s, H / 2 - s * 2048 / 2]])
        im = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_AREA if s < .97 else cv2.INTER_LINEAR)
        g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
        g = np.clip((g - self.lo) / max(1.0, self.hi - self.lo), 0, 1) ** self.g
        g *= velo(self.v)
        g += rng.normal(0, .012, g.shape).astype(np.float32)                           # grano leve
        return TINTA + np.clip(g, 0, 1)[..., None] * (LUZ - TINTA)                     # RGB float


def velo(v, _c={}):
    """Más oscuro donde va el texto (y 250–1500); abajo el video respira."""
    if v not in _c:
        y = np.arange(H, dtype=np.float32)[:, None]; x = np.arange(W, dtype=np.float32)[None, :]
        k = np.clip((y - 1330) / 520, 0, 1); k = k * k * (3 - 2 * k)
        base = v + (1 - v) * .8 * k
        vin = 1 - .22 * (((x - W / 2) / (W / 2)) ** 2) - .1 * np.clip((300 - y) / 300, 0, 1)
        _c[v] = (base * vin).astype(np.float32)
    return _c[v]


class Texto:
    def __init__(self, lang, C):
        from playwright.sync_api import sync_playwright
        self.pw = sync_playwright().start(); self.b = self.pw.chromium.launch()
        self.pg = self.b.new_page(viewport={"width": W, "height": H})
        self.pg.goto((D / "escena.html").as_uri() + f"?lang={lang}"); self.pg.wait_for_function("window.LISTO === true")
        self.pg.evaluate(f"window.CUES = {json.dumps(C)}")

    def cuadro(self, t):
        self.pg.evaluate(f"ir({t})")
        png = self.pg.screenshot(omit_background=True, type="png")
        return cv2.cvtColor(cv2.imdecode(np.frombuffer(png, np.uint8), cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA)

    def cerrar(self): self.b.close(); self.pw.stop()


def componer(fondo_rgb, texto_rgba):
    a = texto_rgba[..., 3:4].astype(np.float32) / 255
    return np.clip(fondo_rgb * (1 - a) + texto_rgba[..., :3].astype(np.float32) * a, 0, 255).astype(np.uint8)


def en(t, P):
    for i, f, n in P:
        if i <= t < f: return n, t - i, f - i
    return P[-1][2], t - P[-1][0], P[-1][1] - P[-1][0]


def hoja(lang):
    C = cues(lang); P = planos(C); tx = Texto(lang, C); rng = np.random.default_rng(7); F = {}
    golpes = [("gancho", C["o0"] - .4), ("giro", C["w1"] - .3), ("pymes", C["w2"] - .15), ("salud", C["w3"] - .15), ("agro", C["w4"] - .15),
              ("finanzas", C["w5"] - .15), ("justicia", C["e0"] - .25), ("gobierno", C["b0"] - .4), ("bahia", C["p0"] - .4), ("quienes", C["c0"] - .3), ("cierre", C["fin"] - .6)]
    celdas = []
    for nombre, t in golpes:
        n, tau, d = en(t, P); F.setdefault(n, Fondo(n))
        im = componer(F[n].cuadro_graduado(tau, rng, d), tx.cuadro(t))
        cv2.imwrite(str(REV / f"plano_{lang}_{len(celdas) + 1:02d}_{nombre}.jpg"), cv2.cvtColor(im, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 93])
        g = im.copy()                                           # guía: lo que tapa la interfaz de Instagram
        for y0, y1 in ((0, 220), (1500, H)): g[y0:y1] = (g[y0:y1] * .55 + np.array([120, 30, 30]) * .45).astype(np.uint8)
        g[1100:1500, 950:] = (g[1100:1500, 950:] * .55 + np.array([120, 30, 30]) * .45).astype(np.uint8)
        g = cv2.resize(g, (432, 768), interpolation=cv2.INTER_AREA)
        cv2.putText(g, f"{nombre} {t:.1f}s", (12, 28), cv2.FONT_HERSHEY_SIMPLEX, .7, (255, 255, 255), 2, cv2.LINE_AA)
        celdas.append(g)
    tx.cerrar()
    fila = lambda cs: np.hstack(cs + [np.zeros_like(cs[0])] * (6 - len(cs)))
    sheet = np.vstack([fila(celdas[:6]), fila(celdas[6:])])
    out = REV / f"hoja-de-planos-{lang}.jpg"; cv2.imwrite(str(out), cv2.cvtColor(sheet, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90]); print(out)


def video(lang):
    C = cues(lang); P = planos(C); tx = Texto(lang, C); rng = np.random.default_rng(7); F = {}; n_c = int(round(C["fin"] * FPS))
    mudo = TMP / f"mudo_{lang}.mp4"
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-preset", "slow", "-crf", "12", "-maxrate", "20M", "-bufsize", "36M", "-pix_fmt", "yuv420p",
                            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", str(mudo)], stdin=subprocess.PIPE)
    for k in range(n_c):
        t = k / FPS; n, tau, d = en(t, P); F.setdefault(n, Fondo(n))
        im = componer(F[n].cuadro_graduado(tau, rng, d), tx.cuadro(t))
        if t > C["fin"] - .35: im = (im * max(0.0, (C["fin"] - t) / .35) + TINTA * (1 - max(0.0, (C["fin"] - t) / .35))).astype(np.uint8)
        enc.stdin.write(im.tobytes())
        if k % 90 == 0: print(f"  {t:5.1f} s", flush=True)
    enc.stdin.close(); enc.wait(); tx.cerrar()
    out = OUT / f"15x_{lang}.mp4"; mez = AUD / f"mezcla_{lang}.wav"
    if mez.exists():
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mudo, "-i", mez, "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
                        "-shortest", "-map_metadata", "-1", "-bsf:v", "filter_units=remove_types=6",
                        "-fflags", "+bitexact", "-flags:v", "+bitexact", "-flags:a", "+bitexact", "-movflags", "+faststart", out], check=True)   # sin rastros del codificador
    else:
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mudo, "-c", "copy", "-map_metadata", "-1", out], check=True); print("  (sin audio: falta", mez.name + ")")
    print(out)


if __name__ == "__main__":
    que = sys.argv[1] if len(sys.argv) > 1 else "hoja"; lang = sys.argv[2] if len(sys.argv) > 2 else "es"
    {"hoja": hoja, "video": video}[que](lang)
