"""El círculo constante de «Hay un puesto en la mesa».

Regla de la pieza: la imagen NUNCA se deforma. Cada plano solo se mueve, se escala de forma pareja y, si hace falta, se gira
90° (son tomas cenitales: no tienen «arriba»). Si el círculo no cabe o no cubre el cuadro, el plano se descarta.

    python3 circulo.py reja <archivo> [t]             # un cuadro con rejilla numerada (px de origen) → tmp/reja.jpg
    python3 circulo.py medir [plano]                  # afina el círculo de cada plano y dibuja la comprobación → tmp/medir_<plano>.jpg
    python3 circulo.py extraer [plano] [16x9|9x16]    # cuadros alineados → tmp/planos/<plano>_<formato>/f_%04d.jpg
    python3 circulo.py hoja                           # hoja de control con el círculo guía → tmp/calce_<formato>.jpg
"""
import json, math, subprocess, sys
from pathlib import Path

import cv2
import numpy as np

D = Path(__file__).resolve().parent
ARCH, MJ, TMP = D / "archivo", D / "mj" / "originales", D / "tmp"
FPS = 30
# cuadro, centro del círculo y radio, por formato
FORMATOS = {"16x9": dict(w=1920, h=1080, cx=960, cy=540, r=400), "9x16": dict(w=1080, h=1920, cx=540, cy=880, r=400)}


def ruta(nombre):
    for base in (ARCH, MJ):
        if (base / nombre).exists(): return base / nombre
    raise SystemExit(f"no está {nombre}")


def es_video(p): return p.suffix.lower() in (".mp4", ".mov", ".webm")


def cuadro(p, t=0.0):
    if not es_video(p): return cv2.imread(str(p))
    c = cv2.VideoCapture(str(p)); c.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, im = c.read(); c.release()
    if not ok: raise SystemExit(f"no pude leer {p.name} en {t} s")
    return im


def reja(nombre, t=0.0, ancho=1100):
    im = cuadro(ruta(nombre), t); H, W = im.shape[:2]; k = ancho / W
    v = cv2.resize(im, (ancho, round(H * k)), interpolation=cv2.INTER_AREA); paso = 400 if W > 3000 else 200 if W > 1500 else 100
    for x in range(0, W, paso):
        cv2.line(v, (round(x * k), 0), (round(x * k), v.shape[0]), (255, 255, 0), 1)
        cv2.putText(v, str(x), (round(x * k) + 3, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 255, 255), 1, cv2.LINE_AA)
    for y in range(0, H, paso):
        cv2.line(v, (0, round(y * k)), (v.shape[1], round(y * k)), (255, 255, 0), 1)
        cv2.putText(v, str(y), (3, round(y * k) - 3), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 255, 255), 1, cv2.LINE_AA)
    cv2.imwrite(str(TMP / "reja.jpg"), v, [cv2.IMWRITE_JPEG_QUALITY, 86]); print("reja", nombre, (W, H))


_ANG = np.linspace(0, 2 * np.pi, 240, endpoint=False); _COS, _SIN = np.cos(_ANG), np.sin(_ANG)


def _borde(im, k):
    g = cv2.GaussianBlur(cv2.cvtColor(cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY), (0, 0), 1.6).astype(np.float32)
    return cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3)


def _puntaje(gx, gy, cx, cy, r, arco=None):
    """Qué tan bien cae un círculo sobre un borde: media del gradiente radial a lo largo de la circunferencia."""
    x, y = cx + r * _COS, cy + r * _SIN; h, w = gx.shape
    m = (x >= 1) & (x < w - 2) & (y >= 1) & (y < h - 2)
    if arco is not None: m &= arco
    if m.sum() < 60: return -1.0
    xi, yi = x[m].astype(int), y[m].astype(int)
    rad = np.abs(gx[yi, xi] * _COS[m] + gy[yi, xi] * _SIN[m])
    return float(np.sort(rad)[: int(len(rad) * 0.85)].mean())       # el 15 % más fuerte fuera: manos, brazos, sombras que cruzan


def afinar(im, c, busca=0.06, pasos=3):
    """Afina (cx, cy, r) alrededor de la estimación, buscando el borde circular más marcado. Devuelve (cx, cy, r, puntaje)."""
    cx, cy, r = c; k = min(1.0, 220.0 / r); gx, gy = _borde(im, k); cx, cy, r = cx * k, cy * k, r * k; amp = max(3.0, busca * r)
    mejor = (_puntaje(gx, gy, cx, cy, r), cx, cy, r)
    for _ in range(pasos):
        for dx in np.linspace(-amp, amp, 9):
            for dy in np.linspace(-amp, amp, 9):
                for dr in np.linspace(-amp, amp, 9):
                    p = _puntaje(gx, gy, cx + dx, cy + dy, r + dr)
                    if p > mejor[0]: mejor = (p, cx + dx, cy + dy, r + dr)
        _, cx, cy, r = mejor; amp /= 3.0
    return cx / k, cy / k, r / k, mejor[0]


def planos(): return json.loads((D / "planos.json").read_text())


class Lector:
    """Lee un video hacia adelante y entrega, para cada instante pedido (creciente), el cuadro más cercano."""
    def __init__(self, p, t0):
        self.c = cv2.VideoCapture(str(p)); self.fps = self.c.get(cv2.CAP_PROP_FPS) or 30.0
        self.c.set(cv2.CAP_PROP_POS_MSEC, max(0.0, t0 - 0.5) * 1000); self.t = None; self.im = None; self._lee()
    def _lee(self):
        t = self.c.get(cv2.CAP_PROP_POS_MSEC) / 1000.0; ok, im = self.c.read()
        if ok: self.t, self.im = t, im
        return ok
    def en(self, t):
        while self.t is not None and self.t + 0.5 / self.fps < t:
            if not self._lee(): break
        return self.im
    def cierra(self): self.c.release()


def circulos(nombre, cfg):
    """El círculo de cada cuadro del tramo usado: fijo, o seguido cuadro a cuadro y suavizado si la cámara se mueve. Con caché."""
    p = ruta(cfg["archivo"]); n = int(round(cfg.get("dur", 2.0) * FPS)); t0 = cfg.get("t0", 0.0); c0 = tuple(cfg["circulo"]); vel = cfg.get("vel", 1.0)
    cache = TMP / "circulos" / f"{nombre}.json"; firma = json.dumps([cfg.get(k) for k in ("archivo", "t0", "dur", "circulo", "seguir", "afinar", "vel")])
    if cache.exists():
        d = json.loads(cache.read_text())
        if d["firma"] == firma: return [tuple(c) for c in d["cs"]]
    if not es_video(p) or not cfg.get("seguir"):
        c = afinar(cuadro(p, t0), c0)[:3] if cfg.get("afinar", True) else c0; cs = [tuple(map(float, c))] * n
    else:
        L = Lector(p, t0); cs = []; c = c0
        for i in range(n):
            c = afinar(L.en(t0 + i / FPS * vel), c, busca=0.05 if i == 0 else 0.025, pasos=2)[:3]; cs.append(c)
        L.cierra(); a = np.array(cs, np.float32)
        for j in range(3): a[:, j] = cv2.GaussianBlur(a[:, j].reshape(1, -1), (0, 0), 4, borderType=cv2.BORDER_REPLICATE).ravel()
        cs = [tuple(map(float, f)) for f in a]
    cache.parent.mkdir(parents=True, exist_ok=True); cache.write_text(json.dumps({"firma": firma, "cs": cs})); return cs


def matriz(c, f, giro):
    """Semejanza (escala pareja + traslación, con giro de 90° opcional) que lleva el círculo de origen al del formato."""
    F = FORMATOS[f]; cx, cy, r = c; s = F["r"] / r
    if giro: M = np.array([[0.0, -s, F["cx"] + s * cy], [s, 0.0, F["cy"] - s * cx]])        # 90° a la derecha
    else: M = np.array([[s, 0.0, F["cx"] - s * cx], [0.0, s, F["cy"] - s * cy]])
    return M, s


def cobertura(M, W, H, f):
    """Fracción del cuadro de salida que la imagen de origen no alcanza a cubrir."""
    F = FORMATOS[f]; m = cv2.warpAffine(np.full((H // 8, W // 8), 255, np.uint8), M @ np.diag([8.0, 8.0, 1.0]), (F["w"], F["h"]))
    return float((m < 128).mean())


def extraer(nombre, cfg, f, guia=False, solo=None):
    p = ruta(cfg["archivo"]); F = FORMATOS[f]; n = int(round(cfg.get("dur", 2.0) * FPS)); t0 = cfg.get("t0", 0.0)
    giro = bool(cfg.get("giro", {}).get(f, False)) if isinstance(cfg.get("giro"), dict) else bool(cfg.get("giro")) and f == "9x16"
    cs = circulos(nombre, cfg); sal = TMP / "planos" / f"{nombre}_{f}"; sal.mkdir(parents=True, exist_ok=True)
    cap = Lector(p, t0) if es_video(p) else None; fija = None if cap else cv2.imread(str(p)); peor = 0.0; s = 1.0
    for i in ([solo] if solo is not None else range(n)):
        im = cap.en(t0 + i / FPS * cfg.get("vel", 1.0)) if cap else fija
        if im is None: break
        M, s = matriz(cs[min(i, len(cs) - 1)], f, giro)
        if cfg.get("rota", 0.0):                              # giro lento alrededor del centro del círculo: el círculo no cambia ni de sitio ni de tamaño
            a = math.radians(cfg["rota"] * (i / max(1, n - 1) - 0.5)); co, se = math.cos(a), math.sin(a)
            R = np.array([[co, -se, F["cx"] - co * F["cx"] + se * F["cy"]], [se, co, F["cy"] - se * F["cx"] - co * F["cy"]]]); M = R @ np.vstack([M, [0, 0, 1]])
        out = cv2.warpAffine(im, M, (F["w"], F["h"]), flags=cv2.INTER_AREA if s < 0.8 else cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_CONSTANT)
        if i in (0, n - 1): peor = max(peor, cobertura(M, im.shape[1], im.shape[0], f))
        if guia: cv2.circle(out, (F["cx"], F["cy"]), F["r"], (0, 0, 255), 3, cv2.LINE_AA)
        if solo is not None: return out, dict(escala=round(s, 3), sin_cubrir=round(cobertura(M, im.shape[1], im.shape[0], f), 3), giro=giro)
        cv2.imwrite(str(sal / f"f_{i:04d}.jpg"), out, [cv2.IMWRITE_JPEG_QUALITY, 95])
    if cap: cap.cierra()
    info = dict(cuadros=n, escala=round(s, 3), sin_cubrir=round(peor, 3), giro=giro); print(nombre, f, info, flush=True); return info


def medir(nombre, cfg):
    p = ruta(cfg["archivo"]); n = int(round(cfg.get("dur", 2.0) * FPS)); cs = circulos(nombre, cfg); v = []
    for i in (0, n // 2, n - 1):
        im = cuadro(p, cfg.get("t0", 0.0) + i / FPS * cfg.get("vel", 1.0)) if es_video(p) else cv2.imread(str(p)); cx, cy, r = cs[i]
        cv2.circle(im, (int(cx), int(cy)), int(r), (0, 0, 255), max(3, im.shape[1] // 500), cv2.LINE_AA); v.append(cv2.resize(im, (640, round(640 * im.shape[0] / im.shape[1]))))
    cv2.imwrite(str(TMP / f"medir_{nombre}.jpg"), np.hstack(v), [cv2.IMWRITE_JPEG_QUALITY, 84])
    print(nombre, "círculo inicial", [round(x) for x in cs[0]], "final", [round(x) for x in cs[-1]], flush=True)


def hoja(f):
    P = planos(); ims = []; F = FORMATOS[f]; w, h = (480, 270) if f == "16x9" else (270, 480)
    for nombre, cfg in P.items():
        try: out, info = extraer(nombre, cfg, f, guia=True, solo=int(round(cfg.get("dur", 2.0) * FPS)) // 2)
        except SystemExit as e: print(e); continue
        im = cv2.resize(out, (w, h), interpolation=cv2.INTER_AREA)
        cv2.putText(im, f"{nombre} x{info['escala']} sc{info['sin_cubrir']}", (6, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 2); ims.append(im)
    cols = 4 if f == "16x9" else 7; filas = -(-len(ims) // cols); lienzo = np.full((filas * (h + 6), cols * (w + 6), 3), 255, np.uint8)
    for i, im in enumerate(ims): lienzo[(i // cols) * (h + 6):(i // cols) * (h + 6) + h, (i % cols) * (w + 6):(i % cols) * (w + 6) + w] = im
    cv2.imwrite(str(TMP / f"calce_{f}.jpg"), lienzo, [cv2.IMWRITE_JPEG_QUALITY, 86]); print("hoja", f, lienzo.shape)


if __name__ == "__main__":
    TMP.mkdir(exist_ok=True); cmd = sys.argv[1] if len(sys.argv) > 1 else "hoja"
    if cmd == "reja": reja(sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 0.0)
    elif cmd == "hoja":
        for f in ([a for a in sys.argv[2:] if a in FORMATOS] or list(FORMATOS)): hoja(f)
    else:
        P = planos(); solo = [a for a in sys.argv[2:] if a not in FORMATOS]; fs = [a for a in sys.argv[2:] if a in FORMATOS] or list(FORMATOS)
        for nombre, cfg in P.items():
            if solo and nombre not in solo: continue
            if cmd == "medir": medir(nombre, cfg)
            else:
                for f in fs: extraer(nombre, cfg, f)
