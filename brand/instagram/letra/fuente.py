"""Tipografía «INPLUX Mano»: de las hojas de glifos generadas (hoja/originales/*.png) a OTF, TTF y WOFF2.

    python3 fuente.py            # todo: glifos normalizados → contornos → fuentes → hoja de control
    python3 fuente.py control    # solo la hoja de control de variantes (tmp/control_variantes.png)

Tubería: rejilla (cv2) → casilla → remuestreo a escala común (altura de mayúscula = 560 px) → umbral →
potrace → contornos cúbicos → fontTools.FontBuilder. Tres pasadas de la misma mano dan 3 variantes por
carácter (rotan con `calt`); las acentuadas, la eñe y los signos de apertura se componen.
"""
import re, subprocess, sys, tempfile
from pathlib import Path

import cv2
import numpy as np
from fontTools import agl
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path
from fontTools.ttLib import TTFont

D = Path(__file__).resolve().parent
ORIG, OUT, TMP = D / "hoja" / "originales", D / "fuente", D / "tmp"
OUT.mkdir(exist_ok=True); (OUT / "anim").mkdir(exist_ok=True); TMP.mkdir(exist_ok=True)

FAMILIA = "INPLUX Mano"
UPM, CAP_U = 1000, 700          # unidades por eme y altura de mayúscula
PPU = 0.8                       # px del lienzo común por unidad → mayúscula = 560 px
CAP_PX = CAP_U * PPU
BORDE = 44                      # separación lateral (unidades)

A = ["ABCDEFGHIJ", "KLMNOPQRST", "UVWXYZabcd", "efghijklmn", "opqrstuvwx", "yz01234567"]
HOJAS = {  # nombre → (archivo, filas de caracteres)
    "p1": ("hoja3.png", A + ["89.,;:!?()", "[]{}\"'-_/\\", "@#$%&*+=<>"]),
    "p2": ("hoja4.png", A + ["89.,;:!?()", "[]{}\"'-_/\\", "@#$%&*+=<>"]),
    "p3": ("hoja1.png", A + ["89.,;:!?'\"", "()[]{}-_/\\", "@#$%&*+=<>"]),
    "es": ("hoja2-es.png", ["ÑñÁÉÍÓÚÜ¿¡", "áéíóúü«»—·"]),
}
PASADAS = ["p1", "p2", "p3"]
EN_BASE = set("ABCDEFGHIKLMNOPRSTUVWXYZabcdehiklmnorstuvwxz0123456789#%&ÑñÁÉÍÓÚÜáéíóúü")
PLANAS = set("BDEFHIKLMNPRTUVWXYZ")
# Variantes de la pasada 3 que se apartan de la mano (se sustituyen por la pasada 1).
EXCLUIR_P3 = set("I")


# ---------- 1. rejilla y casillas ----------
def picos(s, umbral):
    grupos = []
    for i in np.where(s > umbral)[0]:
        if grupos and i - grupos[-1][-1] <= 3: grupos[-1].append(i)
        else: grupos.append([i])
    return [int(np.mean(g)) for g in grupos]


def rejilla(g):
    H, W = g.shape
    lin = (g > 120) & (g < 245)
    return picos(lin.sum(0), 0.35 * H), picos(lin.sum(1), 0.35 * W)


def tinta(g, f):
    """Casilla en gris → máscara de tinta remuestreada por el factor f (bordes suaves)."""
    h, w = g.shape
    a = cv2.resize(g, (max(1, round(w * f)), max(1, round(h * f))), interpolation=cv2.INTER_CUBIC)
    a = cv2.GaussianBlur(a, (0, 0), max(0.6, f * 0.42))
    return (a < 138).astype(np.uint8)


def limpiar(m):
    """Quita restos de la rejilla (componentes delgados pegados al borde) y motas."""
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    H, W = m.shape
    for i in range(1, n):
        x, y, w, h, area = st[i]
        toca = x <= 1 or y <= 1 or x + w >= W - 1 or y + h >= H - 1
        if area < 140 or (toca and (min(w, h) < 16 or area < 900)):
            m[lab == i] = 0
    return m


class Glifo:
    """Máscara recortada a la tinta + posición: `asc` px de la parte alta sobre la línea base."""
    def __init__(self, m, asc): self.m, self.asc = m, asc
    @property
    def alto(self): return self.m.shape[0]
    @property
    def ancho(self): return self.m.shape[1]
    @property
    def desc(self): return self.asc - self.alto   # px de la parte baja sobre la base (negativo = descendente)


def recortar(m, base_y):
    ys, xs = np.where(m)
    if len(ys) == 0: return None
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    return Glifo(m[y0:y1, x0:x1].copy(), base_y - y0)


def leer_hoja(nombre):
    archivo, filas = HOJAS[nombre]
    g = cv2.imread(str(ORIG / archivo), 0)
    V, Hh = rejilla(g)
    assert len(V) == len(filas[0]) + 1 and len(Hh) == len(filas) + 1, (nombre, len(V), len(Hh))
    M = 5
    crudo = {}  # car → (gris de la casilla, y de arriba, alto)
    for r, fila in enumerate(filas):
        for c, car in enumerate(fila):
            crudo[car] = (g[Hh[r] + M:Hh[r + 1] - M, V[c] + M:V[c + 1] - M], r)
    # línea base por fila (px de la casilla, a escala 1) y altura de mayúscula de la hoja
    def caja(car):
        m = limpiar(tinta(crudo[car][0], 4.0)); ys = np.where(m.any(1))[0]
        return (ys.min() / 4.0, (ys.max() + 1) / 4.0, m)
    cajas = {car: caja(car) for car in crudo}
    base, razones = {}, []
    for r, fila in enumerate(filas):
        b = [cajas[c][1] for c in fila if c in EN_BASE]
        if len(b) >= 2:
            base[r] = float(np.median(b)); razones.append(base[r] / (Hh[r + 1] - Hh[r] - 2 * M))
    for r in range(len(filas)):
        if r not in base: base[r] = float(np.median(razones)) * (Hh[r + 1] - Hh[r] - 2 * M)
    if nombre == "es":   # mayúsculas con tilde: la altura es la del componente mayor
        alt = []
        for car in "ÁÉÍÓÚÜÑ":
            m = cajas[car][2]; n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
            alt.append(st[1:, 3].max() / 4.0)
        cap = float(np.median(alt))
    else:
        cap = float(np.median([base[crudo[c][1]] - cajas[c][0] for c in crudo if c in PLANAS]))
    f = CAP_PX / cap
    glifos = {}
    for car, (gris, r) in crudo.items():
        gl = recortar(limpiar(tinta(gris, f)), round(base[r] * f))
        if gl is not None: glifos[car] = gl
    print(f"{nombre}: {archivo} · mayúscula {cap:.1f} px · factor {f:.2f} · {len(glifos)} glifos", flush=True)
    return glifos


# ---------- 2. grosor, composición y variantes ----------
def grosor(m):
    d = cv2.distanceTransform(m, cv2.DIST_L2, 5)
    return 2 * float(np.percentile(d[m > 0], 82))


def engrosar(gl, px):
    """Dilata (px > 0) o adelgaza (px < 0) el trazo conservando la línea base."""
    r = abs(int(round(px)))
    if r == 0: return gl
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    m = cv2.copyMakeBorder(gl.m, r, r, r, r, cv2.BORDER_CONSTANT, value=0)
    m = cv2.dilate(m, k) if px > 0 else cv2.erode(m, k)
    return recortar(m, gl.asc + r) or gl


def componentes(gl):
    n, lab, st, _ = cv2.connectedComponentsWithStats(gl.m, 8)
    return [(st[i], (lab == i).astype(np.uint8)) for i in range(1, n)]


def partir(gl):
    """Separa base (componente mayor) y marca (el resto) de un glifo con tilde."""
    comps = componentes(gl); mayor = max(range(len(comps)), key=lambda i: comps[i][0][4])
    mb = comps[mayor][1]; ma = np.clip(gl.m - mb, 0, 1).astype(np.uint8)
    base_y = gl.asc
    return recortar(mb, base_y), recortar(ma, base_y), mb, ma


def pegar(partes):
    """partes = [(Glifo, x_px)] → un Glifo compuesto."""
    x0 = min(x for _, x in partes); x1 = max(x + g.ancho for g, x in partes)
    asc = max(g.asc for g, _ in partes); des = min(g.desc for g, _ in partes)
    m = np.zeros((asc - des, x1 - x0), np.uint8)
    for g, x in partes:
        y = asc - g.asc
        m[y:y + g.alto, x - x0:x - x0 + g.ancho] |= g.m
    return Glifo(m, asc)


def marca_de(gl_es):
    """De un glifo de la hoja de español saca la marca y su posición relativa a la base."""
    comps = componentes(gl_es); mayor = max(range(len(comps)), key=lambda i: comps[i][0][4])
    sb = comps[mayor][0]; mb = comps[mayor][1]
    ma = np.clip(gl_es.m - mb, 0, 1).astype(np.uint8)
    ys, xs = np.where(ma)
    marca = Glifo(ma[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy(), 0)
    centro_base_arriba = np.where(mb[sb[1]:sb[1] + max(8, sb[3] // 6)].any(0))[0].mean()
    dx = (xs.min() + xs.max()) / 2 - centro_base_arriba       # centro de la marca vs. centro del remate de la base
    hueco = sb[1] - (ys.max() + 1)                              # px entre marca y base
    return marca, dx, hueco


def con_marca(base, marca, dx, hueco):
    arriba = np.where(base.m[:max(8, base.alto // 6)].any(0))[0].mean()
    x = int(round(arriba + dx - marca.ancho / 2))
    m = Glifo(marca.m, base.asc + max(hueco, 14) + marca.alto)
    return pegar([(base, 0), (m, x)])


def sin_punto(gl):
    comps = componentes(gl)
    if len(comps) < 2: return gl
    cuerpo = max(comps, key=lambda c: c[0][3])[1]
    return recortar(cuerpo, gl.asc)


def girar(gl, techo):
    """Gira 180° (¿ y ¡) y cuelga el signo desde `techo` px sobre la base."""
    return Glifo(np.ascontiguousarray(gl.m[::-1, ::-1]), techo)


def inclinar(gl, grados):
    """Gira levemente un glifo alrededor de su pie (para variar una forma que solo existe una vez)."""
    r = 40; m = cv2.copyMakeBorder(gl.m, r, r, r, r, cv2.BORDER_CONSTANT, value=0) * 255
    M = cv2.getRotationMatrix2D((m.shape[1] / 2, m.shape[0] - r), grados, 1.0)
    m = (cv2.warpAffine(m, M, (m.shape[1], m.shape[0]), flags=cv2.INTER_LINEAR) > 127).astype(np.uint8)
    return recortar(m, gl.asc + r) or gl


def asentar(h):
    """Punto, coma, dos puntos y punto y coma se apoyan en la línea base (la hoja los dejó flotando)."""
    d1, d2 = h["."].desc, h[":"].desc
    for c, d in ((".", d1), (",", d1), (":", d2), (";", d2), ("!", h["!"].desc), ("?", h["?"].desc)):
        h[c] = Glifo(h[c].m, h[c].asc - d)
    return h


def construir_variantes():
    hojas = {n: leer_hoja(n) for n in HOJAS}
    ref = float(np.median([grosor(hojas["p1"][c].m) for c in "HEFLTnmuo"]))
    for n in PASADAS[1:] + ["es"]:   # iguala el grosor del trazo al de la pasada 1
        muestra = "HEFLTnmuo" if n != "es" else "«»—"
        g = float(np.median([grosor(hojas[n][c].m) for c in muestra]))
        d = (ref - g) / 2
        print(f"{n}: grosor {g:.1f} px vs. {ref:.1f} → ajuste {d:+.1f} px", flush=True)
        if abs(d) >= 1: hojas[n] = {c: engrosar(gl, d) for c, gl in hojas[n].items()}
    es = hojas["es"]
    x_alt = float(np.median([hojas["p1"][c].asc for c in "acemnorsuvwxz"]))
    agudas = [marca_de(es[c]) for c in "áéó"]
    agudas_may = [marca_de(es[c]) for c in "ÁÉÓ"]
    virg, virg_may = marca_de(es["ñ"]), marca_de(es["Ñ"])
    dier, dier_may = marca_de(es["ü"]), marca_de(es["Ü"])
    variantes = []
    for k, n in enumerate(PASADAS):
        h = asentar(dict(hojas[n]))
        h["I"] = inclinar(hojas["p3"]["I"], (0, 1.6, -1.4)[k]) if k else hojas["p3"]["I"]
        v = dict(h)
        for i, (min_, may) in enumerate(zip("aeiou", "AEIOU")):
            base = sin_punto(h["i"]) if min_ == "i" else h[min_]
            v["áéíóú"[i]] = con_marca(base, *agudas[(i + k) % 3])
            v["ÁÉÍÓÚ"[i]] = con_marca(h[may], *agudas_may[(i + k) % 3])
        v["ñ"], v["Ñ"] = con_marca(h["n"], *virg), con_marca(h["N"], *virg_may)
        v["ü"], v["Ü"] = con_marca(h["u"], *dier), con_marca(h["U"], *dier_may)
        v["ı"] = sin_punto(h["i"])
        v["¿"], v["¡"] = girar(h["?"], round(x_alt * 1.04)), girar(h["!"], round(x_alt * 1.04))
        for c in "«»—·": v[c] = es[c]
        p = h["."]; paso = p.ancho + round(70 * PPU)
        v["…"] = pegar([(p, 0), (p, paso), (p, 2 * paso)])
        raya = es["—"]; w = round(raya.ancho * 0.56)
        v["–"] = Glifo(np.ascontiguousarray(cv2.resize(raya.m, (w, raya.alto), interpolation=cv2.INTER_NEAREST)), raya.asc)
        v["“"], v["”"], v["’"], v["‘"] = h['"'], h['"'], h["'"], h["'"]
        variantes.append(v)
    return variantes, x_alt


# ---------- 3. contornos ----------
def trazar(gl, tmpdir):
    """Máscara → potrace → lista de órdenes de pluma en unidades de fuente (x desde 0, y desde la base)."""
    bmp, svg = Path(tmpdir) / "g.bmp", Path(tmpdir) / "g.svg"
    cv2.imwrite(str(bmp), cv2.copyMakeBorder((1 - gl.m) * 255, 4, 4, 4, 4, cv2.BORDER_CONSTANT, value=255))
    subprocess.run(["potrace", "-b", "svg", "-t", "30", "-a", "1.25", "-O", "0.5", "-u", "10", "-o", str(svg), str(bmp)], check=True)
    rec = RecordingPen()
    s = 0.1 / PPU   # potrace entrega décimas de px, con el origen abajo a la izquierda
    pen = TransformPen(rec, (s, 0, 0, s, -4 / PPU, (gl.desc - 4) / PPU))
    for d in re.findall(r'<path d="([^"]+)"', svg.read_text()): parse_path(d, pen)
    return rec.value


def nombre(car):
    return agl.UV2AGL.get(ord(car), f"uni{ord(car):04X}")


# ---------- 4. fuentes ----------
def armar(ruta, estilo, capas, x_alt, calt=True, peso=400):
    """capas = lista de dicts car → (órdenes, ancho_px); la primera es la variante por defecto."""
    orden, cmap, trazos, metr = [".notdef", "space"], {32: "space", 160: "space"}, {".notdef": [], "space": []}, {}
    metr[".notdef"], metr["space"] = (500, 0), (262, 0)
    clases = [[], [], []]
    for car in capas[0]:
        for k, capa in enumerate(capas):
            n = nombre(car) + ("" if k == 0 else f".alt{k}")
            ordenes, ancho = capa[car]
            orden.append(n); trazos[n] = ordenes
            metr[n] = (round(ancho / PPU) + 2 * BORDE, BORDE)
            if k == 0: cmap[ord(car)] = n
            if len(capas) == 3: clases[k].append(n)
    for ttf in (False, True):
        fb = FontBuilder(UPM, isTTF=ttf)
        fb.setupGlyphOrder(orden); fb.setupCharacterMap(cmap)
        if ttf:
            glifos = {}
            for n in orden:
                tp = TTGlyphPen(None); cu = Cu2QuPen(tp, 1.0, reverse_direction=True)
                dibujar(trazos[n], cu, metr[n][1]); glifos[n] = tp.glyph()
            fb.setupGlyf(glifos)
            metr2 = {n: (metr[n][0], glifos[n].xMin if glifos[n].numberOfContours else 0) for n in orden}
        else:
            cs = {}
            for n in orden:
                p = T2CharStringPen(metr[n][0], None); dibujar(trazos[n], p, metr[n][1]); cs[n] = p.getCharString()
            ps = (FAMILIA + "-" + estilo).replace(" ", "")
            fb.setupCFF(ps, {"FullName": f"{FAMILIA} {estilo}", "FamilyName": FAMILIA, "Weight": estilo}, cs, {})
            metr2 = metr
        fb.setupHorizontalMetrics(metr2)
        fb.setupHorizontalHeader(ascent=1040, descent=-330)
        fb.setupNameTable({"familyName": FAMILIA, "styleName": estilo, "uniqueFontIdentifier": f"INPLUX:{FAMILIA} {estilo}:2026",
                           "fullName": f"{FAMILIA} {estilo}", "psName": (FAMILIA + "-" + estilo).replace(" ", ""),
                           "version": "Version 1.000", "manufacturer": "INPLUX", "designer": "INPLUX"})
        fb.setupOS2(sTypoAscender=1040, sTypoDescender=-330, sTypoLineGap=0, usWinAscent=1100, usWinDescent=360,
                    sxHeight=round(x_alt / PPU), sCapHeight=CAP_U, usWeightClass=peso, achVendID="INPX",
                    fsSelection=0x20 if peso >= 700 else 0x40)
        fb.setupPost(underlinePosition=-120, underlineThickness=50)
        fb.font["head"].macStyle = 1 if peso >= 700 else 0
        fea = kern_fea(set(orden))   # una sola compilación: cada llamada a feaLib reemplaza GSUB y GPOS
        if calt and len(capas) == 3:
            fea += (f"@v0 = [{' '.join(clases[0])}];\n@v1 = [{' '.join(clases[1])}];\n@v2 = [{' '.join(clases[2])}];\n"
                    "feature calt {\n  sub @v0 @v0' by @v1;\n  sub @v1 @v0' by @v2;\n} calt;\n")
        addOpenTypeFeaturesFromString(fb.font, fea)
        destino = ruta.with_suffix(".ttf" if ttf else ".otf"); fb.save(str(destino))
        if ttf:
            f = TTFont(str(destino)); f.flavor = "woff2"; f.save(str(ruta.with_suffix(".woff2")))
    return len(orden)


KERN = {}   # (car_a, car_b) → unidades; lo llena `interletraje` a partir de los perfiles de tinta
CON_KERN = ("ABCDEFGHIJKLMNÑOPQRSTUVWXYZabcdefghijklmnñopqrstuvwxyzáéíóúüÁÉÍÓÚÜ0123456789"
            ".,:;!?¿¡-–—()«»\"'“”’")


def perfiles(gl, paso=10, y0=-360, y1=940, vecinos=5):
    """Perfil izquierdo y derecho de la tinta por bandas de altura (px desde el borde de la caja)."""
    n = (y1 - y0) // paso; L = np.full(n, np.inf); R = np.full(n, np.inf)
    for i in range(gl.alto):
        cols = np.where(gl.m[i])[0]
        if len(cols) == 0: continue
        b = (gl.asc - i - y0) // paso
        if 0 <= b < n:
            L[b] = min(L[b], cols[0]); R[b] = min(R[b], gl.ancho - 1 - cols[-1])
    def abrir(a):   # una banda «ve» a sus vecinas: evita que dos letras se encajen una dentro de otra
        return np.array([a[max(0, j - vecinos):j + vecinos + 1].min() for j in range(n)])
    return abrir(L), abrir(R)


def interletraje(variantes):
    """Par por par: acerca las letras hasta que la distancia mínima entre tintas sea la de dos astas rectas."""
    cars = [c for c in CON_KERN if c in variantes[0]]
    perf = [{c: perfiles(v[c]) for c in cars} for v in variantes]
    for a in cars:
        for b in cars:
            ks = []
            for pf in perf:
                d = (pf[a][1] + pf[b][0]).min()
                ks.append(0.0 if not np.isfinite(d) else -0.88 * d / PPU)
            k = int(round(max(-230.0, float(np.mean(ks))) / 2) * 2)
            if k <= -14: KERN[(a, b)] = k
    print(f"interletraje: {len(KERN)} pares de {len(cars) ** 2}", flush=True)


def kern_fea(disponibles):
    cars = sorted({c for par in KERN for c in par})
    def miembros(c): return [n for n in (nombre(c) + suf for suf in ("", ".alt1", ".alt2")) if n in disponibles]
    clases = "".join(f"@k{ord(c):04X} = [{' '.join(miembros(c))}];\n" for c in cars)
    reglas = "".join(f"  pos @k{ord(a):04X} @k{ord(b):04X} {v};\n" for (a, b), v in KERN.items())
    return clases + "feature kern {\n" + reglas + "} kern;\n"


def dibujar(ordenes, pen, dx):
    t = TransformPen(pen, (1, 0, 0, 1, dx, 0))
    for op, args in ordenes: getattr(t, op)(*args)


def control(variantes, archivo):
    """Hoja de control: las 3 variantes de cada carácter una junto a otra, con la línea base."""
    cars = list(variantes[0]); cols = 14; cw, ch = 3 * 230, 620; base = 430
    filas = -(-len(cars) // cols)
    im = np.full((filas * ch, cols * cw // 2, 3), 255, np.uint8); cw //= 2
    for i, car in enumerate(cars):
        ox, oy = (i % cols) * cw, (i // cols) * ch
        cv2.line(im, (ox, oy + base // 2 + 60), (ox + cw, oy + base // 2 + 60), (220, 200, 160), 1)
        for k, v in enumerate(variantes):
            g = v[car]; m = cv2.resize(g.m * 255, None, fx=0.3, fy=0.3, interpolation=cv2.INTER_AREA)
            y = oy + base // 2 + 60 - round(g.asc * 0.3); x = ox + 8 + k * 110
            y0, x0 = max(y, 0), max(x, 0); h, w = m.shape
            trozo = im[y0:y0 + h, x0:x0 + w]; mm = m[:trozo.shape[0], :trozo.shape[1]]
            trozo[mm > 90] = (30, 25, 26)
        cv2.rectangle(im, (ox, oy), (ox + cw, oy + ch), (235, 235, 235), 1)
    cv2.imwrite(str(archivo), im)


def main():
    variantes, x_alt = construir_variantes()
    control(variantes, TMP / "control_variantes.png")
    interletraje(variantes)
    if len(sys.argv) > 1 and sys.argv[1] == "control": return
    negras = [{c: engrosar(g, 0.5 * 0.45 * grosor(variantes[0]["H"].m)) for c, g in v.items()} for v in variantes]
    with tempfile.TemporaryDirectory() as td:
        def capa(v): return {c: (trazar(g, td), g.ancho) for c, g in v.items()}
        reg, neg = [capa(v) for v in variantes], [capa(v) for v in negras]
    n = armar(OUT / "INPLUXMano-Regular", "Regular", reg, x_alt, peso=400)
    armar(OUT / "INPLUXMano-Bold", "Bold", neg, x_alt, peso=700)
    for k in range(3):   # una variante por archivo, para animar el temblor cuadro a cuadro
        armar(OUT / "anim" / f"INPLUXMano-V{k + 1}", f"V{k + 1}", [reg[k]], x_alt, calt=False)
        armar(OUT / "anim" / f"INPLUXMano-Bold-V{k + 1}", f"Bold V{k + 1}", [neg[k]], x_alt, calt=False, peso=700)
    for k in range(3):   # las tres variantes rotadas: al alternar R0→R1→R2 cambia cada letra y se conserva el interletraje
        giro = lambda capas: [capas[k], capas[(k + 1) % 3], capas[(k + 2) % 3]]
        armar(OUT / "anim" / f"INPLUXMano-R{k}", f"R{k}", giro(reg), x_alt)
        armar(OUT / "anim" / f"INPLUXMano-Bold-R{k}", f"Bold R{k}", giro(neg), x_alt, peso=700)
    print(f"listo: {n} glifos por peso · x = {x_alt / PPU:.0f} u · {sorted(p.name for p in OUT.glob('*.*'))}")


if __name__ == "__main__":
    main()
