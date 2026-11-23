"""Fondos del reel «15x»: baja el ORIGINAL de cada plano (Pexels, 4K cuando existe) y deja una copia vertical sin graduar.

    python3 fondos.py [nombre ...]     # → archivo/v_<nombre>.mp4  (1152 × 2048, 30 cuadros por segundo, sin audio)

La copia sale un 6,7 % más grande que 1080 × 1920: ese margen es el del acercamiento lento que hace montar.py.
Solo se recorta y se escala parejo; nada se deforma. El graduado (duotono tinta → teal) también lo hace montar.py.
"""
import subprocess, sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

D = Path(__file__).parent; A = D / "archivo"; A.mkdir(exist_ok=True)
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"
VW, VH = 1152, 2048

# nombre: (id de Pexels, slug, segundo de inicio, segundos, centro horizontal del recorte 0–1)
PLANOS = {
    "medellin": (31563421, "aerial-view-of-medellin-s-iconic-skyline", 1.0, 8.0, 0.50),
    "pymes":    (35667573, "vibrant-street-market-scene-in-barranquilla", 1.0, 4.0, 0.50),
    "salud":    (3192916,  "(búsqueda: nurse walking hospital corridor)", 1.0, 4.0, 0.50),
    "finanzas": (39383796, "", 1.0, 4.0, 0.50),
    "justicia": (7710340,  "", 1.0, 4.0, 0.50),
    "gobierno": (37195945, "aerial-view-of-historic-town-and-church", 1.0, 7.0, 0.50),
    "sala":     (6951393,  "an-empty-conference-room", 0.0, 4.6, 0.50),
    "puente":   (30846616, "golden-gate-bridge-aerial-view-in-san-francisco", 1.0, 10.0, 0.50),
    "bogota":   (37195941, "aerial-view-of-busy-colombian-cityscape", 1.0, 4.0, 0.50),
    "cdmx":     (36843141, "aerial-view-of-mexico-city-skyline-in-spring", 1.0, 4.0, 0.50),
    "medellin3": (31646890, "aerial-view-of-medellin-s-modern-skyline", 1.0, 4.0, 0.50),
    "pueblo":   (38242672, "aerial-view-of-villa-de-leyva-plaza-colombia", 1.0, 5.0, 0.50),
    "sf":       (30294587, "aerial-view-of-san-francisco-cityscape", 1.0, 6.0, 0.50),
    "codigo":   (34268137, "dynamic-code-display-in-4k-resolution", 1.0, 6.0, 0.50),
}


def sh(*a): return subprocess.run([str(x) for x in a], capture_output=True, text=True)


def crudo(n):
    i = PLANOS[n][0]; f = A / f"{n}_{i}.mp4"
    if f.exists() and f.stat().st_size > 100000: return f
    cod = sh("curl", "-s", "-L", "-A", UA, "-m", "900", "-o", f, "-w", "%{http_code}", f"https://www.pexels.com/download/video/{i}/").stdout.strip()
    if cod != "200" or f.stat().st_size < 100000: raise RuntimeError(f"{n}: descarga {cod}")
    return f


def vertical(n):
    i, _, ss, d, cx = PLANOS[n]; out = A / f"v_{n}.mp4"; src = crudo(n)
    w, h = map(int, sh("ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", src).stdout.split()[0].split(",")[:2])
    ch = h // 2 * 2; cw = min(w, int(ch * 9 / 16) // 2 * 2)                                  # recorte 9:16 a toda la altura
    x = int(max(0, min(w - cw, cx * w - cw / 2))) // 2 * 2
    r = sh("ffmpeg", "-y", "-v", "error", "-ss", ss, "-i", src, "-t", d, "-an",
           "-vf", f"crop={cw}:{ch}:{x}:0,scale={VW}:{VH}:force_original_aspect_ratio=increase:flags=lanczos,crop={VW}:{VH},fps=30,format=yuv420p",
           "-c:v", "libx264", "-preset", "medium", "-crf", "12", out)
    if r.returncode: raise RuntimeError(f"{n}: {r.stderr[-300:]}")
    return f"{n}: {w}×{h} → recorte {cw}×{ch} (escala {VH / ch:.2f}×)"


if __name__ == "__main__":
    sel = sys.argv[1:] or list(PLANOS)
    with ThreadPoolExecutor(3) as ex:
        for f in [ex.submit(vertical, n) for n in sel]:
            try: print(f.result(), flush=True)
            except Exception as e: print("ERROR", e, flush=True)
