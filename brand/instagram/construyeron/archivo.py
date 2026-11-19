"""Baja los clips de clips.txt (Pexels) y deja de cada uno una copia normalizada: 1920×1080, 30 cuadros por segundo, hasta 14 s.

    python3 archivo.py [nombre ...]     # → archivo/norm/<nombre>.mp4  (el original se borra para cuidar el disco)

Prefiere la versión HD del clip (el original suele venir en 4K y pesa cientos de MB).
"""
import re, subprocess, sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

D = Path(__file__).parent; A = D / "archivo"; N = A / "norm"; N.mkdir(parents=True, exist_ok=True)
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"


def clips():
    out = []
    for l in (D / "clips.txt").read_text().splitlines():
        if l.strip() and not l.startswith("#"): n, i, *s = l.split(); out.append((n, i, s[0] if s else ""))
    return out


def curl(*a): return subprocess.run(["curl", "-s", "-L", "-A", UA, *a], capture_output=True, text=True).stdout


def baja(c):
    n, i, _ = c; fin = N / f"{n}.mp4"
    if fin.exists() and fin.stat().st_size > 50000: return n, "ya"
    url = curl("-m", "40", "-o", "/dev/null", "-r", "0-0", "-w", "%{url_effective}", f"https://www.pexels.com/download/video/{i}/").strip()
    m = re.search(r"-(uhd|hd|sd)_(\d+)_(\d+)_", url); cand = [url]
    if m and m.group(1) == "uhd":                              # se prueba la versión HD con el mismo nombre
        w, h = int(m.group(2)), int(m.group(3)); hd = (1920, 1080) if w >= h else (1080, 1920)
        cand.insert(0, url.replace(m.group(0), f"-hd_{hd[0]}_{hd[1]}_"))
    crudo = A / f"{n}_{i}.mp4"
    for u in cand:
        cod = curl("-m", "600", "-o", str(crudo), "-w", "%{http_code}", u).strip()
        if cod == "200" and crudo.stat().st_size > 100000: break
    else: return n, f"ERROR {cod}"
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(crudo), "-t", "14", "-an",
                        "-vf", "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=30,format=yuv420p",
                        "-c:v", "libx264", "-preset", "medium", "-crf", "14", str(fin)], capture_output=True, text=True)
    tam = crudo.stat().st_size; crudo.unlink(missing_ok=True)
    return n, f"ok {tam // 1000000} MB {'HD' if u != url else 'original'}" if r.returncode == 0 else f"ERROR ffmpeg {r.stderr[:80]}"


if __name__ == "__main__":
    sel = [c for c in clips() if not sys.argv[1:] or c[0] in sys.argv[1:]]
    with ThreadPoolExecutor(4) as ex:
        for n, e in ex.map(baja, sel): print(n, e, flush=True)
