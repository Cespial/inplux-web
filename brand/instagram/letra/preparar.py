"""Recursos derivados para la escena de «Escrita a mano» (todo sale de mj/originales, hoja/originales y fuente/).

    python3 preparar.py            # planetas del gancho, hojas, recortes del español, glifo crudo, contornos, miniaturas
    python3 preparar.py clips      # cuadros JPG de los videos de Midjourney (mj/originales/video/*.mp4)

Planeta: el mismo horizonte curvo en todas las láminas del gancho (cielo estirado arriba, suelo recortado por un
círculo de radio fijo), para que el corte entre paisajes de San Francisco y de América Latina sea un «match cut».
"""
import json, subprocess, sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

sys.path.insert(0, str(Path(__file__).parent))
import fuente as F  # noqa: E402  (rejilla y disposición de las hojas)
import cv2  # noqa: E402

D = Path(__file__).resolve().parent
O, A, ORIG = D / "mj" / "originales", D / "assets", D / "hoja" / "originales"
W, H = 1080, 1920
ARCO_Y, RADIO = 1010, 1700     # cima del planeta y radio del círculo

# lámina → (archivo, cielo hasta y, suelo desde y, texto claro sobre el cielo)
PLANETAS = {
    "pacifico": ("mj-pacifico-1.jpg", 700, 735, False), "cafe": ("mj-cafe-1.jpg", 630, 960, False),
    "niebla": ("mj-niebla-1.jpg", 615, 770, False), "selva": ("mj-selva-2.jpg", 540, 800, False),
    "salar": ("mj-salar-1.jpg", 520, 640, False), "medellin": ("mj-medellin-1.jpg", 615, 960, True),
    "paramo": ("mj-paramo-1.jpg", 880, 1000, False), "pacifico2": ("mj-pacifico-3.jpg", 750, 785, False),
    "niebla2": ("mj-niebla-2.jpg", 730, 865, False), "cafe2": ("mj-cafe-2.jpg", 650, 960, False),
    "salar2": ("mj-salar-3.jpg", 500, 620, False), "medellin2": ("mj-medellin-3.jpg", 770, 1075, True),
}


# Tirada de Midjourney Video elegida por plano. La tarjeta quieta va como foto fija en alta (su video panea
# la cámara y no deja componer el texto encima).
TOMAS = {"sobre": "mj-sobre-0.mp4", "pluma": "mj-pluma-1.mp4", "abre": "mj-abre-1.mp4"}


def a_1080(im):
    im = im.convert("RGB"); im = im.resize((W, round(im.height * W / im.width)), Image.LANCZOS)
    y = max(0, (im.height - H) // 2); return im.crop((0, y, W, y + H))


def planeta(nombre, archivo, cielo, suelo, _):
    im = a_1080(Image.open(O / archivo))
    lienzo = im.crop((0, 0, W, cielo)).resize((W, ARCO_Y + 110), Image.BICUBIC).filter(ImageFilter.GaussianBlur(2))
    fondo = Image.new("RGB", (W, H)); fondo.paste(lienzo, (0, 0))
    fondo.paste(lienzo.crop((0, ARCO_Y + 100, W, ARCO_Y + 110)).resize((W, H - ARCO_Y - 110)), (0, ARCO_Y + 110))
    g = im.crop((0, suelo, W, H)); alto = H - ARCO_Y + 10
    esc = max(1.0, alto / g.height); g = g.resize((round(W * esc), round(g.height * esc)), Image.LANCZOS)
    x = (g.width - W) // 2; g = g.crop((x, 0, x + W, alto))
    S = 3  # máscara del círculo con suavizado
    m = Image.new("L", (W * S, H * S), 0)
    ImageDraw.Draw(m).ellipse([(W / 2 - RADIO) * S, ARCO_Y * S, (W / 2 + RADIO) * S, (ARCO_Y + 2 * RADIO) * S], fill=255)
    m = m.resize((W, H), Image.LANCZOS)
    capa = Image.new("RGB", (W, H)); capa.paste(g, (0, ARCO_Y - 5))
    fondo.paste(capa, (0, 0), m)
    # filo de atmósfera: una línea de luz sobre el arco
    luz = Image.new("L", (W * S, H * S), 0)
    ImageDraw.Draw(luz).ellipse([(W / 2 - RADIO) * S, ARCO_Y * S, (W / 2 + RADIO) * S, (ARCO_Y + 2 * RADIO) * S], outline=255, width=3 * S)
    luz = luz.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(3)).point(lambda v: int(v * 0.55))
    fondo.paste(Image.new("RGB", (W, H), (255, 255, 255)), (0, 0), luz)
    (A / "h").mkdir(parents=True, exist_ok=True); fondo.save(A / "h" / f"p_{nombre}.jpg", quality=90)


def plano(nombre, archivo, calido=True):
    """Plano táctil a 1080×1920; se entibia un poco el gris azulado de la mesa (el sistema no usa fondos fríos)."""
    im = a_1080(Image.open(O / archivo))
    if calido:
        a = np.asarray(im).astype(np.float32)
        a[..., 0] *= 1.045; a[..., 2] *= 0.93
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    (A / "planos").mkdir(parents=True, exist_ok=True); im.save(A / "planos" / f"{nombre}.jpg", quality=90)
    if nombre == "tarjeta":   # en alta, para el acercamiento final
        hd = Image.open(O / archivo).convert("RGB"); a = np.asarray(hd).astype(np.float32); a[..., 0] *= 1.045; a[..., 2] *= 0.93
        hd = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); y = (hd.height - round(hd.width * H / W)) // 2
        hd.crop((0, y, hd.width, y + round(hd.width * H / W))).save(A / "planos" / "tarjeta_hd.jpg", quality=92)


def hojas():
    (A / "hojas").mkdir(exist_ok=True); (A / "es").mkdir(exist_ok=True)
    for n in ("hoja1", "hoja3", "hoja4", "hoja2-es"):
        Image.open(ORIG / f"{n}.png").convert("RGB").save(A / "hojas" / f"{n}.png")
    # recortes transparentes de la hoja de español (tinta negra, fondo fuera)
    archivo, filas = F.HOJAS["es"]; g = cv2.imread(str(ORIG / archivo), 0); V, Hh = F.rejilla(g)
    nombres = {"Ñ": "enie_may", "ñ": "enie", "á": "a", "é": "e", "í": "i", "ó": "o", "ú": "u", "ü": "u_dier", "¿": "abre_preg", "¡": "abre_excl"}
    for r, fila in enumerate(filas):
        for c, car in enumerate(fila):
            if car not in nombres: continue
            cel = g[Hh[r] + 6:Hh[r + 1] - 6, V[c] + 6:V[c + 1] - 6]
            cel = cv2.resize(cel, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
            alfa = np.clip((200 - cel.astype(np.float32)) * 1.9, 0, 255).astype(np.uint8)
            rgba = np.dstack([np.full_like(alfa, 26), np.full_like(alfa, 25), np.full_like(alfa, 22), alfa])
            Image.fromarray(rgba, "RGBA").save(A / "es" / f"{nombres[car]}.png")
    # la «a» tal como salió de la hoja (píxeles a la vista) para el paso «limpió cada trazo»
    archivo, filas = F.HOJAS["p1"]; g = cv2.imread(str(ORIG / archivo), 0); V, Hh = F.rejilla(g)
    r, c = next((r, f.index("a")) for r, f in enumerate(filas) if "a" in f)
    cel = g[Hh[r] - 2:Hh[r + 1] + 3, V[c] - 2:V[c + 1] + 3]
    Image.fromarray(cel).resize((cel.shape[1] * 8, cel.shape[0] * 8), Image.NEAREST).save(A / "crudo_a.png")
    return {"crudo_a": [cel.shape[1] * 8, cel.shape[0] * 8]}


def contornos():
    """Trazado y nodos de algunos glifos de la fuente final, para el paso «lo volvió vector»."""
    f = TTFont(str(D / "fuente" / "INPLUXMano-Regular.otf")); gs = f.getGlyphSet(); cm = f.getBestCmap(); out = {}
    for car in "añg":
        n = cm[ord(car)]; sp = SVGPathPen(gs); gs[n].draw(sp); rp = RecordingPen(); gs[n].draw(rp)
        nodos, asas = [], []
        for op, pts in rp.value:
            if op in ("moveTo", "lineTo"): nodos.append(list(pts[0]))
            elif op == "curveTo": asas += [list(pts[0]), list(pts[1])]; nodos.append(list(pts[2]))
        out[car] = {"d": sp.getCommands(), "nodos": nodos, "asas": asas, "ancho": gs[n].width}
    return out


def clips():
    V = O / "video"; C = A / "clips"; info = {}
    for nombre, toma in TOMAS.items():   # la tirada elegida de cada plano
        mp4 = V / toma; d = C / nombre; d.mkdir(parents=True, exist_ok=True)
        for viejo in d.glob("*.jpg"): viejo.unlink()
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(mp4), "-vf",
                        "scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,"
                        "colorchannelmixer=rr=1.045:bb=0.93", "-q:v", "3", str(d / "%03d.jpg")], check=True)
        fps = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate",
                              "-of", "csv=p=0", str(mp4)], capture_output=True, text=True).stdout.strip()
        a, b = fps.split("/"); info[nombre] = {"n": len(list(d.glob("*.jpg"))), "fps": round(int(a) / int(b), 3)}
    (A / "clips.json").write_text(json.dumps(info, indent=1)); print(info)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "clips":
        clips(); sys.exit()
    for n, cfg in PLANETAS.items(): planeta(n, *cfg)
    for n, a in {"sobre": "mj-sobre-3.jpg", "hoja": "mj-hoja-2.jpg", "pluma": "mj-pluma-3.jpg", "abre": "mj-abre-3.jpg",
                 "tarjeta": "mj-tarjeta-3.jpg", "celular": "mj-celular-0.jpg"}.items(): plano(n, a)
    t = Image.open(D.parent.parent / "linkedin" / "mj" / "tierra_1.jpeg").convert("RGB")   # Tierra de noche, Sudamérica
    x0 = 1010; rec = t.crop((x0, 0, x0 + round(t.height * W / H), t.height)).resize((W, H), Image.LANCZOS); rec.save(A / "h" / "tierra.jpg", quality=92)
    extra = hojas()
    (A / "derivados.json").write_text(json.dumps({"planetas": {n: {"claro": c[3]} for n, c in PLANETAS.items()},
                                                   "glifos": contornos(), **extra}, ensure_ascii=False))
    print("planetas", len(PLANETAS), "· recortes es", len(list((A / "es").glob("*.png"))))
