"""Hoja de revisión del coro real: cuadro original y recorte de cada voz, con canal, palabra y duración.

    python3 revisar.py     # coro/real.json → tmp/revisar_coro.jpg
"""
import json
from pathlib import Path
import cv2, numpy as np

D = Path(__file__).parent; rs = json.loads((D / "coro" / "real.json").read_text()); cw, ch = 320, 180; filas = []
for r in rs:
    d = D / "coro" / ("real_ia" if "ia" in __import__("sys").argv else "real") / r["tramo"]; fs = sorted((d / "f").glob("*.jpg"))
    if not fs: continue
    f = fs[len(fs) // 2]; im = cv2.imread(str(f)); mk = cv2.imread(str(d / "m" / (f.stem + ".png")), 0)
    mk = cv2.resize(mk, (im.shape[1], im.shape[0])).astype(np.float32)[..., None] / 255 if mk is not None else np.zeros(im.shape[:2] + (1,), np.float32)
    cut = (im * mk + 128 * (1 - mk)).astype(np.uint8)
    fila = np.hstack([cv2.resize(im, (cw, ch)), cv2.resize(cut, (cw, ch))]); cv2.rectangle(fila, (0, 0), (fila.shape[1], 24), (0, 0, 0), -1)
    cv2.putText(fila, f"{r['tramo']} {r['pat']} {r['dur']}s p{r['persona']:.2f} {r['canal'][:18]}", (5, 17), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 220, 255), 1)
    filas.append(fila)
cols = 3; filas += [np.zeros_like(filas[0])] * (-len(filas) % cols)
hoja = np.vstack([np.hstack(filas[i:i + cols]) for i in range(0, len(filas), cols)])
cv2.imwrite(str(D / "tmp" / "revisar_coro.jpg"), hoja, [cv2.IMWRITE_JPEG_QUALITY, 80]); print(len(rs), "voces")
