import sys, glob, subprocess, numpy as np, cv2
sys.path.insert(0, '/Users/cristianespinal/inplux-web-instagram/brand/instagram/construyeron')
import motor as m
W, H = 1080, 1920; m.W, m.H = W, H
fs = sorted(glob.glob('/tmp/proto/in/*.jpg')); FPS = 30
a0, a1 = 1.02, 2.12                      # la palabra dentro del tramo (s)
ims = [cv2.imread(f) for f in fs]; mks = [cv2.resize(cv2.imread(f.replace('/in/', '/out/').replace('.jpg', '.png'), 0), (ims[0].shape[1], ims[0].shape[0])) for f in fs]
acc = np.max(np.stack(mks[int(a0*FPS):int(a1*FPS)]), 0) > 128; ys, xs = np.where(acc); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
corte = int(ims[0].shape[0] * 0.70)        # por encima del subtítulo quemado
esc = 1500 / (x1 - x0); cx = (x0 + x1) / 2
def persona(i):
    im, mk = ims[i], mks[i].astype(np.float32) / 255
    fade = np.clip((corte - np.arange(im.shape[0])) / 60.0, 0, 1)[:, None]; mk = mk * fade
    M = np.array([[esc, 0, W/2 - cx*esc], [0, esc, H - 120 - corte*esc]], np.float32)
    return cv2.warpAffine(im, M, (W, H)), cv2.warpAffine(mk, M, (W, H))
def papel(i, k):
    bg = np.full((H, W, 3), (246, 246, 244), np.uint8)
    for j, w in enumerate(["América", "Latina"]): m.texto(bg, w, W/2, 430 + j*250, 270, 800, (24, 22, 20), 1.0)
    im, mk = persona(i); p = m.mono(im, 1.35); out = bg*(1-mk[..., None]) + p*mk[..., None]
    out = out.astype(np.uint8); m.texto(out, "CAF · CC BY", W/2, 1860, 24, 500, (120, 120, 120), 0.9, "mm", 0.08); return out
def noche(i, k):
    im, mk = persona(i); base = (m.niveles(im, 15, 235).astype(np.float32) * mk[..., None]).astype(np.uint8); t = m.trama(base, 9).astype(np.float32) * np.clip(mk * 1.5, 0, 1)[..., None]
    out = t.astype(np.uint8)
    for j, w in enumerate(["América", "Latina"]): m.texto(out, w, W/2, 430 + j*250, 270, 800, m.TEAL, 1.0)
    m.texto(out, "CAF · CC BY", W/2, 1860, 24, 500, (130, 130, 130), 0.9, "mm", 0.08); return out
for nom, f in (("papel", papel), ("noche", noche)):
    pr = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-ss", str(14.8 + a0), "-t", str(a1 - a0),
                           "-i", "fuentes/video/Htp6P-QYJMY.mp4", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", f"/tmp/proto/{nom}.mp4"], stdin=subprocess.PIPE)
    for i in range(int(a0*FPS), int(a1*FPS)): fr = f(i, i/FPS - a0); pr.stdin.write(fr.tobytes())
    pr.stdin.close(); pr.wait()
    cv2.imwrite(f"/tmp/proto/{nom}.jpg", cv2.resize(f(int((a0+0.4)*FPS), 0.4), (540, 960)))
print("ok")
