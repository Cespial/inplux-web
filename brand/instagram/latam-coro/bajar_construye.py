"""Baja las tomas de Pexels de la escena «So it started building its own» (v10) y las deja a 30 cps.

    python3.14 bajar_construye.py        # → fuentes/construye/<nombre>.mp4 (y <nombre>_lento.mp4 si la fuente es de ≥ 50 cps)

Horizontales de 1440 px de alto o más: a 1920 px de alto sin recortar (el recorte 9:16 sale nítido). Las demás: 1920×1080.
Verticales: 1080×1920. Las de alta velocidad dan cámara lenta real: cada cuadro original es un cuadro a 30 cps.
Fuentes y licencia: FUENTES_CONSTRUYE.md.
"""
import re, subprocess, json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
D = Path(__file__).resolve().parent / "fuentes" / "construye"; CR = D / "crudo"; CR.mkdir(parents=True, exist_ok=True)
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"
CLIPS = [("robot1", 32386523), ("robot2", 32386532), ("robot3", 32386600), ("laser1", 30409130), ("laser2", 34716349),
         ("soldadura", 11887094), ("fundicion1", 5121743), ("fundicion2", 5121701), ("grua", 3689303), ("grua2", 2651547)]


def curl(*a): return subprocess.run(["curl", "-s", "-L", "-A", UA, *a], capture_output=True, text=True).stdout


def baja(c):
    n, i = c; crudo = CR / f"{n}_{i}.mp4"
    if not crudo.exists():
        url = curl("-m", "40", "-o", "/dev/null", "-r", "0-0", "-w", "%{url_effective}", f"https://www.pexels.com/download/video/{i}/").strip()
        cod = curl("-m", "900", "-o", str(crudo), "-w", "%{http_code}", url).strip()
        if cod != "200": crudo.unlink(missing_ok=True); return n, f"ERROR {cod} {url}"
    pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height,r_frame_rate",
                                    "-of", "json", str(crudo)], capture_output=True, text=True).stdout)["streams"][0]
    w, h = pr["width"], pr["height"]; a, b = pr["r_frame_rate"].split("/"); fps = int(a) / int(b)
    if w < h: esc = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920"
    elif h >= 1440: esc = "scale=-2:1920"
    else: esc = "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080"
    enc = ["-an", "-t", "14", "-c:v", "libx264", "-crf", "15"]
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(crudo), "-vf", f"{esc},fps=30,format=yuv420p", *enc, str(D / f"{n}.mp4")])
    if fps >= 50:
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(crudo), "-vf", f"setpts=PTS*{fps / 30:.4f},{esc},fps=30,format=yuv420p", *enc, str(D / f"{n}_lento.mp4")])
    return n, f"ok {w}x{h} {fps:.0f} cps"


if __name__ == "__main__":
    with ThreadPoolExecutor(4) as ex:
        for n, e in ex.map(baja, CLIPS): print(n, e, flush=True)
