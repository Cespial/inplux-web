"""Montaje de «Hay un puesto en la mesa» (video de presentación del evento SOTA LATAM; círculo constante, sin deformar nada).

    python3 montar.py planos [16x9|9x16]        # extrae los cuadros alineados de cada plano (circulo.py)
    python3 montar.py hoja [16x9|9x16] [en|es]  # un cuadro por plano y por tarjeta → out/hoja-<formato>-<idioma>.jpg
    python3 montar.py audio                     # música reordenada + mezcla → tmp/mezcla.wav
    python3 montar.py todo [16x9|9x16] [en|es] [sinlogo]   # → out/<idioma>/mesa-<formato>.mp4

Los planos salen de planos.json (orden y duración). Después van dos tarjetas en tarjetas.html: la frase y el cierre.
"""
import functools, http.server, json, shutil, subprocess, sys, threading
from pathlib import Path

import numpy as np

import circulo

D = Path(__file__).resolve().parent
TMP, OUT, AUD = D / "tmp", D / "out", D / "audio"
TMP.mkdir(exist_ok=True); OUT.mkdir(exist_ok=True)
FPS = 30
IDIOMAS = ("en", "es")
FRASE, CIERRE = 2.5, 5.5                        # segundos de la frase y del cierre
MUSICA = "musica_b"                              # 120 BPM, primer golpe en 1,04 s; golpe fuerte en 17,07 s; después se apaga
# (inicio, fin en la pista, duración en la pieza o None = tal cual): se quita el silencio inicial y se estira la cola del golpe final
CORTES = [(1.00, 17.95, None), (17.95, 20.40, 7.6)]


def sh(*a): subprocess.run([str(x) for x in a], check=True)


def datos():
    P = circulo.planos(); t = 0.0; esc = []
    for n, cfg in P.items(): esc.append([n, round(t, 4)]); t += cfg.get("dur", 2.0)
    dat = {"fps": FPS, "planos": esc, "t_tarjetas": round(t, 4), "frase": FRASE, "tarjetas": FRASE + CIERRE, "dur": round(t + FRASE + CIERRE, 4),
           "formatos": {f: dict(w=F["w"], h=F["h"], cx=F["cx"], cy=F["cy"], r=F["r"]) for f, F in circulo.FORMATOS.items()}}
    (TMP / "datos.js").write_text("window.DATOS = " + json.dumps(dat, ensure_ascii=False) + ";\n")
    return dat


class Servidor:
    def __enter__(self):
        class Mudo(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *a): pass
        self.s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Mudo, directory=str(D)))
        threading.Thread(target=self.s.serve_forever, daemon=True).start()
        return f"http://127.0.0.1:{self.s.server_address[1]}/tarjetas.html"

    def __exit__(self, *a): self.s.shutdown()


def tarjetas(f, l, logo=True, tiempos=None, carpeta=None, patron="t_{:04d}.jpg"):
    """Captura las tarjetas (frase + cierre). Reanudable por lotes, como en las piezas anteriores."""
    from playwright.sync_api import sync_playwright
    F = circulo.FORMATOS[f]; dur = FRASE + CIERRE
    tiempos = tiempos if tiempos is not None else [i / FPS for i in range(int(round(dur * FPS)))]
    carpeta = carpeta or TMP / f"tarjetas_{f}_{l}{'' if logo else '_sinlogo'}"; carpeta.mkdir(parents=True, exist_ok=True)
    faltan = [(i, t) for i, t in enumerate(tiempos) if not (carpeta / patron.format(i)).exists()]; intentos = 0
    with Servidor() as url, sync_playwright() as p:
        while faltan and intentos < 14:
            intentos += 1; b = p.chromium.launch()
            try:
                pg = b.new_page(viewport={"width": F["w"], "height": F["h"]})
                pg.goto(f"{url}?f={f}&l={l}" + ("" if logo else "&logo=0")); pg.wait_for_function("window.listo === true", timeout=120000)
                for i, t in faltan[:120]:
                    pg.evaluate(f"window.seek({t:.4f})"); pg.screenshot(path=str(carpeta / patron.format(i)), timeout=60000, type="jpeg", quality=96)
                intentos = 0
            except Exception as e: print("  reintento tras:", str(e).splitlines()[0][:90], flush=True)
            finally:
                try: b.close()
                except Exception: pass
            faltan = [(i, t) for i, t in faltan if not (carpeta / patron.format(i)).exists()]
    if faltan: raise SystemExit(f"quedaron {len(faltan)} cuadros de tarjeta sin capturar")
    return carpeta


def planos(fs):
    for f in fs:
        for n, cfg in circulo.planos().items():
            sal = TMP / "planos" / f"{n}_{f}"; firma = json.dumps([cfg, circulo.FORMATOS[f]], sort_keys=True); marca = sal / "firma.json"
            if marca.exists() and marca.read_text() == firma: continue          # ya extraído con esta misma configuración
            shutil.rmtree(sal, ignore_errors=True); circulo.extraer(n, cfg, f); marca.write_text(firma)


def hoja(dat, f, l):
    from PIL import Image, ImageDraw
    ims = []
    for n, t0 in dat["planos"]:
        fr = sorted((TMP / "planos" / f"{n}_{f}").glob("f_*.jpg")); ims.append((f"{t0:.1f}s {n}", Image.open(fr[len(fr) // 2])))
    d = TMP / f"hoja_tarjetas_{f}_{l}"; shutil.rmtree(d, ignore_errors=True)
    ts = [0.6, 2.0, FRASE + 0.5, FRASE + 1.4, FRASE + CIERRE - 0.2]; tarjetas(f, l, True, ts, d, "h_{:02d}.jpg")
    for i, t in enumerate(ts): ims.append((f"{dat['t_tarjetas'] + t:.1f}s", Image.open(d / f"h_{i:02d}.jpg")))
    w, h = (384, 216) if f == "16x9" else (216, 384); cols = 5 if f == "16x9" else 10; filas = -(-len(ims) // cols)
    out = Image.new("RGB", (cols * (w + 6), filas * (h + 6)), "white")
    for i, (txt, im) in enumerate(ims):
        im = im.convert("RGB").resize((w, h), Image.LANCZOS); ImageDraw.Draw(im).text((6, 6), txt, fill=(255, 220, 0)); out.paste(im, ((i % cols) * (w + 6), (i // cols) * (h + 6)))
    out.save(OUT / f"hoja-{f}-{l}.jpg", quality=86); print(OUT / f"hoja-{f}-{l}.jpg", out.size)


def editar_musica(dur):
    """Arma la música a partir de CORTES: recorta, estira la cola (vocoder de fase) y une con fundidos de 30 ms."""
    import librosa
    origen = sorted(AUD.glob(MUSICA + "_*.mp3"))[-1]; sr = 48000
    crudo = subprocess.run(["ffmpeg", "-v", "error", "-i", str(origen), "-ac", "2", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(crudo, np.float32).reshape(-1, 2).T.copy(); n = int(0.03 * sr); sal = np.zeros((2, 0), np.float32)
    for a, b, d in CORTES:
        t = x[:, int(a * sr):int(b * sr) + n]
        if d: t = np.stack([librosa.effects.time_stretch(c, rate=(b - a) / d, n_fft=4096) for c in t])
        t = t.astype(np.float32)
        if sal.shape[1]:
            r = np.linspace(0, 1, n, dtype=np.float32); sal[:, -n:] = sal[:, -n:] * (1 - r) + t[:, :n] * r; t = t[:, n:]
        sal = np.concatenate([sal, t], 1)
    destino = TMP / "musica_editada.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "2", "-i", "-", str(destino)], input=sal.T.tobytes(), check=True)
    return destino, origen.name


def audio(dat):
    dur = dat["dur"]; musica, nombre = editar_musica(dur)
    sh("ffmpeg", "-y", "-v", "error", "-i", musica, "-af", f"atrim=0:{dur},afade=t=in:d=0.04,afade=t=out:st={dur - 2.5}:d=2.5,apad=whole_dur={dur}", "-ar", "48000", "-t", dur, TMP / "mezcla0.wav")
    med = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(TMP / "mezcla0.wav"), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    i = float([x for x in med.splitlines() if x.strip().startswith("I:")][-1].split()[1])
    sh("ffmpeg", "-y", "-v", "error", "-i", TMP / "mezcla0.wav", "-af", f"volume={-14.0 - i:.2f}dB,alimiter=limit=0.8:level=false,apad=whole_dur={dur}", "-ar", "48000", "-t", dur, TMP / "mezcla.wav")
    print(TMP / "mezcla.wav", "música:", nombre, f"(medida {i:.1f} LUFS antes del ajuste)")


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "todo"; dat = datos()
    fs = [a for a in sys.argv[2:] if a in circulo.FORMATOS] or list(circulo.FORMATOS); ls = [a for a in sys.argv[2:] if a in IDIOMAS] or list(IDIOMAS)
    print("duración", dat["dur"], "s")
    if cmd == "datos": return
    if cmd == "planos": return planos(fs)
    if cmd == "audio": return audio(dat)
    if cmd == "hoja":
        planos(fs)
        for f in fs:
            for l in ls: hoja(dat, f, l)
        return
    logo = "sinlogo" not in sys.argv; suf = "" if logo else "-sin-logo-consulado"; planos(fs); audio(dat)
    for l in ls:
        (OUT / l).mkdir(exist_ok=True)
        for f in fs:
            tj = TMP / f"tarjetas_{f}_{l}{'' if logo else '_sinlogo'}"; shutil.rmtree(tj, ignore_errors=True); tarjetas(f, l, logo)
            FR = TMP / f"cuadros_{f}_{l}{suf}"; shutil.rmtree(FR, ignore_errors=True); FR.mkdir(); k = 0
            for n, _ in dat["planos"]:
                for o in sorted((TMP / "planos" / f"{n}_{f}").glob("f_*.jpg")): (FR / f"c_{k:05d}.jpg").hardlink_to(o); k += 1
            for o in sorted(tj.glob("t_*.jpg")): (FR / f"c_{k:05d}.jpg").hardlink_to(o); k += 1
            mudo = TMP / f"mudo_{f}_{l}{suf}.mp4"; final = OUT / l / f"mesa-{f}{suf}.mp4"
            # grano parejo y suave sobre todo, para que las tomas reales, las generadas y las tarjetas se sientan de la misma película
            sh("ffmpeg", "-y", "-v", "error", "-framerate", FPS, "-i", FR / "c_%05d.jpg", "-vf", "noise=alls=3:allf=t", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "slow", "-crf", "19", "-maxrate", "24M", "-bufsize", "48M", "-r", FPS, mudo)
            sh("ffmpeg", "-y", "-v", "error", "-i", mudo, "-i", TMP / "mezcla.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-t", dat["dur"],
               "-map_metadata", "-1", "-fflags", "+bitexact", "-movflags", "+faststart", final)
            if logo:                        # portada: la mesa con el puesto libre
                t = dict(dat["planos"])["puesto"] + 0.7
                sh("ffmpeg", "-y", "-v", "error", "-i", FR / f"c_{int(t * FPS):05d}.jpg", "-q:v", "2", "-map_metadata", "-1", OUT / l / f"portada-{f}.jpg")
            print("listo:", final, k, "cuadros")


if __name__ == "__main__":
    main()
