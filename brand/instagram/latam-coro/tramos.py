"""Baja solo el tramo de video alrededor de cada momento elegido y arma una hoja para escoger.

    python3 tramos.py bajar         # coro/elegibles.json → fuentes/tramos/<id>_<t>.mp4 (t−1,2 s a t+2,0 s, 1080p)
    python3 tramos.py hoja          # → tmp/hoja_tramos.jpg: tres cuadros por tramo, con cara detectada o no

Un pedido a YouTube por video (todas sus secciones juntas) y 20 s de pausa entre videos.
"""
import json, subprocess, sys, time
from collections import defaultdict
from pathlib import Path

import cv2
import numpy as np

D = Path(__file__).parent; TR = D / "fuentes" / "tramos"; TR.mkdir(parents=True, exist_ok=True)
ANTES, DESPUES = 1.2, 2.0


def bajar(lista="elegibles.json", carpeta="tramos"):
    global TR
    TR = D / "fuentes" / carpeta; TR.mkdir(parents=True, exist_ok=True)
    el = json.loads((D / "coro" / lista).read_text()); por = defaultdict(list)
    for e in el: por[e["id"]].append(e)
    for vid, es in por.items():
        falta = [e for e in es if not (TR / f"{vid}_{e['t']:07.2f}.mp4").exists() and not (TR / f"{vid}_{max(0, e['t'] - ANTES):07.2f}.mp4").exists()]
        if not falta: continue
        args = []
        for e in falta: args += ["--download-sections", f"*{max(0, e['t'] - ANTES):.2f}-{e['t'] + DESPUES:.2f}"]
        r = subprocess.run(["yt-dlp", "--no-update", "-f", "bv*[height<=1080][ext=mp4]+ba[ext=m4a]/b[height<=1080]", "--merge-output-format", "mp4",
                            "--force-keyframes-at-cuts", "--socket-timeout", "30", "-o", str(TR / f"{vid}_%(section_start)07.2f.%(ext)s"), *args,
                            f"https://www.youtube.com/watch?v={vid}"], capture_output=True, text=True)
        print(vid, len(falta), "tramos", "OK" if r.returncode == 0 else r.stderr.strip().splitlines()[-1][:160], flush=True)
        if "not a bot" in r.stderr: print("BLOQUEO: se detiene"); return
        time.sleep(45)
    # los archivos quedan con el segundo de INICIO del tramo (momento − 1,2 s); coro_real.py los reconoce


def hoja():
    fs = sorted(TR.glob("*.mp4")); cw, ch = 320, 180; filas = []
    for f in fs:
        cap = cv2.VideoCapture(str(f)); n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); fps = cap.get(cv2.CAP_PROP_FPS) or 30; fila = []; caras = 0
        for s in (0.6, ANTES + 0.2, ANTES + 0.9):
            cap.set(cv2.CAP_PROP_POS_FRAMES, min(n - 1, int(s * fps))); ok, im = cap.read()
            if not ok: im = np.zeros((ch, cw, 3), np.uint8)
            fila.append(cv2.resize(im, (cw, ch)))
        fila = np.hstack(fila); cv2.rectangle(fila, (0, 0), (fila.shape[1] - 1, 26), (0, 0, 0), -1)
        cv2.putText(fila, f"{f.stem}", (6, 19), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 220, 255), 1)
        filas.append(fila)
    cols = 2; filas += [np.zeros_like(filas[0])] * (-len(filas) % cols)
    hoja = np.vstack([np.hstack(filas[i:i + cols]) for i in range(0, len(filas), cols)])
    cv2.imwrite(str(D / "tmp" / "hoja_tramos.jpg"), hoja, [cv2.IMWRITE_JPEG_QUALITY, 82]); print(D / "tmp" / "hoja_tramos.jpg", len(fs), "tramos")


if __name__ == "__main__":
    {"bajar": bajar, "hoja": hoja}[sys.argv[1]](*sys.argv[2:])
