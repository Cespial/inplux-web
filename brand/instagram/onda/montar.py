"""Montaje de «Mañana / Amanhã» (pieza de forma constante, dos formatos).

    python3 montar.py datos                 # línea de tiempo y onda → tmp/datos.js
    python3 montar.py previa 16x9 1.0 6.4   # cuadros sueltos en tmp/previa_<formato>_*.png
    python3 montar.py hoja [16x9|9x16]      # un cuadro por momento → out/hoja-de-golpes-<formato>.jpg
    python3 montar.py audio                 # música + efectos → tmp/mezcla.wav
    python3 montar.py todo [16x9|9x16] [sinlogo] [limpio]   # cuadros + audio → out/pieza-<formato>.mp4

Escena: escena.html?f=<formato> (determinista, `await window.seek(t)`), capturada con Playwright a 30 cuadros por
segundo. Captura reanudable por lotes en JPEG, como en letra/montar.py.
"""
import functools, http.server, json, shutil, subprocess, sys, threading
from pathlib import Path

import numpy as np

import onda

D = Path(__file__).resolve().parent
A, TMP, OUT, AUD = D / "assets", D / "tmp", D / "out", D / "audio"
TMP.mkdir(exist_ok=True); OUT.mkdir(exist_ok=True)
FPS = 30
MUSICA, BPM, FASE = "musica_a", 120.0, 0.0     # medidos sobre la candidata elegida (audio_el.py genera a y b)
GOLPE = 60 / BPM
TAM = {"16x9": (1920, 1080), "9x16": (1080, 1920)}
# plano → golpes que dura. El orden salta de escala a propósito.
ORDEN = {
    "16x9": [("carretera", 2), ("duna", 2), ("nieve", 2), ("orilla", 2), ("mosaico", 1), ("serpiente", 1), ("ciudad", 2), ("fibra", 2)],
    "9x16": [("rio", 2), ("duna", 2), ("carretera", 2), ("orilla", 2), ("mosaico", 1), ("serpiente", 1), ("ciudad", 2), ("fibra", 2)],
}
TINTA, PIXELES, TINTA2 = 3, 2, 2           # golpes del trazo inicial, de la pantalla y de la onda sola
R1, R2, R3, TITULO = 4, 3, 3, 9            # golpes de mañana, amanhã, tomorrow y cierre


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
        t = FASE; esc = [["tinta", t]]; t += TINTA * GOLPE
        for n, g in ORDEN[f]: esc.append([n, round(t, 4)]); t += g * GOLPE
        for n, g in (("pixeles", PIXELES), ("tinta2", TINTA2), ("r1", R1), ("r2", R2), ("r3", R3), ("titulo", TITULO)):
            esc.append([n, round(t, 4)]); t += g * GOLPE
        dat["formatos"][f] = {"w": w, "h": h, "onda": trazado(f), "escenas": esc, "planos": [n for n, _ in ORDEN[f]], "dur": round(t, 4)}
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


def capturar(f, tiempos, carpeta, patron, logo=True, guia=False, lote=120):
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
                pg.goto(f"{url}?f={f}" + ("" if logo else "&logo=0") + ("&guia=1" if guia else "")); pg.wait_for_function("window.listo === true", timeout=120000)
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


def hoja(dat, f, guia=True):
    from PIL import Image, ImageDraw
    F = dat["formatos"][f]; esc = F["escenas"]; ts = []
    for i, (n, t0) in enumerate(esc):
        t1 = esc[i + 1][1] if i + 1 < len(esc) else F["dur"]
        ts += [t0 + 0.75 * (t1 - t0)] if n not in ("tinta", "r1", "r2", "titulo") else [t0 + 0.35 * (t1 - t0), t0 + 0.9 * (t1 - t0)]
    d = TMP / f"hoja_{f}"; shutil.rmtree(d, ignore_errors=True); capturar(f, ts, d, "h_{:03d}.png", guia=guia)
    w, h = (384, 216) if f == "16x9" else (216, 384); cols = 5 if f == "16x9" else 9; filas = -(-len(ts) // cols)
    out = Image.new("RGB", (cols * (w + 6), filas * (h + 6)), "white")
    for i, t in enumerate(ts):
        im = Image.open(d / f"h_{i:03d}.png").convert("RGB").resize((w, h), Image.LANCZOS); ImageDraw.Draw(im).text((6, 6), f"{t:.2f}s", fill=(255, 70, 70))
        out.paste(im, ((i % cols) * (w + 6), (i // cols) * (h + 6)))
    out.save(OUT / f"hoja-de-golpes-{f}.jpg", quality=86); print(OUT / f"hoja-de-golpes-{f}.jpg", out.size)


def efectos(dat):
    e = dict(dat["formatos"]["16x9"]["escenas"])      # los tiempos son iguales en ambos formatos
    return [("trazo", e["tinta"] + 0.12, 1.4), ("aire", e["r1"] - 0.9, 0.5), ("asienta", e["r1"] + 2 * GOLPE, 1.6), ("asienta", e["r2"] + 2 * GOLPE, 1.6)]


def audio(dat):
    dur = dat["formatos"]["16x9"]["dur"]; musica = sorted(AUD.glob(MUSICA + "_*.mp3"))[-1]
    entradas = ["-i", musica]; filtros = [f"[0:a]aresample=48000,atrim=0:{dur},afade=t=in:d=0.05,afade=t=out:st={dur - 2.2}:d=2.2[m]"]; capas = ["[m]"]
    for j, (nombre, t, vol) in enumerate(efectos(dat)):
        f = sorted(AUD.glob(f"sfx_{nombre}_*.mp3"))
        if not f: continue
        entradas += ["-i", f[-1]]; filtros.append(f"[{j + 1}:a]aresample=48000,volume={vol},adelay={int(max(0, t) * 1000)}:all=1[e{j}]"); capas.append(f"[e{j}]")
    filtros.append(f"{''.join(capas)}amix=inputs={len(capas)}:normalize=0,atrim=0:{dur},apad=whole_dur={dur}[a]")
    sh("ffmpeg", "-y", "-v", "error", *entradas, "-filter_complex", ";".join(filtros), "-map", "[a]", "-ar", "48000", "-t", dur, TMP / "mezcla0.wav")
    med = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(TMP / "mezcla0.wav"), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    i = float([l for l in med.splitlines() if l.strip().startswith("I:")][-1].split()[1])
    sh("ffmpeg", "-y", "-v", "error", "-i", TMP / "mezcla0.wav", "-af", f"volume={-14.0 - i:.2f}dB,alimiter=limit=0.8:level=false,apad=whole_dur={dur}",
       "-ar", "48000", "-t", dur, TMP / "mezcla.wav")
    print(TMP / "mezcla.wav", "música:", musica.name, f"(medida {i:.1f} LUFS antes del ajuste)")


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "todo"; dat = datos(); fs = [a for a in sys.argv[2:] if a in TAM] or list(TAM)
    print("duración", dat["formatos"]["16x9"]["dur"], "s")
    if cmd == "datos": return
    if cmd == "previa":
        f = fs[0]; ts = [float(x) for x in sys.argv[3:] if x.replace(".", "").isdigit()]
        for v in TMP.glob(f"previa_{f}_*.png"): v.unlink()
        capturar(f, ts, TMP, "previa_" + f + "_{:02d}.png"); return
    if cmd == "hoja":
        for f in fs: hoja(dat, f, "singuia" not in sys.argv)
        return
    if cmd == "audio": return audio(dat)
    logo = "sinlogo" not in sys.argv; suf = "" if logo else "-sin-logo-consulado"; audio(dat)
    for f in fs:
        F = dat["formatos"][f]; n = int(round(F["dur"] * FPS)); FR = TMP / f"cuadros_{f}{suf}"
        if "limpio" in sys.argv: shutil.rmtree(FR, ignore_errors=True)
        base = TMP / f"cuadros_{f}"; t_titulo = dict(F["escenas"])["titulo"]
        if not logo and base.exists():      # sin logo solo cambia el cierre
            FR.mkdir(exist_ok=True)
            for i in range(int(t_titulo * FPS)):
                o = base / f"c_{i:05d}.jpg"
                if o.exists() and not (FR / o.name).exists(): shutil.copyfile(o, FR / o.name)
        print(f, capturar(f, [i / FPS for i in range(n)], FR, "c_{:05d}.jpg", logo))
        mudo = TMP / f"mudo_{f}.mp4"; final = OUT / f"pieza-{f}{suf}.mp4"
        sh("ffmpeg", "-y", "-v", "error", "-framerate", FPS, "-i", FR / "c_%05d.jpg", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "slow", "-crf", "15", "-r", FPS, mudo)
        sh("ffmpeg", "-y", "-v", "error", "-i", mudo, "-i", TMP / "mezcla.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-t", F["dur"],
           "-map_metadata", "-1", "-fflags", "+bitexact", "-movflags", "+faststart", final)
        if logo:
            t = dict(F["escenas"])["r3"] + 2.2 * GOLPE
            sh("ffmpeg", "-y", "-v", "error", "-i", FR / f"c_{int(t * FPS):05d}.jpg", "-q:v", "2", "-map_metadata", "-1", OUT / f"portada-{f}.jpg")
        print("listo:", final)


if __name__ == "__main__":
    main()
