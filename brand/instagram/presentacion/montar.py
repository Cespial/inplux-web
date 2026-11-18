"""Montaje de «15×», el video de presentación de The State of the Art of AI in LATAM (forma constante, dos formatos, dos idiomas).

    python3 montar.py datos                    # línea de tiempo y onda → tmp/datos.js
    python3 montar.py previa 16x9 en 1.0 6.4   # cuadros sueltos en tmp/previa_<formato>_<idioma>_*.png
    python3 montar.py hoja [16x9|9x16] [en|es] [singuia]   # un cuadro por momento → out/hoja-de-golpes-<formato>-<idioma>.jpg
    python3 montar.py audio                    # música + efectos → tmp/mezcla.wav
    python3 montar.py todo [16x9|9x16] [en|es] [sinlogo] [limpio]   # cuadros + audio → out/<idioma>/presentacion-<formato>.mp4

Escena: escena.html?f=<formato>&l=<idioma> (determinista, `await window.seek(t)`), capturada con Playwright a 30 cuadros
por segundo. Captura reanudable por lotes en JPEG. La onda y su alineación vienen de ../onda/onda.py.
"""
import functools, http.server, json, shutil, subprocess, sys, threading
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "onda"))
import onda  # noqa: E402

D = Path(__file__).resolve().parent
A, TMP, OUT, AUD = D / "assets", D / "tmp", D / "out", D / "audio"
TMP.mkdir(exist_ok=True); OUT.mkdir(exist_ok=True)
FPS = 30
MUSICA, BPM, FASE = "musica_a", 120.0, 0.0     # la candidata elegida va a 120 BPM con el primer golpe en 0,06 s
# La pista no respetó los tiempos pedidos, así que se reordena: (inicio, fin en la pista, duración en la pieza o None = tal cual).
# golpe 1 y su cola · [silencio fuera] · golpe 2, subida y tramo pleno · caída estirada (los nombres y la bahía) · golpe final · cola estirada
CORTES = [(0.05, 4.05, None), (8.05, 20.30, None), (20.30, 23.76, 6.25), (23.76, 24.90, None), (24.90, 28.40, 6.40)]
GOLPE = 60 / BPM
TAM = {"16x9": (1920, 1080), "9x16": (1080, 1920)}
IDIOMAS = ("en", "es")
# la región: cuatro planos ya alineados de «Mañana / Amanhã», un golpe cada uno
REGION = {"16x9": ["carretera", "nieve", "mosaico", "ciudad"], "9x16": ["rio", "duna", "mosaico", "ciudad"]}
SECTORES = ["mercado", "estetoscopio", "surcos", "recibo", "expedientes", "avenida"]
TINTA, GANCHO, SECTOR, QUIENES, BAHIA, TITULO = 4, 7, 3, 8, 4, 14      # golpes; en total 59 = 29,5 s


def sh(*a): subprocess.run([str(x) for x in a], check=True)


def trazado(f):
    """La onda canónica en coordenadas del cuadro final (en vertical, de pie)."""
    c = onda.FORMATOS[f]; x = np.linspace(c["cx"] - c["L"] / 2, c["cx"] + c["L"] / 2, 260); y = onda.y_de_x(x, f)
    if c.get("gira"): pts = np.stack([c["h"] - y, x], 1); centro = [c["h"] - c["cy"], c["cx"]]
    else: pts = np.stack([x, y], 1); centro = [c["cx"], c["cy"]]
    return {"d": "M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in pts), "pts": [[round(float(a), 1), round(float(b), 1)] for a, b in pts[::4]],
            "centro": centro, "L": c["L"], "A": c["A"], "vertical": bool(c.get("gira"))}


def datos():
    dat = {"fps": FPS, "golpe": GOLPE, "fase": FASE, "formatos": {}}
    for f, (w, h) in TAM.items():
        t = FASE; esc = []
        for n, g in [("tinta", TINTA)] + [(n, 1) for n in REGION[f]] + [("gancho", GANCHO)] + [(n, SECTOR) for n in SECTORES] + [("quienes", QUIENES), ("bahia", BAHIA), ("titulo", TITULO)]:
            esc.append([n, round(t, 4)]); t += g * GOLPE
        dat["formatos"][f] = {"w": w, "h": h, "onda": trazado(f), "escenas": esc, "region": REGION[f], "planos": REGION[f] + SECTORES + ["bahia"], "dur": round(t, 4)}
    (TMP / "datos.js").write_text("window.DATOS = " + json.dumps(dat, ensure_ascii=False) + ";\n")
    return dat


class Servidor:
    def __enter__(self):
        class Mudo(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *a): pass
        self.s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Mudo, directory=str(D)))
        threading.Thread(target=self.s.serve_forever, daemon=True).start()
        return f"http://127.0.0.1:{self.s.server_address[1]}/escena.html"

    def __exit__(self, *a): self.s.shutdown()


def capturar(f, tiempos, carpeta, patron, logo=True, guia=False, lote=120, l="en"):
    from playwright.sync_api import sync_playwright
    w, h = TAM[f]; carpeta.mkdir(parents=True, exist_ok=True); errores = []
    faltan = [(i, t) for i, t in enumerate(tiempos) if not (carpeta / patron.format(i)).exists()]
    with Servidor() as url, sync_playwright() as p:
        intentos = 0
        while faltan and intentos < 14:
            tanda, intentos = faltan[:lote], intentos + 1
            b = p.chromium.launch()
            try:
                pg = b.new_page(viewport={"width": w, "height": h})
                pg.on("console", lambda m: errores.append(m.text) if m.type == "error" else None)
                pg.on("pageerror", lambda e: errores.append(str(e)))
                pg.goto(f"{url}?f={f}&l={l}" + ("" if logo else "&logo=0") + ("&guia=1" if guia else "")); pg.wait_for_function("window.listo === true", timeout=120000)
                for i, t in tanda:
                    destino = carpeta / patron.format(i); pg.evaluate(f"window.seek({t:.4f})")
                    pg.screenshot(path=str(destino), timeout=60000, **({"type": "jpeg", "quality": 96} if destino.suffix == ".jpg" else {}))
                    if i % 150 == 0: print(f"  cuadro {i}/{len(tiempos)}", flush=True)
                intentos = 0
            except Exception as e:
                print("  reintento tras:", str(e).splitlines()[0][:90], flush=True)
            finally:
                try: b.close()
                except Exception: pass
            faltan = [(i, t) for i, t in faltan if not (carpeta / patron.format(i)).exists()]
    if errores: print("ERRORES de la página:", *sorted(set(errores))[:12], sep="\n  ")
    if faltan: raise SystemExit(f"quedaron {len(faltan)} cuadros sin capturar")
    return len(tiempos)


def hoja(dat, f, l="en", guia=True):
    from PIL import Image, ImageDraw
    F = dat["formatos"][f]; esc = F["escenas"]; ts = []
    for i, (n, t0) in enumerate(esc):
        t1 = esc[i + 1][1] if i + 1 < len(esc) else F["dur"]
        ts += [t0 + 0.75 * (t1 - t0)] if n not in ("tinta", "gancho", "quienes", "titulo") else [t0 + k * (t1 - t0) for k in (0.2, 0.45, 0.95)]
    d = TMP / f"hoja_{f}_{l}"; shutil.rmtree(d, ignore_errors=True); capturar(f, ts, d, "h_{:03d}.png", guia=guia, l=l)
    w, h = (384, 216) if f == "16x9" else (216, 384); cols = 6 if f == "16x9" else 10; filas = -(-len(ts) // cols)
    out = Image.new("RGB", (cols * (w + 6), filas * (h + 6)), "white")
    for i, t in enumerate(ts):
        im = Image.open(d / f"h_{i:03d}.png").convert("RGB").resize((w, h), Image.LANCZOS); ImageDraw.Draw(im).text((6, 6), f"{t:.2f}s", fill=(255, 70, 70))
        out.paste(im, ((i % cols) * (w + 6), (i // cols) * (h + 6)))
    out.save(OUT / f"hoja-de-golpes-{f}-{l}.jpg", quality=86); print(OUT / f"hoja-de-golpes-{f}-{l}.jpg", out.size)


def efectos(dat):
    e = dict(dat["formatos"]["16x9"]["escenas"])      # los tiempos son iguales en ambos formatos
    return [("trazo", e["tinta"] + 0.12, 1.4), ("aire", e["gancho"] - 1.25, 0.3), ("aire", e["titulo"] - 1.3, 0.32), ("asienta", e["titulo"] + 1.15, 1.2)]


def editar_musica():
    """Arma la música de la pieza a partir de CORTES: recorta, estira las colas (vocoder de fase) y une con fundidos de 30 ms."""
    import librosa
    origen = sorted(AUD.glob(MUSICA + "_*.mp3"))[-1]; sr = 48000
    crudo = subprocess.run(["ffmpeg", "-v", "error", "-i", str(origen), "-ac", "2", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(crudo, np.float32).reshape(-1, 2).T.copy(); n = int(0.03 * sr); sal = np.zeros((2, 0), np.float32)
    for a, b, d in CORTES:
        t = x[:, int(a * sr):int(b * sr) + n]                                   # n muestras de más para el fundido con el siguiente
        if d: t = np.stack([librosa.effects.time_stretch(c, rate=(b - a) / d, n_fft=4096) for c in t])
        t = t.astype(np.float32)
        if sal.shape[1]:
            r = np.linspace(0, 1, n, dtype=np.float32); sal[:, -n:] = sal[:, -n:] * (1 - r) + t[:, :n] * r; t = t[:, n:]
        sal = np.concatenate([sal, t], 1)
    # los nombres y la bahía no quedan en silencio: debajo va el pulso suave de la propia pista (4–8 s), subido, que desemboca en el golpe final
    a, t0, g = int(4.05 * sr), int(18.5 * sr), 4.0; cama = x[:, a:a + int(4.0 * sr)] * g
    r = np.clip(np.arange(cama.shape[1]) / (0.8 * sr), 0, 1).astype(np.float32); sal[:, t0:t0 + cama.shape[1]] += cama * r
    destino = TMP / "musica_editada.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "2", "-i", "-", str(destino)], input=sal.T.tobytes(), check=True)
    return destino, origen.name


def audio(dat):
    dur = dat["formatos"]["16x9"]["dur"]; musica, nombre = editar_musica()
    entradas = ["-i", musica]; filtros = [f"[0:a]aresample=48000,atrim=0:{dur},afade=t=in:d=0.05,afade=t=out:st={dur - 2.2}:d=2.2[m]"]; capas = ["[m]"]
    for j, (efecto, t, vol) in enumerate(efectos(dat)):
        f = sorted(AUD.glob(f"sfx_{efecto}_*.mp3"))
        if not f: continue
        entradas += ["-i", f[-1]]; filtros.append(f"[{j + 1}:a]aresample=48000,volume={vol},adelay={int(max(0, t) * 1000)}:all=1[e{j}]"); capas.append(f"[e{j}]")
    filtros.append(f"{''.join(capas)}amix=inputs={len(capas)}:normalize=0,atrim=0:{dur},apad=whole_dur={dur}[a]")
    sh("ffmpeg", "-y", "-v", "error", *entradas, "-filter_complex", ";".join(filtros), "-map", "[a]", "-ar", "48000", "-t", dur, TMP / "mezcla0.wav")
    med = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(TMP / "mezcla0.wav"), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    i = float([l for l in med.splitlines() if l.strip().startswith("I:")][-1].split()[1])
    sh("ffmpeg", "-y", "-v", "error", "-i", TMP / "mezcla0.wav", "-af", f"volume={-14.0 - i:.2f}dB,alimiter=limit=0.8:level=false,apad=whole_dur={dur}",
       "-ar", "48000", "-t", dur, TMP / "mezcla.wav")
    print(TMP / "mezcla.wav", "música:", nombre, f"(medida {i:.1f} LUFS antes del ajuste)")


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "todo"; dat = datos()
    fs = [a for a in sys.argv[2:] if a in TAM] or list(TAM); ls = [a for a in sys.argv[2:] if a in IDIOMAS] or list(IDIOMAS)
    print("duración", dat["formatos"]["16x9"]["dur"], "s")
    if cmd == "datos": return
    if cmd == "previa":
        f, l = fs[0], ls[0]; ts = [float(x) for x in sys.argv[2:] if x.replace(".", "").isdigit()]
        for v in TMP.glob(f"previa_{f}_{l}_*.png"): v.unlink()
        capturar(f, ts, TMP, f"previa_{f}_{l}_" + "{:02d}.png", l=l); return
    if cmd == "hoja":
        for f in fs:
            for l in ls: hoja(dat, f, l, "singuia" not in sys.argv)
        return
    if cmd == "audio": return audio(dat)
    logo = "sinlogo" not in sys.argv; suf = "" if logo else "-sin-logo-consulado"; audio(dat)
    for l in ls:
        (OUT / l).mkdir(exist_ok=True)
        for f in fs:
            F = dat["formatos"][f]; n = int(round(F["dur"] * FPS)); FR = TMP / f"cuadros_{f}_{l}{suf}"; E = dict(F["escenas"])
            if "limpio" in sys.argv: shutil.rmtree(FR, ignore_errors=True)
            base = TMP / f"cuadros_{f}_{l}"
            if not logo and base.exists():      # sin logo solo cambia el cierre
                FR.mkdir(exist_ok=True)
                for i in range(int(E["titulo"] * FPS)):
                    o = base / f"c_{i:05d}.jpg"
                    if o.exists() and not (FR / o.name).exists(): shutil.copyfile(o, FR / o.name)
            print(f, l, capturar(f, [i / FPS for i in range(n)], FR, "c_{:05d}.jpg", logo, l=l))
            mudo = TMP / f"mudo_{f}_{l}{suf}.mp4"; final = OUT / l / f"presentacion-{f}{suf}.mp4"
            sh("ffmpeg", "-y", "-v", "error", "-framerate", FPS, "-i", FR / "c_%05d.jpg", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "slow", "-crf", "15", "-r", FPS, mudo)
            sh("ffmpeg", "-y", "-v", "error", "-i", mudo, "-i", TMP / "mezcla.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-t", F["dur"],
               "-map_metadata", "-1", "-fflags", "+bitexact", "-movflags", "+faststart", final)
            if logo:                            # portada: el gancho completo, con el 15× y la frase
                t = E["gancho"] + (GANCHO - 0.5) * GOLPE
                sh("ffmpeg", "-y", "-v", "error", "-i", FR / f"c_{int(t * FPS):05d}.jpg", "-q:v", "2", "-map_metadata", "-1", OUT / l / f"portada-{f}.jpg")
            print("listo:", final)


if __name__ == "__main__":
    main()
