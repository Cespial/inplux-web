"""Tratamientos de imagen de «They built anyway». Todo opera sobre cuadros BGR uint8 de 1920×1080.

Ninguno cambia la geometría de una toma real (regla de la pieza): solo tono, trama, texto encima y transiciones.
Las pantallas de producto sí se inclinan en perspectiva, como un monitor visto de lado; no se estiran.
"""
import math
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

D = Path(__file__).resolve().parent
W, H = 1920, 1080
TEAL = (196, 220, 21)          # #15dcc4 en BGR: el único acento
BLANCO = (245, 245, 245)
FUENTE = str(D / "assets" / "fuentes" / "RethinkSans-VF.ttf")
MONO = "/System/Library/Fonts/Menlo.ttc"


# ---------- tono ----------
def niveles(im, lo, hi):
    """Estira la luz de una toma entre dos valores (medidos una vez por plano, para que no parpadee)."""
    return np.clip((im.astype(np.float32) - lo) * (255.0 / max(30.0, hi - lo)), 0, 255).astype(np.uint8)


def medir_niveles(im):
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); return float(np.percentile(g, 1.5)), float(np.percentile(g, 99.6))


def luma(im): return cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0


def curva(g, contraste=1.25, pivote=0.42):
    """Curva en S suave alrededor de un pivote."""
    return np.clip(pivote + (g - pivote) * contraste, 0, 1) ** 1.05


def mono(im, contraste=1.3, tinte=(1.03, 1.0, 0.97), sat=0.0):
    """Blanco y negro de cine con un tinte frío leve. sat > 0 deja pasar algo del color original."""
    g = curva(luma(im), contraste); out = np.stack([g * tinte[0], g * tinte[1], g * tinte[2]], -1)
    if sat > 0: out = out * (1 - sat) + (im.astype(np.float32) / 255.0) * sat
    return (np.clip(out, 0, 1) * 255).astype(np.uint8)


def color(im, contraste=1.12, sat=0.9):
    """Color contenido para el tramo final."""
    f = im.astype(np.float32) / 255.0; g = f.mean(-1, keepdims=True); f = g + (f - g) * sat
    return (np.clip(0.45 + (f - 0.45) * contraste, 0, 1) * 255).astype(np.uint8)


def umbral(im, t=None, suave=0.05):
    """Blanco y negro duro, como una fotocopia. El corte se adapta a la mediana de la toma."""
    g = cv2.GaussianBlur(luma(im), (0, 0), 1.2); t = float(np.median(g)) * 1.05 if t is None else t
    m = np.clip((g - t) / suave + 0.5, 0, 1); return cv2.cvtColor((m * 255).astype(np.uint8), cv2.COLOR_GRAY2BGR)


_TRAMA = {}
def trama(im, celda=12, fondo=0.0, tinta=BLANCO):
    """Trama de puntos: un punto por celda, de radio proporcional a la luz."""
    if celda not in _TRAMA:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); c = celda
        _TRAMA[celda] = np.hypot((xx % c) - (c - 1) / 2, (yy % c) - (c - 1) / 2)
    c = celda; g = curva(luma(im), 1.35); p = cv2.resize(g, (W // c, H // c), interpolation=cv2.INTER_AREA)
    r = np.sqrt(p) * c * 0.66; r = np.repeat(np.repeat(r, c, 0), c, 1)
    r = np.pad(r, ((0, H - r.shape[0]), (0, W - r.shape[1])), mode="edge")
    m = np.clip(r - _TRAMA[c] + 0.5, 0, 1)[..., None]
    out = fondo * 255 + m * (np.array(tinta, np.float32) - fondo * 255); return out.astype(np.uint8)


_ASCII = {}
def ascii_(im, cw=14, ch=24, mezcla=0.28, tinta=BLANCO):
    """Caracteres según la luz de cada celda, encima de la toma oscurecida."""
    if (cw, ch) not in _ASCII:
        chars = " .:-=+*#%@"; f = ImageFont.truetype(MONO, int(ch * 0.82)); tiles = []
        for c in chars:
            t = Image.new("L", (cw, ch), 0); ImageDraw.Draw(t).text((cw // 2, ch // 2), c, font=f, fill=255, anchor="mm"); tiles.append(np.asarray(t, np.float32) / 255.0)
        _ASCII[(cw, ch)] = np.stack(tiles)
    atlas = _ASCII[(cw, ch)]; gw, gh = W // cw, H // ch
    g = curva(luma(im), 1.4); p = cv2.resize(g, (gw, gh), interpolation=cv2.INTER_AREA)
    idx = np.clip((p * (len(atlas) - 1)).round().astype(int), 0, len(atlas) - 1)
    m = atlas[idx].transpose(0, 2, 1, 3).reshape(gh * ch, gw * cw); m = np.pad(m, ((0, H - m.shape[0]), (0, W - m.shape[1])))
    base = mono(im, 1.2).astype(np.float32) * mezcla
    out = base + m[..., None] * np.array(tinta, np.float32) * (0.35 + 0.65 * cv2.resize(p, (W, H))[..., None]); return np.clip(out, 0, 255).astype(np.uint8)


# ---------- acabado ----------
_VIN = None
def vineta(im, fuerza=0.42):
    global _VIN
    if _VIN is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d = np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2)); _VIN = np.clip(1 - (d / 1.42) ** 2.6, 0, 1)[..., None]
    return (im.astype(np.float32) * (1 - fuerza + fuerza * _VIN)).astype(np.uint8)


_RNG = np.random.default_rng(7); _GRANO = [(_RNG.normal(0, 1, (H // 2, W // 2)).astype(np.float32)) for _ in range(8)]
def grano(im, n, fuerza=7.0):
    g = cv2.resize(_GRANO[n % 8], (W, H), interpolation=cv2.INTER_LINEAR)
    if (n // 8) % 2: g = g[::-1]
    if (n // 16) % 2: g = g[:, ::-1]
    return np.clip(im.astype(np.float32) + g[..., None] * fuerza, 0, 255).astype(np.uint8)


def acercar(im, k, cx=W / 2, cy=H / 2):
    """Acercamiento parejo alrededor de un punto (k ≥ 1). No deforma."""
    if abs(k - 1) < 1e-4: return im
    M = np.array([[k, 0, cx * (1 - k)], [0, k, cy * (1 - k)]], np.float32); return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)


def barrido(im, fuerza):
    """Desenfoque de acercamiento para las transiciones (fuerza 0–1)."""
    if fuerza <= 0.01: return im
    acc = np.zeros((H, W, 3), np.float32); n = 7
    for i in range(n): acc += acercar(im, 1 + fuerza * 0.35 * i / (n - 1)).astype(np.float32)
    return np.clip(acc / n * (1 + 0.35 * fuerza), 0, 255).astype(np.uint8)


def fundir(a, b, k): return cv2.addWeighted(a, 1 - k, b, k, 0) if 0 < k < 1 else (a if k <= 0 else b)


# ---------- texto ----------
_TXT = {}
def parche(txt, tam, peso=600, color=BLANCO, espaciado=0.0, fuente=FUENTE):
    """Texto como parche BGRA en caché."""
    k = (txt, tam, peso, color, espaciado, fuente)
    if k not in _TXT:
        f = ImageFont.truetype(fuente, tam)
        if fuente == FUENTE: f.set_variation_by_axes([peso])
        if espaciado:
            anchos = [f.getlength(c) + espaciado * tam for c in txt]; w = int(sum(anchos)) + 8
        else: w = int(f.getlength(txt)) + 8
        asc, desc = f.getmetrics(); h = asc + desc + 8; im = Image.new("L", (w, h), 0); d = ImageDraw.Draw(im)
        if espaciado:
            x = 4
            for c, a in zip(txt, anchos): d.text((x, 4), c, font=f, fill=255); x += a
        else: d.text((4, 4), txt, font=f, fill=255)
        _TXT[k] = (np.asarray(im, np.float32) / 255.0, np.array(color, np.float32))
    return _TXT[k]


def texto(im, txt, x, y, tam, peso=600, color=BLANCO, alfa=1.0, ancla="mm", espaciado=0.0, fuente=FUENTE, sombra=0.0):
    """Dibuja texto sobre el cuadro (ancla: l/m/r + t/m/b)."""
    if alfa <= 0.003 or not txt: return im
    a, col = parche(txt, tam, peso, color, espaciado, fuente); h, w = a.shape
    x0 = int(round(x - (0 if ancla[0] == "l" else w / 2 if ancla[0] == "m" else w))); y0 = int(round(y - (0 if ancla[1] == "t" else h / 2 if ancla[1] == "m" else h)))
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(im.shape[1], x0 + w), min(im.shape[0], y0 + h)
    if xb <= xa or yb <= ya: return im
    rec = a[ya - y0:yb - y0, xa - x0:xb - x0]; m = rec[..., None] * alfa; zona = im[ya:yb, xa:xb].astype(np.float32)
    if sombra: zona *= 1 - np.clip(cv2.GaussianBlur(rec, (0, 0), 6) * sombra * alfa, 0, 1)[..., None]
    im[ya:yb, xa:xb] = (zona * (1 - m) + col * m).astype(np.uint8); return im


# ---------- recuadros con seguimiento ----------
class Seguidor:
    """Sigue unos pocos puntos con flujo óptico y dibuja recuadros finos con etiqueta, como una lectura de máquina."""
    def __init__(self, n=3, zona=(0.12, 0.15, 0.88, 0.85), semilla=1):
        self.n, self.zona, self.prev, self.pts, self.rng = n, zona, None, None, np.random.default_rng(semilla); self.tam = None

    def paso(self, im):
        g = cv2.cvtColor(cv2.resize(im, (W // 2, H // 2)), cv2.COLOR_BGR2GRAY)
        if self.pts is None:
            x0, y0, x1, y1 = [int(v * s) for v, s in zip(self.zona, (W // 2, H // 2, W // 2, H // 2))]
            mask = np.zeros_like(g); mask[y0:y1, x0:x1] = 255
            c = cv2.goodFeaturesToTrack(g, self.n * 6, 0.02, 150, mask=mask)
            c = c[:, 0][: self.n] if c is not None else self.rng.uniform((x0, y0), (x1, y1), (self.n, 2))
            self.pts = c.astype(np.float32).reshape(-1, 1, 2); self.tam = [(int(self.rng.integers(90, 190)), int(self.rng.integers(70, 130))) for _ in range(len(self.pts))]
        else:
            nuevos, st, _ = cv2.calcOpticalFlowPyrLK(self.prev, g, self.pts, None, winSize=(31, 31), maxLevel=3)
            ok = st[:, 0] == 1; self.pts[ok] = nuevos[ok]
        self.prev = g; return [(float(p[0, 0]) * 2, float(p[0, 1]) * 2) for p in self.pts]

    def dibujar(self, im, etiquetas=(), alfa=1.0, col=TEAL, ref=None):
        pts = self.paso(im if ref is None else ref)              # se sigue la toma sin tratar
        if alfa <= 0.01: return im
        capa = im.copy()
        for i, (x, y) in enumerate(pts):
            w, h = self.tam[i]; a, b = (int(x - w / 2), int(y - h / 2)), (int(x + w / 2), int(y + h / 2))
            cv2.rectangle(capa, a, b, col, 2, cv2.LINE_AA); L = 18
            for (px, py), (sx, sy) in zip([a, (b[0], a[1]), b, (a[0], b[1])], [(1, 1), (-1, 1), (-1, -1), (1, -1)]):
                cv2.line(capa, (px, py), (px + sx * L, py), col, 4, cv2.LINE_AA); cv2.line(capa, (px, py), (px, py + sy * L), col, 4, cv2.LINE_AA)
            et = etiquetas[i] if i < len(etiquetas) else ""
            if et: texto(capa, et, a[0], a[1] - 8, 27, 700, col, 1.0, "lb", 0.06)
        return fundir(im, capa, alfa)


# ---------- la Tierra de noche ----------
class Globo:
    """Proyección ortográfica de la imagen nocturna de la NASA (Black Marble) sobre una esfera."""
    def __init__(self, ruta, ancho=8192):
        t = cv2.imread(str(ruta)); self.tex = cv2.resize(t, (ancho, ancho // 2), interpolation=cv2.INTER_AREA); self.tw, self.th = ancho, ancho // 2
        self.yy, self.xx = np.mgrid[0:H, 0:W].astype(np.float32)
        rng = np.random.default_rng(3); self.estrellas = np.zeros((H, W), np.float32)
        for x, y, b in zip(rng.integers(0, W, 420), rng.integers(0, H, 420), rng.uniform(0.15, 0.9, 420)): self.estrellas[y, x] = b
        self.estrellas = cv2.GaussianBlur(self.estrellas, (0, 0), 0.9) * 2.2

    def cuadro(self, lon0, lat0, radio, cx=W / 2, cy=H / 2, luz=1.0):
        x = (self.xx - cx) / radio; y = -(self.yy - cy) / radio; r2 = x * x + y * y; dentro = r2 < 1.0; z = np.sqrt(np.clip(1 - r2, 0, 1))
        la0 = math.radians(lat0); c, s = math.cos(la0), math.sin(la0)
        y2 = y * c + z * s; z2 = -y * s + z * c                       # inclinación hacia la latitud de interés
        lat = np.arcsin(np.clip(y2, -1, 1)); lon = np.arctan2(x, z2) + math.radians(lon0)
        mx = ((lon / (2 * math.pi) + 0.5) % 1.0) * self.tw; my = (0.5 - lat / math.pi) * self.th
        im = cv2.remap(self.tex, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP).astype(np.float32)
        im = np.clip((im / 255.0) ** 0.7 * 2.1 * luz, 0, 1) * (0.35 + 0.65 * z[..., None]) * dentro[..., None]
        borde = np.clip(1 - np.abs(np.sqrt(r2) - 1.0) / 0.035, 0, 1) ** 2 * 0.55 + np.clip(1 - np.abs(np.sqrt(r2) - 1.0) / 0.14, 0, 1) ** 2 * 0.16
        halo = borde[..., None] * np.array([1.0, 0.72, 0.42], np.float32) * np.clip(0.25 + (x * -0.5 + y * 0.6), 0.05, 1)[..., None]
        fondo = (self.estrellas * (~dentro))[..., None] * np.array([1.0, 0.95, 0.9], np.float32)
        return (np.clip(im + halo + fondo, 0, 1) * 255).astype(np.uint8)


# ---------- pantallas de producto ----------
def oscuro(pantalla, invertir=False):
    """Deja una captura de producto en monocromo oscuro; las interfaces claras se invierten de luz (la forma no cambia)."""
    g = cv2.cvtColor(pantalla, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
    if invertir: g = 1 - g
    lo, hi = np.percentile(g, 40), np.percentile(g, 99.7)        # el fondo queda negro y el texto, claro
    g = np.clip((g - lo) / max(0.05, hi - lo) * 1.12, 0, 1) ** 0.62; return cv2.cvtColor((g * 255).astype(np.uint8), cv2.COLOR_GRAY2BGR)


def inclinar(src, foco=(0.5, 0.5), zoom=1.0, rx=0.0, ry=0.0, rz=0.0, desp=(0.0, 0.0), f=2.4, sal=(W, H)):
    """Pone una pantalla plana en el espacio (giros en grados) y la proyecta con perspectiva sobre el cuadro.
    `foco` es el punto de la pantalla (0–1) que queda en el centro; devuelve la imagen y la máscara de cobertura."""
    sh, sw = src.shape[:2]; asp = sh / sw; Wd, Hd = sal
    esq = np.array([[-1, -asp, 0], [1, -asp, 0], [1, asp, 0], [-1, asp, 0]], np.float64)
    esq[:, 0] -= (foco[0] - 0.5) * 2; esq[:, 1] -= (foco[1] - 0.5) * 2 * asp; esq *= zoom
    ax, ay, az = map(math.radians, (rx, ry, rz))
    Rx = np.array([[1, 0, 0], [0, math.cos(ax), -math.sin(ax)], [0, math.sin(ax), math.cos(ax)]])
    Ry = np.array([[math.cos(ay), 0, math.sin(ay)], [0, 1, 0], [-math.sin(ay), 0, math.cos(ay)]])
    Rz = np.array([[math.cos(az), -math.sin(az), 0], [math.sin(az), math.cos(az), 0], [0, 0, 1]])
    p = esq @ (Rz @ Ry @ Rx).T; k = f / (f + p[:, 2]); u = p[:, 0] * k + desp[0]; v = p[:, 1] * k + desp[1]
    dst = np.stack([Wd / 2 + u * Wd / 2, Hd / 2 + v * Wd / 2], 1).astype(np.float32)
    Hm = cv2.getPerspectiveTransform(np.array([[0, 0], [sw, 0], [sw, sh], [0, sh]], np.float32), dst)
    out = cv2.warpPerspective(src, Hm, (Wd, Hd), flags=cv2.INTER_AREA if zoom < 1.2 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    m = cv2.warpPerspective(np.full((sh, sw), 255, np.uint8), Hm, (Wd, Hd), flags=cv2.INTER_LINEAR)
    return out, m.astype(np.float32) / 255.0


_DOF = {}
def profundidad(im, eje="x", foco=0.42, ancho=0.2, sigma=9.0):
    """Poca profundidad de campo: nítido en una franja, desenfocado hacia los lados."""
    k = (eje, foco, ancho)
    if k not in _DOF:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); c = xx / W if eje == "x" else yy / H
        _DOF[k] = np.clip((np.abs(c - foco) - ancho) / 0.3, 0, 1)[..., None]
    b = cv2.GaussianBlur(im, (0, 0), sigma); m = _DOF[k]; return (im.astype(np.float32) * (1 - m) + b.astype(np.float32) * m).astype(np.uint8)


# ---------- partículas → símbolo de INPLUX ----------
class Particulas:
    """Un anillo de puntos que gira y se ordena en las tres barras del símbolo de INPLUX (la tercera, en teal)."""
    BARRAS = [(8, 57, 42, 13), (29, 39, 42, 13), (50, 21, 42, 13)]

    def __init__(self, n=9000, tam=260, cx=W / 2, cy=330, semilla=5):
        r = np.random.default_rng(semilla); k = tam / 100.0; pts, grupo = [], []
        for g, (x, y, w, h) in enumerate(self.BARRAS):
            m = n // 3; px = r.uniform(x, x + w, m * 2); py = r.uniform(y, y + h, m * 2); rad = h / 2
            cxl, cxr, cyy = x + rad, x + w - rad, y + rad                      # extremos redondeados
            ok = ((px >= cxl) & (px <= cxr)) | (np.hypot(px - np.clip(px, cxl, cxr), py - cyy) <= rad)
            pts.append(np.stack([px[ok][:m], py[ok][:m]], 1)); grupo += [g] * len(pts[-1])
        self.dest = (np.concatenate(pts) - 50.0) * k + np.array([cx, cy]); self.grupo = np.array(grupo); self.n = len(self.dest)
        self.ang = r.uniform(0, 2 * math.pi, self.n); self.rad = 300 + r.normal(0, 42, self.n); self.vel = r.uniform(0.5, 1.1, self.n)
        self.ret = r.uniform(0, 0.45, self.n); self.cx, self.cy = cx, cy; self.fase = r.uniform(0, 6.28, self.n)

    def cuadro(self, t, dur=1.6):
        """t en segundos desde que arranca; a los `dur` s el símbolo está formado."""
        a = self.ang + t * 1.5 * self.vel; rr = self.rad * (1 + 0.05 * np.sin(t * 3 + self.fase))
        ori = np.stack([self.cx + np.cos(a) * rr, self.cy + np.sin(a) * rr * 0.92], 1)
        k = np.clip((t / dur - self.ret) / (1 - 0.45), 0, 1); k = 1 - (1 - k) ** 3
        p = ori + (self.dest - ori) * k[:, None] + (1 - k)[:, None] * 0  # sin ruido extra: el anillo ya vibra
        acc = np.zeros((2, H, W), np.float32); xi = np.clip(p[:, 0].round().astype(int), 0, W - 1); yi = np.clip(p[:, 1].round().astype(int), 0, H - 1)
        teal = self.grupo == 2; np.add.at(acc[0], (yi[~teal], xi[~teal]), 1.0); np.add.at(acc[1], (yi[teal], xi[teal]), 1.0)
        lleno = float(np.clip((t - dur * 0.85) / (dur * 0.5), 0, 1))                 # al final los puntos se funden en barras sólidas
        out = np.zeros((H, W, 3), np.float32)
        for c, col in ((acc[0], np.array(BLANCO, np.float32)), (acc[1], np.array(TEAL, np.float32))):
            fino = cv2.GaussianBlur(c, (0, 0), 1.1 + 1.6 * lleno) * (2.6 + 5.0 * lleno); brillo = cv2.GaussianBlur(c, (0, 0), 9) * 1.3
            out += (np.clip(fino, 0, 1) + np.clip(brillo, 0, 0.5) * (1 - 0.6 * lleno))[..., None] * col
        return np.clip(out, 0, 255).astype(np.uint8)
