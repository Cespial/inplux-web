"""Hoja de control de un video ya renderizado: un cuadro cada `paso` segundos con su tiempo.

    python3.14 qa_hoja.py out/en/latam-9x16.mp4 0 8 0.25 tmp/qa_a.jpg
"""
import sys, cv2, numpy as np
ruta, t0, t1, paso, sal = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
cap = cv2.VideoCapture(ruta); fps = cap.get(cv2.CAP_PROP_FPS); cw, ch, cols = 135, 240, 16; celdas = []
for t in np.arange(t0, t1, paso):
    cap.set(cv2.CAP_PROP_POS_FRAMES, int(round(t * fps))); ok, f = cap.read()
    f = cv2.resize(f, (cw, ch)) if ok else np.zeros((ch, cw, 3), np.uint8)
    cv2.rectangle(f, (0, ch - 16), (40, ch), (0, 0, 0), -1); cv2.putText(f, f"{t:.2f}", (2, ch - 4), cv2.FONT_HERSHEY_SIMPLEX, 0.36, (0, 230, 255), 1)
    celdas.append(f)
celdas += [np.zeros_like(celdas[0])] * (-len(celdas) % cols)
cv2.imwrite(sal, np.vstack([np.hstack(celdas[i:i + cols]) for i in range(0, len(celdas), cols)]), [cv2.IMWRITE_JPEG_QUALITY, 85])
