"""La onda canónica de «Mañana / Amanhã» y la alineación de cada plano a ella.

    python3 onda.py reja mj-rio-h-2.jpg      # la imagen con rejilla numerada (px de origen) → tmp/reja.jpg
    python3 onda.py alinear [plano] [16x9|9x16]   # planos.json → assets/planos/<plano>_<formato>.jpg + tmp/alin_*.jpg
    python3 onda.py hoja                     # hoja de control: todos los planos con la onda en rojo → tmp/calce.jpg

La onda es una virgulilla con colas planas: u ∈ [0, 1] a lo largo de la onda; fuera de ese tramo la línea sigue
nivelada hasta los bordes (así un río o una carretera pueden cruzar el cuadro entero). y crece hacia abajo.

Alineación en dos pasos: (1) semejanza que lleva el inicio y el fin de la onda natural a los de la canónica;
(2) ajuste fino por columnas: se rastrea la curva real y cada columna se desplaza en vertical lo que le falta,
con un peso que decae al alejarse de la onda para no deformar el resto de la imagen.
"""
import json, math, sys
from pathlib import Path

import cv2
import numpy as np

D = Path(__file__).resolve().parent
O, A, TMP = D / "mj" / "originales", D / "assets", D / "tmp"
FORMATOS = {  # ancho, alto, centro x, centro y, largo de la onda, amplitud
    "16x9": dict(w=1920, h=1080, cx=960, cy=540, L=1500, A=160),
    # En vertical la onda va de pie: se alinea en un cuadro acostado (1920 × 1080) y al final se gira 90° a la derecha.
    "9x16": dict(w=1920, h=1080, cx=930, cy=540, L=1300, A=140, gira=True),
}
_u = np.linspace(0, 1, 4001); G_MAX = float((np.sin(2 * np.pi * _u) * np.sin(np.pi * _u) ** 0.6).max())


def g(u):
    """Perfil de la virgulilla: cresta a la izquierda, valle a la derecha, colas planas. Vale 0 fuera de [0, 1]."""
    u = np.asarray(u, dtype=float); d = np.clip(u, 0, 1)
    return np.where((u > 0) & (u < 1), np.sin(2 * np.pi * d) * np.sin(np.pi * d) ** 0.6 / G_MAX, 0.0)


def y_de_x(x, f):
    c = FORMATOS[f]; return c["cy"] - c["A"] * g((np.asarray(x, dtype=float) - (c["cx"] - c["L"] / 2)) / c["L"])


def svg_d(f, n=240):
    c = FORMATOS[f]; x = np.linspace(c["cx"] - c["L"] / 2, c["cx"] + c["L"] / 2, n)
    return "M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in zip(x, y_de_x(x, f)))


def abrir(archivo, espejo="", gira=False):
    im = cv2.imread(str(O / archivo))
    if gira: im = cv2.rotate(im, cv2.ROTATE_90_COUNTERCLOCKWISE)   # lo de arriba pasa a la izquierda
    if "h" in espejo: im = im[:, ::-1]
    if "v" in espejo: im = im[::-1]
    return np.ascontiguousarray(im)


def reja(archivo, espejo="", ancho=1100, gira=False):
    im = abrir(archivo, espejo, gira); H, W = im.shape[:2]; k = ancho / W
    v = cv2.resize(im, (ancho, round(H * k)), interpolation=cv2.INTER_AREA)
    paso = 200 if W > 2200 else 100 if W < 1200 else 200
    for x in range(0, W, paso):
        cv2.line(v, (round(x * k), 0), (round(x * k), v.shape[0]), (255, 255, 0), 1)
        cv2.putText(v, str(x), (round(x * k) + 3, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 255, 255), 1, cv2.LINE_AA)
    for y in range(0, H, paso):
        cv2.line(v, (0, round(y * k)), (v.shape[1], round(y * k)), (255, 255, 0), 1)
        cv2.putText(v, str(y), (3, round(y * k) - 3), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 255, 255), 1, cv2.LINE_AA)
    cv2.imwrite(str(TMP / "reja.jpg"), v, [cv2.IMWRITE_JPEG_QUALITY, 86]); print("reja", archivo, (W, H))


def rastrear(gris, xs, y_ini, tipo, radio):
    """Para cada columna busca la curva real cerca de y_ini: un borde, una línea clara o una oscura."""
    H = gris.shape[0]; ys = np.empty(len(xs)); prev = None
    for i, (x, y0) in enumerate(zip(xs, y_ini)):
        if prev is not None: y0 = 0.5 * y0 + 0.5 * prev
        a, b = int(max(2, y0 - radio)), int(min(H - 3, y0 + radio))
        col = gris[a:b + 1, int(x)].astype(np.float32)
        if len(col) < 5: ys[i] = y0; continue
        peso = np.exp(-((np.arange(a, b + 1) - y0) / (0.8 * radio)) ** 2)     # prefiere lo cercano a la estimación
        if tipo == "borde": v = np.abs(np.gradient(col)) * peso
        elif tipo in ("banda", "bandaclara"):                   # centro de una franja ancha, oscura o clara
            medio = 0.5 * (col.min() + col.max()); m = ((col < medio) if tipo == "banda" else (col > medio)) * peso
            if m.sum() > 0: ys[i] = a + float((np.arange(len(col)) * m).sum() / m.sum()); prev = ys[i]; continue
            v = (col.max() - col) * peso
        elif tipo == "clara": v = (col - col.min()) * peso
        else: v = (col.max() - col) * peso
        ys[i] = a + int(np.argmax(v)); prev = ys[i]
    k = 9; med = np.array([np.median(ys[max(0, i - k):i + k + 1]) for i in range(len(ys))])          # quita saltos
    return cv2.GaussianBlur(med.reshape(1, -1).astype(np.float32), (0, 0), 6).ravel()


def alinear(nombre, f, cfg, guardar=True):
    c = FORMATOS[f]; w, h = c["w"], c["h"]; x0, x1 = c["cx"] - c["L"] / 2, c["cx"] + c["L"] / 2
    # «acostada»: la fuente ya es horizontal y se usa tal cual aunque el formato sea vertical
    im = abrir(cfg["archivo"], cfg.get("espejo", ""), (c.get("gira", False) and not cfg.get("acostada")) or cfg.get("girar", False)); pts = np.array(cfg["pts"], dtype=float)
    p0, p1 = pts[0], pts[-1]; vs = p1 - p0
    s = (x1 - x0) / np.hypot(*vs); ang = -math.atan2(vs[1], vs[0]); co, se = s * math.cos(ang), s * math.sin(ang)
    M = np.array([[co, -se, 0.0], [se, co, 0.0]]); M[:, 2] = np.array([x0, c["cy"]]) - M[:, :2] @ p0
    inter = cv2.INTER_AREA if s < 0.8 else cv2.INTER_LANCZOS4
    relleno = cv2.BORDER_REPLICATE if cfg.get("relleno") == "replica" else cv2.BORDER_REFLECT_101   # lo que no cubre la imagen
    base = cv2.warpAffine(im, M, (w, h), flags=inter, borderMode=relleno)
    cubre = cv2.warpAffine(np.full(im.shape[:2], 255, np.uint8), M, (w, h), borderValue=0)
    sin_cubrir = float((cubre < 128).mean())
    if sin_cubrir > 0 and cfg.get("relleno") == "replica":      # lo estirado se difumina para que no deje rayas
        m = cv2.GaussianBlur((cubre < 128).astype(np.float32), (0, 0), 22)[..., None]; m = np.clip(m * 1.6, 0, 1)
        base = (base * (1 - m) + cv2.GaussianBlur(base, (0, 0), 38) * m).astype(np.uint8)
    q = (M[:, :2] @ pts.T).T + M[:, 2]
    # curva real: estimación por los puntos dados y rastreo columna a columna
    xs = np.arange(max(4, int(x0) - 260), min(w - 4, int(x1) + 260), 4)
    y_ini = np.interp(xs, q[:, 0], q[:, 1])
    canal = cfg.get("canal")                                   # «rojo» o «verde»: qué tanto domina ese color (para cordones, arboledas)
    if canal:
        B, Gv, R = [base[..., i].astype(np.float32) for i in range(3)]
        mono = np.clip((R - (Gv + B) / 2) if canal == "rojo" else (Gv - (R + B) / 2), 0, 255).astype(np.uint8)
    else: mono = cv2.cvtColor(base, cv2.COLOR_BGR2GRAY)
    gris = cv2.GaussianBlur(mono, (0, 0), cfg.get("suavizado", 3))
    y_nat = rastrear(gris, xs, y_ini, cfg.get("tipo", "borde"), cfg.get("radio", 46)) if cfg.get("rastrear", True) else y_ini
    dy = y_nat - y_de_x(xs, f)
    borde = np.clip(np.minimum(xs - xs[0], xs[-1] - xs) / 200.0, 0, 1)        # el ajuste se apaga hacia los extremos
    dy = dy * borde
    for xa, xb in cfg.get("rigido", []):                        # tramos (x de origen) que se mueven en bloque, sin deformarse
        ca, cb = sorted(float((M[:, :2] @ np.array([x, pts[-1][1]]) + M[:, 2])[0]) for x in (xa, xb))
        m = (xs >= ca) & (xs <= cb)
        if m.any():
            v = dy[m][0] if ca > w / 2 else dy[m][-1]; R = cfg.get("rampa", 280.0)
            d = np.where(xs < ca, ca - xs, np.where(xs > cb, xs - cb, 0.0)); k = np.clip(1 - d / R, 0, 1); k = k * k * (3 - 2 * k)
            dy = dy * (1 - k) + v * k                           # dentro del tramo k = 1; fuera, rampa suave hacia el ajuste normal
    dy_x = np.interp(np.arange(w), xs, dy, left=float(dy[0]), right=float(dy[-1])).astype(np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    sigma = cfg.get("sigma", 0.5) * h
    peso = np.exp(-((yy - y_de_x(np.arange(w), f).astype(np.float32)[None, :]) / sigma) ** 2)
    out = cv2.remap(base, xx, yy + dy_x[None, :] * peso, cv2.INTER_LINEAR, borderMode=relleno)
    info = dict(escala=round(float(s), 3), giro=round(math.degrees(ang), 1), sin_cubrir=round(sin_cubrir, 3),
                ajuste_max=round(float(np.abs(dy).max()), 1))
    if guardar:
        (A / "planos").mkdir(parents=True, exist_ok=True)
        final = cv2.rotate(out, cv2.ROTATE_90_CLOCKWISE) if c.get("gira") else out
        cv2.imwrite(str(A / "planos" / f"{nombre}_{f}.jpg"), final, [cv2.IMWRITE_JPEG_QUALITY, 93])
        v = out.copy(); xc = np.arange(0, w, 3); pc = np.stack([xc, y_de_x(xc, f)], 1).astype(np.int32)
        cv2.polylines(v, [pc.reshape(-1, 1, 2)], False, (0, 0, 255), 3, cv2.LINE_AA)
        if c.get("gira"): v = cv2.rotate(v, cv2.ROTATE_90_CLOCKWISE)
        cv2.imwrite(str(TMP / f"alin_{nombre}_{f}.jpg"), cv2.resize(v, (v.shape[1] // 2, v.shape[0] // 2), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 86])
    print(nombre, f, info, flush=True); return out, info


def hoja(f):
    P = json.loads((D / "planos.json").read_text())[f]; ims = []
    for n in P:
        p = TMP / f"alin_{n}_{f}.jpg"
        if p.exists(): ims.append(cv2.resize(cv2.imread(str(p)), (480, 270) if f == "16x9" else (270, 480)))
    if not ims: return
    cols = 4 if f == "16x9" else 6; hh, ww = ims[0].shape[:2]; filas = -(-len(ims) // cols)
    out = np.full((filas * (hh + 6), cols * (ww + 6), 3), 255, np.uint8)
    for i, im in enumerate(ims): out[(i // cols) * (hh + 6):(i // cols) * (hh + 6) + hh, (i % cols) * (ww + 6):(i % cols) * (ww + 6) + ww] = im
    cv2.imwrite(str(TMP / f"calce_{f}.jpg"), out, [cv2.IMWRITE_JPEG_QUALITY, 86]); print("hoja", f, out.shape)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "alinear"
    if cmd == "reja": reja(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "")
    elif cmd == "hoja":
        for f in FORMATOS: hoja(f)
    else:
        P = json.loads((D / "planos.json").read_text()); solo = [a for a in sys.argv[2:] if a not in FORMATOS]; fs = [a for a in sys.argv[2:] if a in FORMATOS] or list(FORMATOS)
        for f in fs:
            for n, cfg in P.get(f, {}).items():
                if not solo or n in solo: alinear(n, f, cfg)
