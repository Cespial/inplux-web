"""«The future is LATAM» · v3 de la película del evento (The State of the Art of AI in LATAM, SF, 10-dic-2026).

    python3 latam.py en|es                 # película + mezcla → out/<idioma>/latam-9x16.mp4 y latam-4x5.mp4
    python3 latam.py en|es hoja            # un cuadro cada 0,5 s → tmp/hoja_<idioma>.jpg (para revisar)
    python3 latam.py en|es audio           # solo la mezcla → tmp/mezcla_<idioma>.wav

Referente: @saifgrafics (tráiler de pódcast): tarjetas blancas a pantalla completa con la palabra clave, trama de puntos,
cortes al golpe y un final que empalma con el principio. Idea de Cristian: alguien dice «el futuro es…» y entra un coro
de «LATAM» dicho por muchas voces reales; después, IA y LATAM.

Voces del coro: 18 voces sintéticas de ElevenLabs (coro_el.py → coro/seleccion.json); cada una dice una frase y se recorta
la palabra. YouTube bloqueó la descarga de los videos CC BY (pide confirmar que no es un bot), así que no se usan voces reales.
Se renderiza en 1080×1920; el 4:5 es el recorte central 1080×1350, así que todo el texto vive entre y=300 y y=1620.
"""
import json, math, subprocess, sys
from pathlib import Path

import cv2
import numpy as np

D = Path(__file__).resolve().parent; C = D.parent / "construyeron"
sys.path.insert(0, str(C))
import motor as m                      # noqa: E402

W, H = 1080, 1920
m.W, m.H = W, H                        # los tratamientos de motor.py leen estas globales al llamarse
import montar as mt                    # noqa: E402  (retratos de los ponentes y placa del Consulado)

FPS = 30
TMP, OUT, AUD = D / "tmp", D / "out", C / "audio"; TMP.mkdir(exist_ok=True)
N = C / "archivo" / "norm"; P = C / "assets" / "productos"
IDIOMA = next((a for a in sys.argv[1:] if a in ("en", "es")), "en")
TINTA = (24, 22, 20); PAPEL = (246, 246, 244); GRIS = (150, 150, 150)
sal = lambda x: 1 - (1 - min(1.0, max(0.0, x))) ** 3
ease = lambda x: (lambda v: 4 * v ** 3 if v < .5 else 1 - (-2 * v + 2) ** 3 / 2)(min(1.0, max(0.0, x)))
mix = lambda a, b, k: a + (b - a) * k

# ---------- guion y tiempos ----------
VOZ = json.loads(sorted((D / "audio").glob(f"voz_{IDIOMA}_*.json"))[-1].read_text())
FR = {f["k"]: f for f in VOZ["frases"]}
# segundo de la pieza en que entra cada frase; G = golpe final de la música (entra el Golden Gate); FIN = duración
T = {
    "en": dict(pregunta=0.25, futuro=2.75, coro=4.0, compra=11.5, construye=15.0, ia=17.0, hecha=19.5, ponentes=23.0, G=25.5, fecha=25.75, ven=28.0, FIN=32.5),
    "es": dict(pregunta=0.2, futuro=4.25, coro=5.5, compra=11.5, construye=15.0, ia=18.5, hecha=21.0, ponentes=25.0, G=27.5, fecha=27.75, ven=30.75, FIN=34.5),
}[IDIOMA]
FRIO = 0.0              # sin apertura en frío (Cristian, 28-nov: le quita el efecto al coro)
CAIDA = 10.0            # la caída de la música (pulso fuerte); todos los cortes caen en la rejilla de 0,5 / 0,25 / 0,125 s
SILENCIO = 0.25          # golpe de silencio total justo antes de la caída
TX = {
    "en": dict(compra_a="Latin America buys", compra_b="more AI than it funds.", fuente15="ILIA 2026 · CENIA–CEPAL, p. 66",
               hecha_a="Made in Latin America.", hecha_b="Watch this space.", cita=("“[Ecuador] consumes engineering,", "consumes technology.”"), fecha_a="December 10", fecha_b="San Francisco",
               cuando="Thursday, Dec 10 · 7:00 PM", donde="Consulate General of Colombia", calle="111 Pine St, San Francisco", cta="RSVP at the link",
               construye="So it started building its own.", roles=("RESEARCHER · EAFIT", "CTO · INPLUX", "CEO · INPLUX")),
    "es": dict(compra_a="América Latina compra", compra_b="más IA de la que financia.", fuente15="ILIA 2026 · CENIA–CEPAL, p. 66",
               hecha_a="Hecha en América Latina.", hecha_b="Atentos a América Latina.", cita=("«[Ecuador] consume ingeniería,", "consume tecnología»"), fecha_a="10 de diciembre", fecha_b="San Francisco",
               cuando="Jueves 10 de dic. · 7:00 p. m.", donde="Consulado General de Colombia", calle="111 Pine St, San Francisco", cta="Inscríbete en el enlace",
               construye="Así que empezó a construir la suya.", roles=("INVESTIGADOR · EAFIT", "CTO · INPLUX", "CEO · INPLUX")),
}[IDIOMA]
PALABRA = {"latam": "LATAM", "latin america": "Latin America", "latinoamerica": "Latinoamérica", "america latina": "América Latina",
           "ai": "AI", "artificial intelligence": "Artificial Intelligence", "inteligencia artificial": "Inteligencia Artificial"}
_SIA = D / "coro" / f"seleccion_ia_{IDIOMA}.json"
SELIA = json.loads(_SIA.read_text()) if _SIA.exists() else []
TARJETA_IA = 0.5                     # «LATAM + AI» al final del coro de IA


def palabras(k):
    """Tiempos aproximados de cada palabra de una frase (repartidos por caracteres entre su inicio y su fin)."""
    f = FR[k]; ws = f["texto"].replace("...", "…").split(); tot = sum(len(w) + 1 for w in ws); t, out = 0.0, []
    for w in ws: out.append((w, T[k] + (f["i"] - f["i"]) + t / tot * (f["f"] - f["i"]))); t += len(w) + 1
    return out


# ---------- el coro ----------
_REAL = D / "coro" / "seleccion_real.json"
SEL = json.loads((_REAL if _REAL.exists() and "sintetico" not in sys.argv else D / "coro" / "seleccion.json").read_text())


ENCIMA = 1.0            # último tramo antes de la caída: todas las voces encimadas, parpadeo de 1/8


def rejilla(n, t0, t1, finos=4):
    """n entradas entre t0 y t1, todas en el pulso: primero cada 1/2, luego cada 1/4 y las últimas cada 1/8 de segundo."""
    for c in range(finos, n + 1):
        for b in range(0, n - c + 1):
            a = n - c - b
            if abs(0.5 * a + 0.25 * b + 0.125 * c - (t1 - t0)) < 1e-6:
                iv = [0.5] * a + [0.25] * b + [0.125] * c; ts, t = [], t0
                for x in iv: ts.append(round(t, 3)); t += x
                return ts
    r = 0.82; base = (t1 - t0) * (1 - r) / (1 - r ** n); ts, t = [], t0       # sin solución exacta: curva continua
    for i in range(n): ts.append(round(t, 3)); t += base * r ** i
    return ts


def golpes_coro():
    """Entrada de cada voz del coro, en el pulso de la música, desde T['coro'] hasta el tramo encimado."""
    return rejilla(len(SEL), T["coro"], CAIDA - ENCIMA)


GOLPES = golpes_coro()


def golpes_ia():
    """Coro de IA: entradas que se aceleran desde T['ia'] hasta la tarjeta «LATAM + AI»."""
    n = len(SELIA); t0, t1 = T["ia"], T["hecha"] - TARJETA_IA
    if not n: return []
    fin1 = math.ceil((t0 + SELIA[0]["dur"] + 0.02) * 8) / 8          # la frase completa, y el siguiente golpe en el octavo que sigue
    return [t0] + rejilla(n - 1, fin1, t1, finos=2)


GOLPES_IA = golpes_ia()


# ---------- lectura ----------
_CAP = {}
def clip(nombre, seg):
    """Cuadro del clip de archivo (1920×1080) en el segundo `seg`, recortado al centro en vertical y llevado a 1080×1920."""
    if nombre not in _CAP: _CAP[nombre] = [cv2.VideoCapture(str(N / f"{nombre}.mp4")), -1, None]
    c = _CAP[nombre]; total = int(c[0].get(cv2.CAP_PROP_FRAME_COUNT)); k = max(0, min(total - 1, int(seg * FPS)))
    if k != c[1]:
        if k != c[1] + 1: c[0].set(cv2.CAP_PROP_POS_FRAMES, k)
        ok, im = c[0].read()
        if ok:
            h, w = im.shape[:2]; cw = int(h * 9 / 16); x0 = (w - cw) // 2
            c[1], c[2] = k, cv2.resize(im[:, x0:x0 + cw], (W, H), interpolation=cv2.INTER_CUBIC)
    return c[2]


_PROD = {}
def pantalla(nombre, k):
    fs = _PROD.setdefault(nombre, sorted((P / nombre).glob("f_*.jpg")))
    im = cv2.imread(str(fs[max(0, min(len(fs) - 1, int(k)))])); im = m.oscuro(im, nombre in ("kelsen",))
    h, w = im.shape[:2]; esc = H / h * 1.0; im = cv2.resize(im, (int(w * esc), H), interpolation=cv2.INTER_AREA)
    x0 = max(0, (im.shape[1] - W) // 2 - int(im.shape[1] * 0.12)); return im[:, x0:x0 + W].copy()


def acercar(im, k, cx=W / 2, cy=H / 2):
    if abs(k - 1) < 1e-4: return im
    M = np.array([[k, 0, cx * (1 - k)], [0, k, cy * (1 - k)]], np.float32)
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)


def lleno(col): return np.full((H, W, 3), col, np.uint8)


def ajustar_texto(txt, ancho, tam, peso=700):
    """Tamaño de letra para que `txt` quepa en `ancho` px."""
    a, _ = m.parche(txt, tam, peso); return min(tam, int(tam * ancho / max(1, a.shape[1])))


def flash(im, k, dur=0.07, fuerza=90):
    return np.clip(im.astype(np.float32) + fuerza * (1 - k / dur), 0, 255).astype(np.uint8) if k < dur else im


# ---------- tramos ----------
_GLOBO = None
def globo(t, luz=1.0, radio=560, lon=(-80, -62)):
    global _GLOBO
    if _GLOBO is None: _GLOBO = m.Globo(C / "archivo" / "nasa_blackmarble_2016_3km.jpg", ancho=4096)
    k = min(1.0, t / 4.0); return _GLOBO.cuadro(mix(lon[0], lon[1], k), -14, radio * mix(1.0, 1.08, ease(k)), W / 2, H / 2 + 60, luz=1.25 * luz)


_RJ = {r["tramo"]: r for r in json.loads((D / "coro" / "real.json").read_text())}
FRIO_SEL = [_RJ[t] for t in ("KC8todIqwZ0_0034.76", "D0wABHYJBqI_0167.16", "kHd2pzxOzvc_0132.68", "juLINnx2sDk_0052.24") if t in _RJ]


def frio(t):
    """0 → 0,5 s: cuatro caras reales diciendo «LATAM», una cada 1/8 de segundo; destello y entra la Tierra."""
    i = min(len(FRIO_SEL) - 1, int(t / 0.125)); s = FRIO_SEL[i]; k = t - i * 0.125
    ims, mks, enc, cx, corte = cargar_real(s["tramo"]); n = min(len(ims) - 1, int(k * FPS) + 4)
    return lleno_real(s, None, k, "LATAM", ims[n], cx, bb=_BB.get(("real", s["tramo"])))


TROZOS = {"en": [1, 3, 1, 1, 2], "es": [1, 2, 2, 2, 1, 1]}[IDIOMA]     # Everyone | wants to know | where | AI | goes next.
CLAVE = {"ai", "ia", "inteligencia", "artificial"}


def trozos():
    ws = palabras("pregunta"); ali = D / "coro" / "pregunta_ali.json"              # tiempos reales de cada palabra (alineación forzada de la voz)
    if ali.exists():
        a = json.loads(ali.read_text()).get(IDIOMA)
        if isinstance(a, list) and len(a) == len(ws): ws = [(w, T["pregunta"] + FR["pregunta"]["i"] * 0 + x[1]) for (w, _), x in zip(ws, a)]
    tam = TROZOS if sum(TROZOS) == len(ws) else [1] * len(ws); out, j = [], 0
    for n in tam: out.append((" ".join(w for w, _ in ws[j:j + n]), ws[j][1] - 0.04)); j += n
    return out


TROZOS_P = trozos()


def es_clave(txt): return any(w.strip(".,").lower() in CLAVE for w in txt.split())


def apertura(t):
    """0 → gancho: la pregunta en tarjetas a pantalla completa, un trozo por golpe de voz (Tierra, negro, teal en «AI»)."""
    if t < T["futuro"] - 0.15:
        c = max([j for j, (_, t0) in enumerate(TROZOS_P) if t >= t0], default=-1)
        if c < 0: return m.grano(globo(t), int(t * FPS), 5.0)      # el primer cuadro es la Tierra sola: empalma con el final
        txt, t0 = TROZOS_P[c]; k = t - t0; clave = es_clave(txt); antes = c > 0 and es_clave(TROZOS_P[c - 1][0])
        if clave and not antes: im = lleno(m.TEAL); col = (10, 10, 10)
        elif clave:             im = lleno((6, 6, 6)); col = m.TEAL
        elif c % 2 == 0:        im = acercar((globo(t).astype(np.float32) * 0.5).astype(np.uint8), 1 + 0.07 * c + 0.03 * k); col = m.BLANCO
        else:                   im = lleno((6, 6, 6)); col = m.BLANCO
        tam = ajustar_texto(txt, 960, 420 if len(txt) <= 3 else 230, 800)
        m.texto(im, txt, W / 2, H / 2, int(tam * (1 + 0.1 * (1 - sal(k / 0.12)))), 800, col, 1.0)
        return flash(m.grano(im, int(t * FPS), 5.0), k, 0.05, 0 if clave and not antes else 70)
    if GI: return gancho(t)
    # «The future is…»: papel, palabra por palabra, en grande
    im = lleno(PAPEL); ws = palabras("futuro"); k = t - (T["futuro"] - 0.15)
    tam = 150; y0 = 760
    for j, (w, tw) in enumerate(ws):
        a = sal((t - tw + 0.05) / 0.1); m.texto(im, w, W / 2, y0 + j * 190 + 14 * (1 - a), tam, 700, TINTA, a)
    return flash(im, k, 0.06, 40)


GANCHO = D / "coro" / "gancho" / "en"      # el de UTPL era un narrador sobre imágenes de apoyo; en español va la misma voz con el texto traducido
GI = json.loads((GANCHO / "info.json").read_text()) if (GANCHO / "info.json").exists() else None
if GI and IDIOMA == "es": GI["palabras"] = [[{"the": "el", "future": "futuro", "of": "de"}.get(w, w), tw] for w, tw in GI["palabras"]]
_GF = []


def gancho(t):
    """Una persona real dice «the future of…» / «el futuro de…»; se corta justo antes de la región y entra el coro."""
    if not _GF: _GF.extend(cv2.imread(str(f)) for f in sorted((GANCHO / "f").glob("*.jpg")))
    k = t - T["futuro"]; n = int(np.clip((k + GI["pre"]) * FPS, 0, len(_GF) - 1)); f = _GF[n]
    s = {"canal": GI["canal"], "id": GI["id"]}
    im = lleno_real(s, None, k + 0.15, "", f, f.shape[1] / 2)
    texto = " ".join(w for w, tw in GI["palabras"] if k >= tw - 0.03)
    if texto:
        tx = texto[0].upper() + texto[1:] + ("…" if k >= GI["palabras"][-1][1] else "")
        m.texto(im, tx, W / 2, 1330, ajustar_texto("The future of…", 960, 130, 800), 800, m.BLANCO, 1.0, "mm", 0, sombra=0.7)
    return im


def partir(ws, n):
    lineas, cur = [], []
    for w in ws:
        if cur and len(" ".join(cur + [w])) > n: lineas.append(cur); cur = []
        cur.append(w)
    return lineas + [cur]


CIUDAD = ["medellin1", "bogota1", "cdmx1", "mercado", "calle1", "medellin3", "bogota2", "cdmx2", "calle2", "ciudad2", "medellin2", "ciudad1"]


_RC = {}; _BB = {}
QUEMADO = {"RYVgWlg5DV8_0006.56": (0.600, 0.660, 0.22, 0.78)}       # UBA Investigación: «América Latina?» quemado encima de la palabra
def cargar_real(tramo, base="real"):
    """Cuadros y máscaras del tramo, y el encuadre: la persona escalada para que de la coronilla al corte midan ~1150 px."""
    if (base, tramo) in _RC: return _RC[(base, tramo)]
    d = D / "coro" / base / tramo; fs = sorted((d / "f").glob("*.jpg")); ims = [cv2.imread(str(f)) for f in fs]
    if tramo in QUEMADO:                      # subtítulo quemado en el video: se rellena con lo que lo rodea
        y0, y1, x0, x1 = QUEMADO[tramo]
        for j, im in enumerate(ims):
            h, w = im.shape[:2]; mk = np.zeros((h, w), np.uint8); b = im[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]
            mk[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)] = (cv2.cvtColor(b, cv2.COLOR_BGR2GRAY) > 185).astype(np.uint8) * 255
            ims[j] = cv2.inpaint(im, cv2.dilate(mk, np.ones((7, 7), np.uint8)), 6, cv2.INPAINT_TELEA)
    h, w = ims[0].shape[:2]; mks = []
    for f in fs:
        mk = cv2.imread(str(d / "m" / (f.stem + ".png")), 0); mks.append(cv2.resize(mk, (w, h)).astype(np.float32) / 255 if mk is not None else np.zeros((h, w), np.float32))
    corte = int(h * 0.69)
    fade = np.clip((corte - np.arange(h)) / (h * 0.06), 0, 1)[:, None]; mks = [mk * fade for mk in mks]
    # si hay varias personas, se queda la que más mueve la cabeza (quien habla)
    u8 = (np.max(np.stack(mks), 0) > 0.5).astype(np.uint8); n_c, lab, st, _ = cv2.connectedComponentsWithStats(u8)
    comps = [c for c in range(1, n_c) if st[c, cv2.CC_STAT_AREA] > 0.15 * max(st[1:, cv2.CC_STAT_AREA].max(), 1)] if n_c > 1 else []
    if len(comps) > 1:
        g = [cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32) for im in ims]; mov = {}
        for c in comps:
            x, y, ww, hh = st[c, :4]; cab = (slice(y, y + int(hh * 0.4)), slice(x, x + ww))
            mov[c] = float(np.mean([np.abs(g[i][cab] - g[i - 1][cab]).mean() for i in range(1, len(g))]))
        quien = max(mov, key=mov.get); sel = (lab == quien).astype(np.float32)
        sel = cv2.dilate(sel, np.ones((25, 25), np.uint8)); mks = [mk * sel for mk in mks]
    u = np.max(np.stack(mks), 0) > 0.5; ys, xs = np.where(u)
    if len(ys) >= 500: _BB[(base, tramo)] = (int(ys.min()), int(ys.max()))
    if len(ys) < 500: enc, cx = None, w / 2
    else:
        y0, x0, x1 = ys.min(), np.percentile(xs, 2), np.percentile(xs, 98); alto = max(40, corte - y0)
        esc = min(1000 / alto, 1150 / max(40, x1 - x0)); cx = (x0 + x1) / 2
        enc = np.array([[esc, 0, W / 2 - cx * esc], [0, esc, H - 300 - corte * esc]], np.float32)
    _RC[(base, tramo)] = (ims, mks, enc, cx, corte); return _RC[(base, tramo)]


CREDITOS = json.loads((D / "coro" / "creditos.json").read_text()) if (D / "coro" / "creditos.json").exists() else {}


def corto(canal, vid=""):
    canal = CREDITOS.get(vid, canal)
    return {"CAF -banco de desarrollo de Latam y el Caribe-": "CAF", "Banco Interamericano de Desarrollo": "BID"}.get(canal, canal.split("|")[0].split(":")[0].strip())


def real(s, i, k, pal, encimado):
    """Una voz real: su video corre sincronizado con su audio. Estilos papel, noche y foto, alternados."""
    ims, mks, enc, cx, corte = cargar_real(s["tramo"], s.get("base", "real")); n = min(len(ims) - 1, int(k * FPS) + 3)       # +3: los cuadros empiezan 0,1 s antes de la voz
    nr = sum(1 for x in SEL[:i] if x.get("tramo")); estilo = ("noche", "papel")[nr % 2] if "recorte" in sys.argv else ("original" if "franja" in sys.argv else "lleno")
    if enc is None and estilo not in ("original", "lleno"): estilo = "tarjeta"
    if estilo == "lleno":                     # la palabra crece con cada voz: de 60 % a pantalla llena en el último segundo
        return lleno_real(s, i, k, pal, ims[n], cx, bb=_BB.get((s.get("base", "real"), s["tramo"])), esc=1.0 if encimado else 0.6 + 0.3 * i / max(1, len(SEL) - 1))
    tam = ajustar_texto(pal, 960, 300 if pal == "LATAM" else 190, 800); y_pal = 470
    if estilo == "tarjeta":
        im = lleno((8, 8, 8)); m.texto(im, pal, W / 2, H / 2, tam, 800, m.TEAL, 1.0)
    elif estilo == "original":            # el cuadro completo tal cual se ve en YouTube: color, fondo, rótulos y logos reales
        f = ims[n]; h, w = f.shape[:2]; fw = W; fh = int(h * W / w)          # el cuadro completo, sin recortar
        if fh > 1000: fh = 1000; fw = int(w * fh / h)                          # video vertical: cabe entero, con bordes negros
        g = cv2.resize(f, (fw, fh), interpolation=cv2.INTER_AREA)
        g = cv2.convertScaleAbs(g, alpha=1.05, beta=-6)
        im = lleno((8, 8, 8)); y0 = (H - fh) // 2 + 120; x0 = (W - fw) // 2; im[y0:y0 + fh, x0:x0 + fw] = g
        m.texto(im, pal, W / 2, y0 - 190, tam, 800, m.TEAL if pal == "LATAM" else m.BLANCO, 1.0)
        pie = f"{corto(s['canal'], s.get('id', ''))} · CC BY"; m.texto(im, pie, W / 2, y0 + fh + 50, 24, 500, GRIS, 0.9, "mm", 0.08)
        m.texto(im, f"{i + 1:02d}", 90, 360, 26, 600, GRIS, 0.8, "lm", 0.1)
        return flash(im, k, 0.04, 50)
    elif estilo == "foto":
        f = ims[n]; h, w = f.shape[:2]; ch = corte; cw = int(ch * 9 / 16); x0 = int(np.clip(cx - cw / 2, 0, w - cw))
        im = cv2.resize(f[:ch, x0:x0 + cw], (W, H), interpolation=cv2.INTER_CUBIC); im = m.mono(im, 1.3); im = (im.astype(np.float32) * 0.8).astype(np.uint8)
        m.texto(im, pal, W / 2, 1380, tam, 800, m.BLANCO, 1.0, "mm", 0, sombra=0.9)
    else:
        fr = cv2.warpAffine(ims[n], enc, (W, H)); mk = cv2.warpAffine(mks[n], enc, (W, H))
        if estilo == "papel":
            im = lleno(PAPEL); m.texto(im, pal, W / 2, y_pal, tam, 800, TINTA, 1.0)
            p = m.mono(fr, 1.35).astype(np.float32); im = (im * (1 - mk[..., None]) + p * mk[..., None]).astype(np.uint8)
        else:
            base = (m.niveles(fr, 15, 235).astype(np.float32) * mk[..., None]).astype(np.uint8)
            im = (m.trama(base, 9).astype(np.float32) * np.clip(mk * 1.5, 0, 1)[..., None]).astype(np.uint8)
            m.texto(im, pal, W / 2, y_pal, tam, 800, m.TEAL, 1.0)
    pie = f"{corto(s['canal'], s.get('id', ''))} · CC BY"; m.texto(im, pie, W / 2, 1585, 24, 500, (120, 120, 120) if estilo == "papel" else GRIS, 0.9, "mm", 0.08)
    m.texto(im, f"{i + 1:02d}", 90, 360, 26, 600, (120, 120, 120) if estilo == "papel" else GRIS, 0.8, "lm", 0.1)
    return flash(im, k, 0.04, 0 if estilo == "papel" else 50)


_VC = {}; _VF = {}
def video(ruta, seg, cx=None, alto=0.80):
    """Un cuadro de un video real, recortado 9:16 hacia cx (o al centro), escalado a pantalla completa y con la corrección común."""
    ruta = str(ruta)
    if ruta not in _VC: _VC[ruta] = cv2.VideoCapture(ruta)
    cap = _VC[ruta]; fps = cap.get(cv2.CAP_PROP_FPS) or 30; nf = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); j = int(np.clip(seg * fps, 0, nf - 1))
    clave = (ruta, j, cx, alto)
    if clave not in _VF:
        cap.set(cv2.CAP_PROP_POS_FRAMES, j); ok, f = cap.read()
        if not ok: f = np.zeros((1080, 1920, 3), np.uint8)
        h, w = f.shape[:2]; ch = int(h * alto); cw = int(ch * W / H); c = w / 2 if cx is None else cx * w
        x0 = int(np.clip(c - cw / 2, 0, w - cw)); im = cv2.resize(f[:ch, x0:x0 + cw], (W, H), interpolation=cv2.INTER_CUBIC)
        if len(_VF) > 400: _VF.clear()
        _VF[clave] = im
    return _VF[clave]


def latigo(im, e, signo=1):
    """Barrido de cámara: desplazamiento lateral con desenfoque de movimiento (e = 0 quieto, 1 máximo)."""
    if e <= 0.01: return im
    dx = signo * W * 0.38 * e; k = max(3, int(90 * e)) | 1
    im = cv2.warpAffine(im, np.float32([[1, 0, dx], [0, 1, 0]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    return cv2.blur(im, (k, 1))


_CURVA = None
def grado(im, n=0, grano=5.0):
    """Corrección común: curva en S, sombras hacia el verde azulado y luces cálidas, saturación contenida, viñeta y grano."""
    global _CURVA
    if _CURVA is None:
        x = np.arange(256) / 255.0
        sc = np.clip(0.5 + (x - 0.5) * 1.12 + 0.06 * np.tanh((x - 0.5) * 4) , 0, 1)
        b = np.clip(sc + 0.025 * (1 - x) ** 2, 0, 1); g = np.clip(sc + 0.012 * (1 - x) ** 2, 0, 1); r = np.clip(sc + 0.03 * x ** 2 - 0.012 * (1 - x) ** 2, 0, 1)
        _CURVA = [(c * 255).astype(np.uint8) for c in (b, g, r)]
        yy, xx = np.mgrid[0:H, 0:W]; d = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.75)) ** 2)
        globals()["_VIN"] = np.clip(1.15 - 0.55 * d ** 2, 0.55, 1.0)[..., None].astype(np.float32)
    if im.shape[:2] != (H, W): return im
    out = np.dstack([cv2.LUT(im[..., c], _CURVA[c]) for c in range(3)]).astype(np.float32)
    gr = out.mean(2, keepdims=True); out = gr + (out - gr) * 0.9
    out = np.clip(out * _VIN, 0, 255).astype(np.uint8)
    return m.grano(out, n, grano) if grano else out


def encuadre(s, f, cx, bb=None):
    """Recorte 9:16 hacia quien habla (x0, y0, ancho, alto) en el cuadro original."""
    h, w = f.shape[:2]
    if h / w >= H / W: cw, ch = w, int(w * H / W); x0, y0 = 0, max(0, (h - ch) // 2)
    else:                                     # horizontal: solo el 80 % de arriba (los rótulos viven abajo) y hacia quien habla
        ch = int(h * (0.68 if s.get("canal", "").startswith("CAF") else 0.80)); y0 = 0
        if bb and (bb[1] - bb[0]) < 0.55 * h:          # persona chica en el cuadro (llamada dividida, plano abierto): encuadre a su cabeza
            ch = int(min(ch, max(1.5 * (bb[1] - bb[0]), 0.45 * h))); y0 = int(np.clip(bb[0] - 0.12 * ch, 0, h - ch))
        cw = int(ch * W / H); x0 = int(np.clip(cx - cw / 2, 0, w - cw))
    return x0, y0, cw, ch


def lleno_real(s, i, k, pal, f, cx, y_pal=1330, bb=None, esc=1.0):
    """La persona a pantalla completa con su fondo real: recorte 9:16 hacia quien habla, empuje de cámara al entrar."""
    x0, y0, cw, ch = encuadre(s, f, cx, bb)
    im = cv2.resize(f[y0:y0 + ch, x0:x0 + cw], (W, H), interpolation=cv2.INTER_CUBIC)
    im = acercar(im, 1.10 - 0.10 * sal(k / 0.3)); im = grado(im, int(k * 1000) % 97)
    sombra = np.clip((np.arange(H) - H * 0.52) / (H * 0.3), 0, 1)[:, None, None] * 0.7; im = (im * (1 - sombra)).astype(np.uint8)
    tam = int(ajustar_texto(pal or "x", 980, 300 if pal in ("LATAM", "AI", "IA") else 170, 800) * esc)
    if pal: m.texto(im, pal, W / 2, y_pal, int(tam * (1 + 0.06 * (1 - sal(k / 0.15)))), 800, m.TEAL if pal in ("LATAM", "AI", "IA") else m.BLANCO, 1.0, "mm", 0, sombra=0.7)
    pie = f"{corto(s['canal'], s.get('id', ''))} · CC BY"; m.texto(im, pie, W / 2, 1585, 24, 500, (225, 225, 225), 0.85, "mm", 0.08, sombra=0.8)
    if i is not None: m.texto(im, f"{i + 1:02d}", 90, 360, 26, 600, (225, 225, 225), 0.8, "lm", 0.1)
    return flash(im, k, 0.04, 60)


def coro(t):
    """El coro: cada voz es un corte. Tarjeta negra, tarjeta blanca o ciudad en trama, con la palabra que dice esa voz."""
    if t >= CAIDA - SILENCIO: return lleno((0, 0, 0))
    i = max(j for j, g in enumerate(GOLPES) if g <= t) if t >= GOLPES[0] else 0
    if t >= CAIDA - ENCIMA:                      # el último segundo: todas a la vez, parpadeo de 1/8 s
        i = len(SEL) - 1 - int((t - (CAIDA - ENCIMA)) / 0.125) % len(SEL)
    s = SEL[i]; k = t - (GOLPES[i] if t < CAIDA - ENCIMA else CAIDA - ENCIMA + int((t - (CAIDA - ENCIMA)) / 0.125) * 0.125)
    pal = PALABRA[s["pat"]]
    if s.get("tramo"): return real(s, i, k, pal, t >= CAIDA - ENCIMA)
    estilo = i % 3 if t < CAIDA - ENCIMA else (i % 2) * 2
    if estilo == 0:   im = lleno((8, 8, 8)); col = m.TEAL if pal == "LATAM" else m.BLANCO
    elif estilo == 1: im = lleno(PAPEL); col = TINTA
    else:
        im = m.trama(m.niveles(clip(CIUDAD[i % len(CIUDAD)], 2 + k), 10, 235), 12); im = (im.astype(np.float32) * 0.55).astype(np.uint8); col = m.BLANCO
    tam = ajustar_texto(pal, 940, 330 if pal == "LATAM" else 200, 800)
    esc = 1 + 0.05 * (1 - sal(k / 0.18)); m.texto(im, pal, W / 2, H / 2, int(tam * esc), 800, col, 1.0)
    m.texto(im, f"{i + 1:02d}", 90, 360, 26, 600, GRIS, 0.8, "lm", 0.1)
    return flash(im, k, 0.05, 60 if estilo != 1 else 0)


def coro_ia(t):
    """Segundo coro: personas reales diciendo «AI» / «inteligencia artificial»; cierra con «LATAM + AI»."""
    if not SELIA or t >= T["hecha"] - TARJETA_IA:
        k = t - (T["hecha"] - TARJETA_IA); im = lleno((4, 4, 4)); tam = 210
        m.texto(im, "LATAM", W / 2, H / 2 - 150, tam, 800, m.BLANCO, 1.0)
        m.texto(im, "+ " + ("IA" if IDIOMA == "es" else "AI"), W / 2, H / 2 + 110, int(tam * (1 + 0.08 * (1 - sal(k / 0.15)))), 800, m.TEAL, sal(k / 0.08))
        return flash(im, k, 0.06, 160)
    i = max(j for j, g in enumerate(GOLPES_IA) if g <= t) if t >= GOLPES_IA[0] else 0; s = dict(SELIA[i], base="real_ia")
    k = t - GOLPES_IA[i]; ims, mks, enc, cx, corte = cargar_real(s["tramo"], "real_ia"); n = min(len(ims) - 1, int(k * FPS) + 3)
    return lleno_real(s, None, k, PALABRA[s["pat"]], ims[n], cx, bb=_BB.get(("real_ia", s["tramo"])))


# 4 × 4: las 14 voces del coro (la del gancho al centro) y dos del coro de IA
MURO = [(SEL[j], "real") for j in (3, 7, 11, 1, 9, 0, 13, 5, 10, 12, 6, 2, 8, 4)]
MURO = MURO[:14] + [(dict(SELIA[j]), "real_ia") for j in (2, 4) if j < len(SELIA)]
ECOS = [(0, 1.0), (0.21, 0.45), (0.42, 0.25), (0.63, 0.13), (0.84, 0.07)]


def celda(s, base, kk, cw, ch):
    """Una cara del muro, en cámara lenta (0,35×) desde su «LATAM», con mezcla entre cuadros para que no salte."""
    ims, mks, enc, cx, corte = cargar_real(s["tramo"], base); pos = min(len(ims) - 1.001, 3 + kk * 0.35 * FPS); n0 = int(pos); a = pos - n0
    f = ims[n0] if a < 0.05 else cv2.addWeighted(ims[n0], 1 - a, ims[n0 + 1], a, 0)
    x0, y0, w0, h0 = encuadre(s, f, cx, _BB.get((base, s["tramo"])))
    return cv2.resize(f[y0:y0 + h0, x0:x0 + w0], (cw, ch), interpolation=cv2.INTER_AREA)


def caida(t):
    """La caída: el muro de caras estalla desde el centro, en cámara lenta, con «LATAM» enorme; la cámara atraviesa la palabra."""
    k = t - CAIDA; im = np.zeros((H, W, 3), np.uint8); cw, ch = W // 4, H // 4
    for j, (s, base) in enumerate(MURO):
        r, c = divmod(j, 4); d = math.hypot((c + 0.5) / 4 - 0.5, (r + 0.5) / 4 - 0.5) / 0.53
        if k < 0.1 * d: continue                                     # estalla del centro hacia afuera en 3 cuadros
        im[r * ch + 3:(r + 1) * ch - 3, c * cw + 3:(c + 1) * cw - 3] = celda(s, base, k, cw - 6, ch - 6)
    pulso = sum(g * math.exp(-(k - dt) / 0.09) for dt, g in ECOS if k >= dt)          # el muro late con el eco de «LATAM»
    im = (grado(im, int(t * FPS)).astype(np.float32) * (0.5 + 0.22 * pulso)).astype(np.uint8)
    tam = ajustar_texto("LATAM", 1010, 380, 800); m.texto(im, "LATAM", W / 2, H / 2, int(tam * (1 + 0.15 * (1 - sal(k / 0.15)))), 800, m.TEAL, 1.0, "mm", 0, sombra=0.8)
    em = sal((t - (T["compra"] - 0.22)) / 0.22)          # los últimos 0,22 s: la cámara atraviesa la palabra
    im = acercar(im, 1 + 0.04 * k + 5.0 * em ** 2.2); return flash(im, k, 0.1, 200)


CIUDADES_15 = ["medellin1", "bogota1", "cdmx1", "medellin3"]


def compra(t):
    """15×: Latin America buys 15× more AI than it funds (ILIA 2026, p. 66)."""
    k = t - T["compra"]; dur = T["construye"] - T["compra"]
    i = min(len(CIUDADES_15) - 1, int(k / 1.0)); u = k - i        # una ciudad por compás; sin caras: la única voz es la de la frase
    im = m.color(clip(CIUDADES_15[i], 2 + u * 0.8), 1.1, 1.05)
    im = grado(acercar(im, 1.1 - 0.05 * u), int(t * FPS)); im = (im.astype(np.float32) * 0.42).astype(np.uint8)
    if i: im = flash(im, u, 0.04, 40)
    m.texto(im, TX["compra_a"], W / 2, 640, ajustar_texto(TX["compra_a"], 900, 84, 600), 600, m.BLANCO, sal(k / 0.2), "mm", 0, sombra=0.6)
    v = 1 + 14 * ease((k - 0.6) / 1.4); m.texto(im, f"{v:.0f}×", W / 2, 920, 420, 800, m.TEAL, sal((k - 0.5) / 0.15), "mm", 0, sombra=0.5)
    m.texto(im, TX["compra_b"], W / 2, 1220, ajustar_texto(TX["compra_b"], 900, 84, 600), 600, m.BLANCO, sal((k - 1.7) / 0.25), "mm", 0, sombra=0.6)
    a0, desfase = REALES["compra"][1], REALES["compra"][3]; t0 = T["compra"] + desfase - a0      # «consume» 2,12 s y 3,87 s en el original
    for j, (tx, ts) in enumerate(zip(TX["cita"], (2.12, 3.87))):
        m.texto(im, tx, W / 2, 1380 + j * 58, ajustar_texto(TX["cita"][0], 960, 48, 550), 550, (235, 235, 235), sal((t - (t0 + ts)) / 0.1), "mm", 0, sombra=0.8)
    m.texto(im, "NT593 Negocios & Tecnología · CC BY", W / 2, 1490, 24, 500, (180, 180, 180), sal((k - 0.2) / 0.3), "mm", 0.08)
    m.texto(im, TX["fuente15"], W / 2, 1575, 24, 500, (170, 170, 170), sal((k - 1.9) / 0.3), "mm", 0.06)
    return im


_CO = D / "fuentes" / "construye"
# de la materia prima a la máquina y al código: (toma, segundo de inicio, velocidad, centro del recorte 9:16)
TOMAS_C = [(_CO / "fundicion1.mp4", 2.0, 0.5, 0.42), (_CO / "fundicion2.mp4", 3.0, 0.6, 0.5),
           (_CO / "soldadura.mp4", 1.0, 1.0, 0.62), (_CO / "robot1_lento.mp4", 2.5, 1.0, 0.62), (N / "chispas3.mp4", 2.0, 1.0, 0.5),
           (N / "soldar3.mp4", 2.0, 1.0, 0.5), (_CO / "robot2_lento.mp4", 7.0, 1.0, 0.45), (N / "impresora2.mp4", 2.0, 1.0, 0.5),
           (N / "codigo3.mp4", 2.0, 1.0, 0.3), (N / "cables.mp4", 2.0, 1.0, 0.5), (_CO / "laser2.mp4", 11.0, 1.0, 0.5),
           (N / "soldar2.mp4", 2.0, 1.0, 0.5), (_CO / "fundicion1.mp4", 8.0, 1.0, 0.6), (N / "impresora1.mp4", 2.0, 1.0, 0.5),
           (N / "codigo2.mp4", 2.0, 1.0, 0.4), (N / "soldar4.mp4", 2.0, 1.0, 0.5)]


def cortes_c():
    """Dos tomas lentas de medio compás; luego a 1/8 hasta el último segundo y a 1/16 hasta el coro de IA."""
    t0, t1 = T["construye"], T["ia"]; cs = [t0, t0 + 0.5]; t = t0 + 1.0
    while t < t1 - 1.0 - 1e-6: cs.append(t); t += 0.25
    while t < t1 - 1e-6: cs.append(t); t += 0.125
    return cs


CORTES_C = cortes_c()


def palabras_c():
    """Palabras de la frase con su segundo real (alineación forzada de la voz): línea 0 pequeña, 1 hueca, 2 sólida en teal."""
    ali = json.loads((D / "coro" / "construye_ali.json").read_text())[IDIOMA]; b = T["construye"] - 0.04 - 0.03
    dist = {"en": [("So", 0), ("it", 0), ("started", 0), ("BUILDING", 1), ("ITS", 2), ("OWN.", 2)],
            "es": [("Así", 0), ("que", 0), ("empezó", 0), ("a", 0), ("CONSTRUIR", 1), ("LA", 2), ("SUYA.", 2)]}[IDIOMA]
    return [(w, b + x[1], ln) for (w, ln), x in zip(dist, ali)]


PAL_C = palabras_c()
GOLPES_C = [(tw, 0.18 if j == 0 else 0.1 if j == 1 else 0.2) for j, (_, tw, ln) in enumerate([p for p in PAL_C if p[2] > 0])]


_BANDA_C = np.exp(-((np.arange(H, dtype=np.float32) - 930) / 330) ** 2)[:, None, None]


_MK = {}
def mascara(txt, x, y, tam, peso):
    """Máscara de pantalla completa (0–1) con el texto centrado en (x, y)."""
    k = (txt, int(x), int(y), tam, peso)
    if k not in _MK:
        if len(_MK) > 80: _MK.clear()
        a, _ = m.parche(txt, tam, peso); h, w = a.shape; mk = np.zeros((H, W), np.float32)
        x0, y0 = int(round(x - w / 2)), int(round(y - h / 2)); xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
        if xb > xa and yb > ya: mk[ya:yb, xa:xb] = a[ya - y0:yb - y0, xa - x0:xb - x0]
        _MK[k] = mk
    return _MK[k]


def construye(t):
    """«So it started building its own»: metal fundido, chispas, robots, placas y código; la frase se apila como bloques."""
    i = max(j for j, c in enumerate(CORTES_C) if t >= c - 1e-6); u = t - CORTES_C[i]; lento = i < 2
    ruta, s0, vel, cx = TOMAS_C[i % len(TOMAS_C)]
    base = video(ruta, s0 + u * vel, cx, 1.0)
    base = grado(acercar(base, 1.12 - 0.1 * u if lento else 1 + 0.07 * (1 - sal(u / 0.1))), int(t * FPS)).astype(np.float32)
    im = base * (0.66 if lento else 0.5) * (1 - 0.38 * _BANDA_C)          # el metal sigue caliente; se oscurece sobre todo la franja del texto
    # tamaños y posiciones de las tres líneas
    lineas = [[p for p in PAL_C if p[2] == ln] for ln in range(3)]
    txt = [" ".join(w for w, _, _ in l) for l in lineas]
    tam = [ajustar_texto(txt[0], 900, 112, 650), ajustar_texto(txt[1], 1000, 300, 800), ajustar_texto(txt[2], 1000, 300, 800)]
    y1 = 905; ys = [y1 - tam[1] * 0.62 - tam[0] * 0.55, y1, y1 + tam[1] * 0.5 + tam[2] * 0.55]
    crece = 1 + 0.035 * max(0.0, t - (T["ia"] - 0.5)) / 0.5            # el bloque se acerca justo antes del coro de IA
    # línea 1 hueca: la toma se ve a través de las letras, encendida
    mk = np.zeros((H, W), np.float32)
    for ln in (1, 2):
        a_lin, _ = m.parche(txt[ln], tam[ln], 800); x = W / 2 - a_lin.shape[1] / 2 + 4
        for w, tw, _ in lineas[ln]:
            aw, _ = m.parche(w + " ", tam[ln], 800); a = sal((t - tw) / 0.09); cxw = x + m.parche(w, tam[ln], 800)[0].shape[1] / 2 - 4
            if a > 0:
                s = int(tam[ln] * crece * (1 + 0.3 * (1 - a) ** 2)); yy = ys[ln] - 70 * (1 - a) ** 2
                xx = W / 2 + (cxw - W / 2) * crece; yy = H / 2 + (yy - H / 2) * crece
                if ln == 1: mk = np.maximum(mk, mascara(w, xx, yy, s, 800) * a)
                else:
                    sombra = cv2.GaussianBlur(mascara(w, xx, yy + 6, s, 800), (0, 0), 14)[..., None] * 0.75 * a
                    im = im * (1 - sombra)
            x += aw.shape[1] - 8
    if mk.any():
        relleno = np.clip(base * 1.4 + 40, 0, 255) * 0.6 + 255 * 0.4
        brillo = cv2.GaussianBlur(mk, (0, 0), 22)[..., None]; m3 = mk[..., None]
        im = im * (1 - m3) + relleno * m3 + np.clip(base * 1.3, 0, 255) * brillo * 0.45
    im = np.clip(im, 0, 255).astype(np.uint8)
    for ln in (0, 2):                                                       # línea 0 pequeña, palabra por palabra; línea 2 sólida en teal
        a_lin, _ = m.parche(txt[ln], tam[ln], 650 if ln == 0 else 800); x = W / 2 - a_lin.shape[1] / 2 + 4
        for w, tw, _ in lineas[ln]:
            peso = 650 if ln == 0 else 800; aw, _ = m.parche(w + " ", tam[ln], peso); a = sal((t - tw) / (0.08 if ln == 0 else 0.09))
            if a > 0:
                if ln == 0: m.texto(im, w, x, ys[0] + 10 * (1 - a), tam[0], peso, m.BLANCO, a, "lm", 0, sombra=0.8)
                else:
                    cxw = x + m.parche(w, tam[ln], peso)[0].shape[1] / 2 - 4; s = int(tam[ln] * crece * (1 + 0.3 * (1 - a) ** 2))
                    m.texto(im, w, W / 2 + (cxw - W / 2) * crece, H / 2 + (ys[2] - 70 * (1 - a) ** 2 - H / 2) * crece, s, peso, m.TEAL, a, "mm", 0)
            x += aw.shape[1] - 8
    # temblor y destello en cada palabra grande que aterriza; destello corto en cada corte rápido
    dx = dy = 0.0; fl = 0.0
    for tw, _ in GOLPES_C:
        d = t - tw - 0.06
        if 0 <= d < 0.16: e = 1 - d / 0.16; dx += 12 * e * math.sin(d * 95); dy += 9 * e * math.cos(d * 77)
        if 0 <= d < 0.05: fl = max(fl, 55 * (1 - d / 0.05))
    if i == 0 and u < 0.08: fl = max(fl, 140 * (1 - u / 0.08))
    elif not lento and u < 0.03: fl = max(fl, 25)
    if dx or dy: im = cv2.warpAffine(im, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    return np.clip(im.astype(np.float32) + fl, 0, 255).astype(np.uint8) if fl else im


_TR = D / "fuentes" / "tramos"
RAFAGA_REAL = [("ciudad1", 2.0, None), (_TR / "FG-CrSTvwkc_0055.00.mp4", 0.6, 0.45), ("calle2", 2.0, None), (_TR / "Ks-sPWnwHQc_0181.76.mp4", 1.0, 0.5),
               ("medellin2", 2.0, None), (_TR / "9g3fzhbVyQI_0075.92.mp4", 1.0, 0.45), ("mercado", 2.0, None), (_TR / "_eeg2XYcKpg_1166.94.mp4", 1.0, 0.5),
               ("cdmx2", 2.0, None), (_TR / "DvbwsI1gTSE_0025.52.mp4", 1.0, 0.4)]
RAFAGA = [("medellin1", "umbral"), ("soldar1", "mono"), ("codigo1", "trama"), ("bogota1", "umbral"), ("teclado1", "mono"), ("mercado", "trama"),
          ("cdmx1", "umbral"), ("chispas1", "mono"), ("servidor", "trama"), ("calle1", "umbral"), ("soldar3", "mono"), ("medellin3", "trama"),
          ("pizarra", "umbral"), ("impresora2", "mono"), ("bogota2", "trama"), ("codigo3", "umbral")]


def hecha(t):
    """Ráfaga de manos y ciudades de la región; «Built in Latin America.» / «For Latin America.»."""
    k = t - T["hecha"]
    if k < 1.0:                               # «…but made in Latin America»: el panelista en el escenario
        im = video(D / "fuentes" / "frases" / "AgGU14DJBuA.mp4", 2.6 + k, 0.45, 0.78); u = k
        im = grado(acercar(im, 1.08 - 0.06 * k), int(t * FPS)); im = (im.astype(np.float32) * 0.8).astype(np.uint8)
        m.texto(im, "Collision · Global Startups · CC BY", W / 2, 1585, 22, 500, (220, 220, 220), 0.85, "mm", 0.08, sombra=0.8)
    else:                                     # ráfaga al cuarto de pulso: voces reales de la región y sus ciudades (las máquinas ya salieron en «construye»)
        i = int((k - 1.0) / 0.25) % len(RAFAGA_REAL); u = (k - 1.0) % 0.25; fu, seg, cx = RAFAGA_REAL[i]
        im = video(fu, seg + u, cx) if isinstance(fu, Path) else m.color(clip(fu, seg + u), 1.1, 1.0)
        im = grado(acercar(im, 1 + 0.06 * (1 - sal(u / 0.12))), int(t * FPS)); im = (im.astype(np.float32) * 0.62).astype(np.uint8)
    a0, desfase = REALES["hecha"][1], REALES["hecha"][3]
    vivo(im, t, T["hecha"] + desfase - a0, VIVO_HECHA, 800, 104)
    return im


# frase real de Collision: (palabra en pantalla, segundo de la palabra en el video original, ¿clave?) por línea
VIVO_HECHA = {"en": [[("Made", 2.67, 0), ("in", 2.87, 0), ("Latin", 3.01, 1), ("America.", 3.25, 1)],
                     [("Watch", 4.13, 0), ("this", 4.53, 0), ("space", 4.81, 0)],
                     [("for", 5.23, 0), ("Latin", 5.39, 1), ("America.", 5.67, 1)]],
              "es": [[("Hecha", 2.67, 0), ("en", 2.87, 0), ("América", 3.01, 1), ("Latina.", 3.25, 1)],
                     [("Atentos", 4.13, 0), ("a", 4.81, 0)],
                     [("América", 5.39, 1), ("Latina.", 5.67, 1)]]}[IDIOMA]


def vivo(im, t, t0, lineas, y0, tam, peso=750, paso=1.18):
    """Subtítulo palabra por palabra, como el referente: cada palabra entra cuando se dice; las clave, en teal."""
    y = y0; tam = min(ajustar_texto(" ".join(w for w, _, _ in ln), 950, tam, peso) for ln in lineas)     # un solo tamaño que quepa en todas
    for ln in lineas:
        frase = " ".join(w for w, _, _ in ln); a_lin, _ = m.parche(frase, tam, peso); x = W / 2 - a_lin.shape[1] / 2 + 4
        for w, ts, clave in ln:
            a = sal((t - (t0 + ts)) / 0.08); aw, _ = m.parche(w + " ", tam, peso)
            if a > 0: m.texto(im, w, x, y + 12 * (1 - a), int(tam * (1 + 0.08 * (1 - a))), peso, m.TEAL if clave else m.BLANCO, a, "lm", 0, sombra=0.8)
            x += aw.shape[1] - 8
        y += int(tam * paso)


PON = [("santiago", "Santiago Jiménez"), ("cristian", "Cristian Espinal"), ("jaime", "Jaime Cano")]


def ponentes(t):
    """Los tres ponentes en trama de puntos: uno por uno y luego juntos."""
    k = t - T["ponentes"]; dur = T["G"] - T["ponentes"]; uno = dur * 0.27; im = lleno((0, 0, 0))
    if k < 3 * uno:
        i = int(k / uno); u = k - i * uno; n, nom = PON[i]; a = sal(u / 0.1)
        mt.pegar(im, mt.retrato(n, 1000, 7), W / 2, 400, 1.0)            # el retrato entra de golpe con el destello: sin cuadros grises
        m.texto(im, nom, W / 2, 1450, 80, 650, m.BLANCO, a); m.texto(im, TX["roles"][i], W / 2, 1530, 32, 600, m.TEAL, a, "mm", 0.2)
        return flash(im, u, 0.06, 70)
    u = k - 3 * uno
    for i, (n, nom) in enumerate(PON):
        cx = (200, 540, 880)[i]; mt.pegar(im, mt.retrato(n, 440, 4), cx, 640)
        nn = nom.split(" "); m.texto(im, nn[0], cx, 1130, 38, 650, m.BLANCO); m.texto(im, nn[1], cx, 1174, 38, 650, m.BLANCO)
        m.texto(im, TX["roles"][i], cx, 1228, 20, 600, m.TEAL, 1.0, "mm", 0.12)
    return flash(im, u, 0.06, 60)


def fecha(t):
    """Golpe final: el Golden Gate en color por primera vez; fecha y ciudad."""
    k = t - T["G"]; nom = "puente2" if k < 1.4 else "sf1"; im = m.color(clip(nom, 3 + k * 0.8), 1.25, 1.1)
    im = acercar(im, 1.02 + 0.04 * min(1, k / 2.6)); im = m.vineta(im, 0.5)
    tf = T["fecha"] - T["G"]
    m.texto(im, TX["fecha_a"], W / 2, 860, ajustar_texto(TX["fecha_a"], 940, 120, 750), 750, m.BLANCO, sal((k - tf) / 0.15), "mm", 0, sombra=0.9)
    m.texto(im, TX["fecha_b"], W / 2, 1010, 70, 600, m.BLANCO, sal((k - tf - 1.0) / 0.2), "mm", 0.02, sombra=0.9)
    return flash(im, k, 0.1, 160)


_PART = None
def cierre(t):
    """Cierre: el símbolo de INPLUX en partículas, título, fecha, sede, invitación y el Consulado. Funde a negro para empalmar."""
    global _PART
    k = t - T["ven"]
    if _PART is None: _PART = m.Particulas(tam=230, cx=W / 2, cy=470)
    im = _PART.cuadro(k, 1.2); cx = W / 2
    m.texto(im, "INPLUX", cx, 660, 34, 700, m.BLANCO, sal((k - 1.0) / 0.4), "mm", 0.22)
    a = sal((k - 1.2) / 0.4)
    tt = ajustar_texto("The State of the Art", 980, 108, 700)
    m.texto(im, "The State of the Art", cx, 800, tt, 700, m.BLANCO, a); m.texto(im, "of AI in LATAM", cx, 800 + int(tt * 1.15), tt, 700, m.BLANCO, a)
    a = sal((k - 1.5) / 0.4) * 0.95; gris = (228, 228, 228)
    for j, tx in enumerate((TX["cuando"], TX["donde"], TX["calle"])): m.texto(im, tx, cx, 1075 + j * 68, ajustar_texto(tx, 960, 52, 550), 550, gris, a)
    m.texto(im, TX["cta"], cx, 1310, ajustar_texto(TX["cta"], 960, 68, 750), 750, m.TEAL, sal((k - 1.8) / 0.4))
    pl = mt.placa_consulado(180); a = sal((k - 2.0) / 0.4); ph, pw = pl.shape[:2]; x0, y0 = int(cx - pw / 2), 1405
    mk = pl[..., 3:4] * a; im[y0:y0 + ph, x0:x0 + pw] = (im[y0:y0 + ph, x0:x0 + pw] * (1 - mk) + pl[..., :3] * mk).astype(np.uint8)
    salida = sal((t - (T["FIN"] - 0.6)) / 0.6)              # funde al primer cuadro (la Tierra): el bucle de Instagram no se nota
    return (im.astype(np.float32) * (1 - salida) + globo(0).astype(np.float32) * salida).astype(np.uint8)


def cuadro(n):
    t = n / FPS; im = cuadro_base(t)
    for b in (T["ia"],):                                        # barrido al coro de IA (a «construye» se entra con corte seco y destello)
        if b - 0.1 <= t < b: im = latigo(im, sal((t - (b - 0.1)) / 0.1), -1)
        elif b <= t < b + 0.12: im = latigo(im, 1 - sal((t - b) / 0.12), -1)
    return im


def cuadro_base(t):
    if t < T["coro"]: return apertura(t)
    if t < CAIDA: return coro(t)
    if t < T["compra"]: return caida(t)
    if t < T["construye"]: return compra(t)
    if t < T["ia"]: return construye(t)
    if t < T["hecha"]: return coro_ia(t)
    if t < T["ponentes"]: return hecha(t)
    if t < T["G"]: return ponentes(t)
    if t < T["ven"]: return fecha(t)
    return cierre(t)


# ---------- sonido ----------
def leer(ruta, sr=48000):
    crudo = subprocess.run(["ffmpeg", "-v", "error", "-i", str(ruta), "-ac", "2", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(crudo, np.float32).reshape(-1, 2).T.copy()


def rms(z): return float(np.sqrt((z[z != 0] ** 2).mean())) if (z != 0).any() else 1.0


REALES = {"compra": (D / "fuentes" / "frases" / "f7au688NCsM.mp4", 2.02, 5.15, -0.1),        # «consume ingeniería, consume tecnología»
          "hecha": (D / "fuentes" / "frases" / "AgGU14DJBuA.mp4", 2.55, 6.2, -0.07)}        # «…but made in Latin America. Watch this space for Latin America»


def diseno_sonoro(sr, n, lat):
    """Tres capas de cine: el «LATAM» invertido con reverberación que crece hasta el silencio, un golpe grave en la caída
    (con armónicos para que se oiga en el teléfono) y un metal grave de tráiler en «LATAM + AI»."""
    from scipy.signal import fftconvolve, butter, sosfilt
    rng = np.random.default_rng(7); oleada = np.zeros((2, n), np.float32); boom = np.zeros((2, n), np.float32); braam = np.zeros((2, n), np.float32)
    if lat:
        y = leer(D / "coro" / "real" / lat["tramo"] / "voz.wav"); L = int(1.8 * sr); ti = np.arange(L) / sr
        ir = rng.standard_normal((2, L)) * np.exp(-ti / 0.5)[None]
        hum = np.stack([fftconvolve(y[c], ir[c]) for c in range(2)])[:, ::-1]                  # reverberación al revés: crece hacia el golpe
        hum = hum[:, -int(2.4 * sr):]; hum = hum * np.linspace(0, 1, hum.shape[1])[None] ** 2.5
        hum = (hum * 0.22 / rms(hum)).astype(np.float32); q = int((CAIDA - SILENCIO) * sr); p = q - hum.shape[1]
        oleada[:, max(0, p):q] += hum[:, max(0, -p):]
    L = int(2.2 * sr); tb = np.arange(L) / sr; fq = 36 + 40 * np.exp(-tb / 0.16); ph = 2 * np.pi * np.cumsum(fq) / sr
    b = (np.sin(ph) + 0.45 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph)) * np.exp(-tb / 0.7) * np.clip(tb / 0.003, 0, 1)
    b += 0.25 * rng.standard_normal(L) * np.exp(-tb / 0.008); b = np.tanh(1.8 * b) / np.tanh(1.8)
    b = (b * 0.17 / rms(b)).astype(np.float32); p = int((CAIDA - 0.01) * sr); boom[:, p:p + L] += b[None, :max(0, n - p)]
    L = int(1.7 * sr); tb = np.arange(L) / sr; saw = lambda f: 2 * ((f * tb) % 1) - 1
    for c, dt in enumerate((0.997, 1.003)):
        f0 = 55.0 * dt; x = saw(f0) + saw(f0 * 1.006) + 0.7 * saw(f0 * 1.5) + 0.6 * saw(f0 * 2) + 0.25 * saw(f0 * 3)
        x = sosfilt(butter(4, 1200, fs=sr, output="sos"), x) * np.clip(tb / 0.04, 0, 1) * np.exp(-np.clip(tb - 0.15, 0, None) / 0.45)
        braam[c, :0] = 0; p = int((T["hecha"] - TARJETA_IA - 0.01) * sr); braam[c, p:p + L] += np.tanh(2.2 * x / np.abs(x).max())[:max(0, n - p)]
    braam *= 0.15 / rms(braam)
    return oleada, boom, braam


def yunque(sr, n):
    """«Construye»: un golpe metálico de yunque en cada palabra grande que aterriza y un chisporroteo bajo el metal fundido."""
    from scipy.signal import butter, sosfilt
    out = np.zeros((2, n), np.float32); rng = np.random.default_rng(7); d = int(1.6 * sr); tt = np.arange(d) / sr
    for j, (tw, g) in enumerate(GOLPES_C):
        f0 = 150.0 * (1.0, 1.12, 0.94)[j % 3]
        s = sum(a * np.sin(2 * np.pi * f0 * r * tt + rng.uniform(0, 6.28)) * np.exp(-tt / dec)
                for r, a, dec in ((1.0, 1.0, 0.7), (2.76, 0.7, 0.45), (5.40, 0.45, 0.3), (8.93, 0.3, 0.18), (13.34, 0.18, 0.1)))
        cuerpo = np.sin(2 * np.pi * np.cumsum(45 + 70 * np.exp(-tt / 0.04)) / sr) * np.exp(-tt / 0.22)
        ruido = rng.standard_normal(d) * np.exp(-tt / 0.01)
        y = np.tanh(1.8 * (0.5 * s + 0.9 * cuerpo + 0.5 * ruido)).astype(np.float32); y *= g / rms(y[:int(0.4 * sr)])
        p = int((tw + 0.06) * sr); m_ = min(d, n - p)
        if m_ > 0: out[0, p:p + m_] += y[:m_] * (1.0 - 0.15 * (j % 2)); out[1, p:p + m_] += y[:m_] * (0.85 + 0.15 * (j % 2))
    d = int(1.0 * sr); x = (rng.random(d) < 0.006) * rng.standard_normal(d) * rng.uniform(0.3, 1.0, d)
    x = sosfilt(butter(4, 3000, "highpass", fs=sr, output="sos"), x).astype(np.float32)
    x *= np.interp(np.arange(d) / sr, [0, 0.05, 0.7, 1.0], [0, 1, 0.6, 0]).astype(np.float32); x *= 0.025 / rms(x)
    p = int(T["construye"] * sr); out[0, p:p + d] += x; out[1, p:p + d] += np.roll(x, 37)
    return out


def audio():
    import librosa
    sr = 48000; FIN = T["FIN"]; n = int(FIN * sr); G = T["G"]
    x = leer(sorted(AUD.glob("musica_a_*.mp3"))[-1]); f = int(0.03 * sr)
    # musica_a: 120 BPM, golpes en x,09 s; caída en 18,09 s y golpe final en 38,08 s. Pieza: caída en 10,0 y golpe en G.
    L1 = CAIDA + 10.0                       # primer tramo: de 18,09 − CAIDA a 28,09 (la caída de la pista queda en CAIDA)
    cortes = [(18.09 - CAIDA, 28.09, None), (38.09 - (G - L1), 38.09, None), (38.09, 41.6, FIN - G)]
    mus = np.zeros((2, 0), np.float32)
    for a, b, d in cortes:
        tr = x[:, int(a * sr):int(b * sr) + f]
        if d: tr = np.stack([librosa.effects.time_stretch(c, rate=(b - a) / d, n_fft=4096) for c in tr])
        tr = tr.astype(np.float32)
        if mus.shape[1]: r = np.linspace(0, 1, f, dtype=np.float32); mus[:, -f:] = mus[:, -f:] * (1 - r) + tr[:, :f] * r; tr = tr[:, f:]
        mus = np.concatenate([mus, tr], 1)
    mus = np.pad(mus, ((0, 0), (0, max(0, n - mus.shape[1]))))[:, :n]
    tt = np.arange(n) / sr; env = np.interp(tt, [0, 0.15, T["coro"], CAIDA - 0.1, CAIDA, FIN - 1.5, FIN], [0.35, 0.55, 0.6, 0.9, 1.0, 1.0, 0.0]).astype(np.float32)
    # voz en off
    v = np.zeros((2, n), np.float32); vz = leer(sorted((D / "audio").glob(f"voz_{IDIOMA}_*.mp3"))[-1]); baja = np.zeros(n, np.float32)
    for q in VOZ["frases"]:
        if q["k"] in REALES:
            ruta, a0, b0, desfase = REALES[q["k"]]; g = leer(ruta)[:, int(a0 * sr):int(b0 * sr)].copy(); r = int(0.02 * sr)
            g[:, :r] *= np.linspace(0, 1, r, dtype=np.float32); g[:, -r:] *= np.linspace(1, 0, r, dtype=np.float32); g *= 0.22 / rms(g)
            p = int((T[q["k"]] + desfase) * sr); v[:, p:p + g.shape[1]] += g[:, :max(0, n - p)]
            baja[max(0, p - int(0.1 * sr)):p + g.shape[1] + int(0.15 * sr)] = 1.0; continue
        if q["k"] == "futuro" and GI:
            g = leer(GANCHO / "voz.wav"); g *= 0.24 / rms(g); p = int(T["futuro"] * sr); v[:, p:p + g.shape[1]] += g[:, :max(0, n - p)]
            baja[max(0, p - int(0.1 * sr)):p + g.shape[1] + int(0.15 * sr)] = 1.0; continue
        a, b = int(max(0, q["i"] - 0.04) * sr), int((q["f"] + 0.2) * sr); tr = vz[:, a:b].copy(); r = int(0.025 * sr)
        tr[:, :r] *= np.linspace(0, 1, r, dtype=np.float32); tr[:, -r:] *= np.linspace(1, 0, r, dtype=np.float32)
        p = int((T[q["k"]] - 0.04) * sr); v[:, p:p + tr.shape[1]] += tr[:, :max(0, n - p)]; baja[max(0, p - int(0.1 * sr)):p + tr.shape[1] + int(0.15 * sr)] = 1.0
    v *= 0.2 / rms(v)
    # coro: cada voz a nivel parejo, abierta un poco a izquierda o derecha; el último segundo, todas encimadas y en crescendo
    cv = np.zeros((2, n), np.float32)
    for i, s in enumerate(SEL):
        y = leer(D / "coro" / "real" / s["tramo"] / "voz.wav" if s.get("tramo") else D / "coro" / "clips" / f"{s['clip']}.wav"); y = y * (0.2 / rms(y))
        pan = ((i % 5) - 2) * 0.18; y[0] *= 1 - max(0, pan); y[1] *= 1 + min(0, pan)
        for t0, g in ((GOLPES[i], 1.0), (CAIDA - ENCIMA + (len(SEL) - 1 - i) % 6 * 0.125, 0.55 + 0.45 * ((len(SEL) - 1 - i) % 6) / 5)):
            p = int(t0 * sr); cv[:, p:p + y.shape[1]] += g * y[:, :max(0, n - p)]
    for i, s in enumerate(FRIO_SEL if FRIO else []):
        y = leer(D / "coro" / "real" / s["tramo"] / "voz.wav"); y = y * (0.2 / rms(y)) * (0.7 + 0.1 * i); p = int(i * 0.125 * sr)
        cv[:, p:p + y.shape[1]] += y[:, :max(0, n - p)]
    for i, s in enumerate(SELIA):
        y = leer(D / "coro" / "real_ia" / s["tramo"] / "voz.wav"); y = y * (0.22 / rms(y)); pan = ((i % 5) - 2) * 0.15
        y[0] *= 1 - max(0, pan); y[1] *= 1 + min(0, pan); p = int(GOLPES_IA[i] * sr); cv[:, p:p + y.shape[1]] += y[:, :max(0, n - p)]
    if SELIA: baja[int(T["ia"] * sr):int(T["hecha"] * sr)] = 0.6
    baja[int(T["coro"] * sr):int(CAIDA * sr)] = np.maximum(baja[int(T["coro"] * sr):int(CAIDA * sr)], 0.6)
    k = int(0.12 * sr); baja = np.convolve(baja, np.ones(k, np.float32) / k, mode="same")
    mus = mus * env * (1 - 0.55 * baja); mus *= 0.15 / rms(mus[:, int(CAIDA * sr):int(G * sr)])
    fx = np.zeros((2, n), np.float32)
    efectos = [("pulso", FRIO, 0.5), ("pulso", FRIO + 1.0, 0.55), ("pulso", FRIO + 2.0, 0.6),
               ("golpe", T["construye"] - 0.03, 0.6), ("barrido", T["ia"] - 0.12, 0.3), ("barrido", T["compra"] - 0.25, 0.45), ("clic", T["futuro"] - 0.15, 0.5), ("golpe", T["coro"] - 0.03, 0.5),
               ("subida", CAIDA - 2.0, 0.7), ("golpe", CAIDA - 0.03, 1.0), ("golpe", T["ia"] - 0.03, 0.5), ("golpe", T["hecha"] - TARJETA_IA - 0.03, 0.85),
               ("barrido", T["hecha"] - 0.3, 0.45),
               ("clic", T["ponentes"], 0.5), ("subida", G - 2.0, 0.45), ("golpe", G - 0.03, 0.9), ("barrido", T["ven"] - 0.3, 0.35)]
    efectos += [("clic", t0, 0.3) for _, t0 in TROZOS_P[1:]]        # un clic seco en cada tarjeta de la pregunta
    for nom, t0, vol in efectos:
        fs = sorted(AUD.glob(f"sfx_{nom}_*.mp3"))
        if not fs: continue
        e = leer(fs[-1]); e *= vol * 0.16 / max(1e-4, rms(e)); p = int(t0 * sr); fx[:, p:p + e.shape[1]] += e[:, :max(0, n - p)]
    # golpe de silencio antes de la caída: todo se corta y vuelve con el golpe, la música y un «LATAM» real con eco
    gate = np.ones(n, np.float32); g0, g1 = int((CAIDA - SILENCIO) * sr), int((CAIDA - 0.03) * sr); r = int(0.012 * sr)
    gate[g0:g1] = 0; gate[g0 - r:g0] = np.linspace(1, 0, r); gate[g1:g1 + r] = np.linspace(0, 1, r)
    golpe_caida = np.zeros((2, n), np.float32)
    fs = sorted(AUD.glob("sfx_golpe_*.mp3"))
    if fs:
        e = leer(fs[-1]); e *= 1.0 * 0.16 / max(1e-4, rms(e)); p = int((CAIDA - 0.03) * sr); golpe_caida[:, p:p + e.shape[1]] += e[:, :max(0, n - p)]
        fx[:, p:p + e.shape[1]] -= e[:, :max(0, n - p)]          # ya está en la lista de efectos: se saca de ahí para que el silencio no lo toque
    eco = np.zeros((2, n), np.float32); lat = next((x for x in SEL if x.get("pat") == "latam" and x.get("tramo")), None)
    if lat:
        y = leer(D / "coro" / "real" / lat["tramo"] / "voz.wav"); y = y * (0.24 / rms(y)); p = int(CAIDA * sr)
        for j, (dt, gn) in enumerate([(0, 1.0), (0.21, 0.45), (0.42, 0.25), (0.63, 0.13), (0.84, 0.07)]):
            q = p + int(dt * sr); z = y if j == 0 else y * np.array([[1.0 - 0.3 * (j % 2)], [0.7 + 0.3 * (j % 2)]], np.float32)
            eco[:, q:q + z.shape[1]] += gn * z[:, :max(0, n - q)]
    oleada, boom, braam = diseno_sonoro(sr, n, lat)
    mezcla = (v + mus + fx + cv * 0.9 + oleada) * gate + golpe_caida + eco * 0.9 + boom + braam + yunque(sr, n)
    crudo = TMP / f"mezcla0_{IDIOMA}.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "2", "-i", "-", str(crudo)], input=mezcla.T.tobytes(), check=True)
    med = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(crudo), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    i = float([z for z in med.splitlines() if z.strip().startswith("I:")][-1].split()[1])
    sal_ = TMP / f"mezcla_{IDIOMA}.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(crudo), "-af", f"volume={-14.0 - i:.2f}dB,alimiter=limit=0.85:level=false", "-ar", "48000", str(sal_)], check=True)
    print(sal_, f"({i:.1f} LUFS antes del ajuste)"); return sal_


# ---------- salida ----------
def render():
    mez = audio(); dest = OUT / IDIOMA; dest.mkdir(parents=True, exist_ok=True); v = TMP / f"video_{IDIOMA}.mp4"
    pr = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-pix_fmt", "yuv420p", str(v)], stdin=subprocess.PIPE)
    for k in range(int(T["FIN"] * FPS)):
        pr.stdin.write(cuadro(k).tobytes())
        if k % 90 == 0: print(f"{k / FPS:5.1f} s", flush=True)
    pr.stdin.close(); pr.wait()
    for nombre, filtro in (("latam-9x16.mp4", None), ("latam-4x5.mp4", "crop=1080:1350:0:285")):
        cmd = ["ffmpeg", "-y", "-v", "error", "-i", str(v), "-i", str(mez)] + (["-vf", filtro] if filtro else []) + \
              ["-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k",
               "-movflags", "+faststart", "-shortest", str(dest / nombre)]
        subprocess.run(cmd, check=True); print(dest / nombre)


def hoja():
    ts = np.arange(0.1, T["FIN"], 0.5); cw, ch, cols = 216, 384, 10; rows = math.ceil(len(ts) / cols)
    lienzo = np.zeros((rows * (ch + 30), cols * cw, 3), np.uint8)
    for j, t in enumerate(ts):
        im = cv2.resize(cuadro(int(t * FPS)), (cw, ch), interpolation=cv2.INTER_AREA); y, x = (j // cols) * (ch + 30), (j % cols) * cw
        lienzo[y:y + ch, x:x + cw] = im; cv2.putText(lienzo, f"{t:.1f}", (x + 6, y + ch + 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 220, 255), 1)
    cv2.imwrite(str(TMP / f"hoja_{IDIOMA}.jpg"), lienzo, [cv2.IMWRITE_JPEG_QUALITY, 85]); print(TMP / f"hoja_{IDIOMA}.jpg")


if __name__ == "__main__":
    if "hoja" in sys.argv: hoja()
    elif "audio" in sys.argv: audio()
    else: render()
