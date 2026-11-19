"""La película de «They built anyway» (0–34 s, 1920×1080, sin subtítulos ni cierre) → tmp/pelicula_<idioma>.mp4

    python3 pelicula.py en|es            # render completo, con los rótulos y el título en ese idioma
    python3 pelicula.py en hoja          # un cuadro por plano → tmp/hoja_pelicula.jpg (rápido, para revisar)
    python3 pelicula.py en 9.5 15.5      # solo ese tramo → tmp/tramo.mp4

La línea de tiempo va a 120 BPM (un golpe = 0,5 s) y está pensada con la música: la caída cae en 10,0 s y el golpe
final en 34,0 s (ver montar.py). Los subtítulos y el cierre se añaden en montar.py, por formato e idioma.
"""
import json, math, subprocess, sys
from pathlib import Path

import cv2
import numpy as np

import motor as m
import tiempos as T

D = Path(__file__).resolve().parent
N, TMP, P = D / "archivo" / "norm", D / "tmp", D / "assets" / "productos"
FPS, W, H = 30, m.W, m.H
FIN = 34.0
IDIOMA = next((a for a in sys.argv[1:] if a in ("en", "es")), "en")
R = T.ROTULOS[IDIOMA]; T_TIT = T.ENTRA[IDIOMA]["construyeron"]
IMPACTOS = (10.0, 15.0, 30.0)          # ahí la imagen se sacude un instante

# ---------- lista de corte: (inicio, fin, clip, entrada en el clip, velocidad, tratamiento, opciones) ----------
RAFAGA = [("teclado1", 2.0, "umbral"), ("soldar1", 3.0, "hud"), ("codigo1", 1.0, "trama"), ("chispas1", 2.0, "mono"), ("medellin1", 2.0, "umbral"),
          ("soldar3", 3.0, "mono"), ("cables", 1.0, "trama"), ("impresora2", 3.0, "hud"), ("bogota1", 3.0, "umbral"), ("codigo3", 2.0, "mono"),
          ("chispas2", 1.0, "trama"), ("pizarra", 2.0, "ascii"), ("cdmx1", 1.0, "mono"), ("soldar2", 4.0, "umbral"), ("servidor", 1.0, "ascii"),
          ("calle1", 2.0, "mono"), ("ciudad2", 2.0, "trama"), ("teclado2", 2.0, "hud"), ("mercado", 3.0, "mono_s"), ("medellin3", 3.0, "umbral"),
          ("chispas3", 2.0, "umbral"), ("codigo2", 1.0, "mono"), ("impresora1", 3.0, "trama"), ("bogota2", 2.0, "umbral")]
CORTE = [
    # nadie miraba
    (3.5, 5.0, "bolsa1", 1.0, 1.0, "mono", {}),
    (5.0, 6.5, "sala1", 1.0, 1.0, "mono", {"z": (1.0, 1.05)}),
    (6.5, 7.25, "prensa1", 2.0, 1.0, "mono", {}),
    (7.25, 8.0, "prensa3", 2.0, 1.0, "mono", {}),
    (8.0, 10.0, "noche1", 1.0, 1.0, "mono", {"z": (1.0, 1.08)}),
    # para quién
    (15.0, 16.5, "medico2", 1.0, 0.7, "mono_s", {"hud": [R["medico"]], "z": (1.0, 1.04)}),
    (16.5, 18.0, "pasillo1", 1.0, 1.0, "mono", {"z": (1.0, 1.06)}),
    (18.0, 19.75, "oficina2", 6.0, 0.8, "mono_s", {"hud": [R["juzgado"]], "z": (1.0, 1.04)}),
    (19.75, 20.5, "fichas", 2.0, 1.0, "mono", {}),
    (20.5, 21.5, "archivo1", 1.0, 1.0, "mono", {"z": (1.0, 1.07)}),
    (21.5, 23.0, "pueblo2", 2.0, 1.0, "mono_s", {"z": (1.0, 1.04)}),
    (23.0, 24.5, "pueblo1", 2.0, 1.0, "mono", {"hud": [R["mapa"]] * 4, "nhud": 4}),
    # invitación (color por primera vez)
    (30.0, 32.0, "puente2", 3.0, 1.0, "color", {"z": (1.0, 1.05)}),
    (32.0, 34.0, "sf1", 2.0, 1.0, "color", {"z": (1.0, 1.05)}),
]
# la ráfaga: 16 planos de un cuarto de segundo y, en el último segundo, 8 de un octavo (se acelera antes del golpe de 15,0 s)
_t = 10.0
for i, (c, e, t) in enumerate(RAFAGA):
    d = 0.25 if i < 16 else 0.125; CORTE.append((round(_t, 4), round(_t + d, 4), c, e, 1.0, t, {"rafaga": i})); _t += d
CORTE.sort(key=lambda s: s[0])


# ---------- lectura de clips ----------
_CAP = {}
def cuadro_clip(nombre, k):
    """Cuadro k del clip normalizado (lectura hacia adelante cuando se puede)."""
    if nombre not in _CAP: _CAP[nombre] = [cv2.VideoCapture(str(N / f"{nombre}.mp4")), -1, None]
    c = _CAP[nombre]; total = int(c[0].get(cv2.CAP_PROP_FRAME_COUNT)); k = max(0, min(total - 1, int(k)))
    if k == c[1]: return c[2]
    if k != c[1] + 1: c[0].set(cv2.CAP_PROP_POS_FRAMES, k)
    ok, im = c[0].read()
    if ok: c[1], c[2] = k, im
    return c[2]


_PROD = {}
def pantalla(nombre, k, invertir):
    fs = _PROD.setdefault(nombre, sorted((P / nombre).glob("f_*.jpg"))); k = max(0, min(len(fs) - 1, int(k))); clave = (nombre, k)
    if _PROD.get("ult") != clave: _PROD["ult"], _PROD["im"] = clave, m.oscuro(cv2.imread(str(fs[k])), invertir)
    return _PROD["im"]


ease = lambda x: (lambda v: 4 * v ** 3 if v < .5 else 1 - (-2 * v + 2) ** 3 / 2)(min(1.0, max(0.0, x)))
sal = lambda x: 1 - (1 - min(1.0, max(0.0, x))) ** 3
mix = lambda a, b, k: a + (b - a) * k

_GLOBO, _SEG, _NIV = None, {}, {}


def tratar(im, t):
    return {"mono": m.mono, "mono_s": lambda i: m.mono(i, 1.25, sat=0.22), "umbral": m.umbral, "trama": m.trama, "ascii": m.ascii_,
            "color": lambda i: m.color(i, 1.3, 1.15), "hud": m.mono}[t](im)


def plano(s, t):
    t0, t1, clip, entra, vel, trat, o = s; u = t - t0; k = entra * FPS + u * FPS * vel
    im = cuadro_clip(clip, k); z = o.get("z")
    if z: im = m.acercar(im, mix(z[0], z[1], u / (t1 - t0)))
    if trat != "color":
        if t0 not in _NIV: _NIV[t0] = m.medir_niveles(im)
        im = m.niveles(im, *_NIV[t0])
    out = tratar(im, trat)
    if trat == "hud" or "hud" in o:
        seg = _SEG.setdefault(t0, m.Seguidor(o.get("nhud", 2 if trat == "hud" else 1), semilla=int(t0 * 4)))
        out = seg.dibujar(out, o.get("hud", ["", ""]), alfa=sal(u / 0.18) if "hud" in o else 1.0, ref=im)
    if "sale" in o: out = (out.astype(np.float32) * (1 - sal((t - o["sale"][0]) / (o["sale"][1] - o["sale"][0])))).astype(np.uint8)
    if "rafaga" in o:
        i = o["rafaga"]; f = int(round(u * FPS))                 # cada plano entra con un golpe de acercamiento; cada cuatro cortes, con barrido
        if i < 16: out = m.acercar(out, 1 + 0.07 * (1 - sal(u / 0.13)))
        if i % 4 == 0 and i < 16 and f < 3: out = m.barrido(out, (3 - f) / 3 * 0.9)
        if i == 0 and f == 0: out = np.full_like(out, 235)       # destello en la caída
    return out


def globo(t):
    global _GLOBO
    if _GLOBO is None: _GLOBO = m.Globo(D / "archivo" / "nasa_blackmarble_2016_3km.jpg")
    k = t / 3.5; im = _GLOBO.cuadro(mix(-76, -62, k), -16, mix(430, 505, ease(k) * 0.5 + k * 0.5), luz=1.25)
    return (im.astype(np.float32) * sal(t / 1.1)).astype(np.uint8)


def contador(im, t):
    """«1.1%»: lo que llega a la región de la inversión mundial en IA (ILIA 2025, p. 5)."""
    if not 3.75 <= t < 6.5: return im
    a = sal((t - 3.75) / 0.25) * (1 - sal((t - 6.2) / 0.3)); v = 1.1 * ease((t - 3.8) / 1.0)
    im = (im.astype(np.float32) * (1 - 0.45 * a)).astype(np.uint8)
    m.texto(im, R["pct"].format(v).replace(".", "," if IDIOMA == "es" else "."), W / 2, H / 2 - 20, 300, 700, m.BLANCO, a, "mm")
    m.texto(im, R["inversion"], W / 2, H / 2 + 170, 30, 600, m.BLANCO, a * 0.85 * sal((t - 4.7) / 0.3), "mm", 0.22)
    return im


def titulo(im, t):
    """«They built anyway.» a pantalla completa, palabra por palabra, sobre la imagen que se va a negro. Termina en la caída (10,0 s)."""
    if not T_TIT - 0.35 <= t < 10.0: return im
    im = (im.astype(np.float32) * (1 - 0.94 * sal((t - T_TIT + 0.35) / 0.4))).astype(np.uint8); pal = T.TITULO[IDIOMA]
    if IDIOMA == "en":
        anchos = [m.parche(w, 176, 700)[0].shape[1] for w, _ in pal]; x = 960 - (sum(anchos) + 30 * (len(pal) - 1)) / 2      # la frase completa queda centrada
        for (w, d), an in zip(pal, anchos):
            k = t - T_TIT - d; a = sal(k / 0.09)
            if k >= 0: m.texto(im, w, x, 540 + 26 * (1 - a), 176, 700, m.BLANCO, a, "lm")
            x += an + 30
    else:
        for (w, d), y in zip(pal, (440, 640)):
            k = t - T_TIT - d; a = sal(k / 0.09)
            if k >= 0: m.texto(im, w, 960, y + 26 * (1 - a), 180, 700, m.BLANCO, a, "mm")
    return im


def sacudir(im, t, n):
    for t0 in IMPACTOS:
        k = (t - t0) / 0.3
        if 0 <= k < 1:
            a = 16 * (1 - k) ** 2; M = np.array([[1.03, 0, -0.015 * W + a * math.cos(n * 2.4)], [0, 1.03, -0.015 * H + a * math.sin(n * 3.1)]], np.float32)
            return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    return im


def productos(t):
    """24,5–30 s: pantallas reales de Gobia, Kelsen y Tribai en macro oscuro, y al final las tres como tarjetas en el espacio."""
    if t < 26.5:                                                  # Gobia: el mapa de la demo pública
        k = (t - 24.5) / 2.0; im, mk = m.inclinar(pantalla("gobia", 0, True), foco=(mix(0.2, 0.3, k), mix(0.42, 0.5, k)), zoom=mix(2.3, 1.9, ease(k)), ry=mix(-26, -18, k), rx=7)
        im = m.profundidad(im, "x", 0.46, 0.2)
    elif t < 28.0:                                                # Kelsen: se escribe una búsqueda
        k = (t - 26.5) / 1.5; im, mk = m.inclinar(pantalla("kelsen", k * 7, True), foco=(mix(0.34, 0.42, k), 0.25), zoom=mix(2.5, 2.2, k), ry=mix(16, 22, k), rx=-5)
        im = m.profundidad(im, "x", 0.5, 0.22)
    elif t < 29.25:                                               # Tribai: llega la respuesta
        k = (t - 28.0) / 1.25; im, mk = m.inclinar(pantalla("tribai", 40 + k * 32, False), foco=(0.62, mix(0.5, 0.56, k)), zoom=mix(1.9, 1.7, k), ry=mix(-20, -14, k), rx=6)
        im = m.profundidad(im, "x", 0.5, 0.24)
    else:                                                         # las tres juntas
        k = (t - 29.25) / 0.75; im = np.zeros((H, W, 3), np.uint8)
        for i, (n, fr, inv) in enumerate((("tribai", 72, False), ("kelsen", 7, True), ("gobia", 0, True))):
            c, mk = m.inclinar(pantalla(n, fr, inv), zoom=0.8, ry=-32, rx=9, rz=-4, desp=(mix(0.5, 0.0, sal(k)) + (i - 1) * 0.52, (1 - i) * 0.16))
            sombra = cv2.GaussianBlur(mk, (0, 0), 30)[..., None]; im = (im.astype(np.float32) * (1 - 0.6 * sombra)).astype(np.uint8)
            im = (im.astype(np.float32) * (1 - mk[..., None]) + c.astype(np.float32) * mk[..., None] * (0.7 + 0.15 * i)).astype(np.uint8)
        return m.barrido(im, max(0.0, (k - 0.7) / 0.3) * 0.8)
    return (im.astype(np.float32) * (0.25 + 0.75 * sal((t - 24.5) / 0.3))).astype(np.uint8)


def cuadro(n):
    t = n / FPS
    if t < 3.5: im = globo(t)
    elif 24.5 <= t < 30.0: im = productos(t)
    else:
        s = next((s for s in CORTE if s[0] <= t < s[1]), None)
        im = plano(s, t) if s else np.zeros((H, W, 3), np.uint8)
    im = sacudir(titulo(contador(im, t), t), t, n)
    if abs(t - 30.0) < 0.001: im = np.full_like(im, 240)          # destello al entrar el color
    return m.grano(m.vineta(im, 0.3 if t < 3.5 else 0.42), n, 6.0)


def render(a=0.0, b=FIN, destino=None):
    destino = destino or TMP / f"pelicula_{IDIOMA}.mp4"; n0, n1 = int(round(a * FPS)), int(round(b * FPS))
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "12", "-pix_fmt", "yuv420p", str(destino)], stdin=subprocess.PIPE)
    for n in range(n0, n1):
        ff.stdin.write(cuadro(n).tobytes())
        if (n - n0) % 90 == 0: print(f"  {n / FPS:.1f} s", flush=True)
    ff.stdin.close(); ff.wait(); print(destino, n1 - n0, "cuadros")


def hoja():
    ts = [0.6, 2.2, 3.3, 4.3, 5.8, 6.9, 7.6, 8.4, 8.9, 9.3, 9.8] + [10.0 + i * 0.25 + 0.14 for i in range(16)] + [14.0 + i * 0.125 + 0.06 for i in range(8)] + [15.8, 17.2, 18.9, 20.1, 21.0, 22.2, 23.9, 25.0, 26.2, 27.4, 28.7, 29.5, 29.9, 31.0, 33.0]
    cel = []
    for t in ts:
        for tt in ([t - 0.2, t] if t > 15 and t < 24.5 else [t]):       # los recuadros necesitan un cuadro previo para empezar a seguir
            im = cuadro(int(tt * FPS))
        im = cv2.resize(im, (384, 216), interpolation=cv2.INTER_AREA); cv2.putText(im, f"{t:.2f}", (6, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 220, 255), 1, cv2.LINE_AA); cel.append(im)
    cols = 6; cel += [np.zeros_like(cel[0])] * (-len(cel) % cols)
    cv2.imwrite(str(TMP / "hoja_pelicula.jpg"), np.vstack([np.hstack(cel[i:i + cols]) for i in range(0, len(cel), cols)]), [cv2.IMWRITE_JPEG_QUALITY, 84]); print("hoja", len(ts))


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x not in ("en", "es")]
    if a and a[0] == "hoja": hoja()
    elif len(a) == 2: render(float(a[0]), float(a[1]), TMP / "tramo.mp4")
    else: render()
