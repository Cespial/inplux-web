"""Montaje del reel «Escrita a mano» (invitación al evento de San Francisco).

    python3 montar.py datos            # línea de tiempo desde los tiempos reales de la voz → tmp/datos.js
    python3 montar.py previa 1.0 6.4   # cuadros sueltos en tmp/previa_*.png
    python3 montar.py hoja             # un cuadro por momento → out/hoja-de-golpes.jpg
    python3 montar.py audio            # voz + música + efectos → tmp/mezcla.wav
    python3 montar.py todo [logo]      # cuadros + audio → out/reel-9x16.mp4, reel-3x4.mp4, portada.jpg

Escena: escena.html (determinista, `await window.seek(t)`), servida por HTTP local y capturada con Playwright a
1080×1920 y 30 cuadros por segundo. Mismo patrón que panteon/montar.py.
"""
import functools, glob, http.server, json, shutil, subprocess, sys, threading
from pathlib import Path

D = Path(__file__).resolve().parent
A, TMP, OUT, AUD = D / "assets", D / "tmp", D / "out", D / "audio"
TMP.mkdir(exist_ok=True); OUT.mkdir(exist_ok=True)
W, H, FPS = 1080, 1920, 30
TEMPO = 1.05                      # la locución se acelera un 5 % en la mezcla (los tiempos se escalan igual)
INICIO = 0.25
PAUSA = {"f1": 0.30, "f2": 0.30, "f3": 0.25, "f4": 0.25, "f5": 0.25, "f6": 0.28, "f7": 0.40, "f8": 0.55}
CIERRE = 2.9
MUSICA = "musica_a"             # candidata elegida (audio_el.py genera a y b)
ORDEN = ["f1", "f2", "f3", "f4", "f5", "f6", "f7", "f8"]


def sh(*a): subprocess.run([str(x) for x in a], check=True)


def voz(k):
    js = sorted(AUD.glob(f"voz_{k}_*.json"))[-1]
    return js.with_suffix(".mp3"), json.loads(js.read_text())


def datos():
    t = INICIO; frases = {}
    for k in ORDEN:
        _, d = voz(k)
        frases[k] = {"t0": round(t, 3), "t1": round(t + d["fin"] / TEMPO, 3),
                     "w": [{"p": w["p"], "i": round(t + w["i"] / TEMPO, 3), "f": round(t + w["f"] / TEMPO, 3)} for w in d["palabras"]]}
        t = frases[k]["t1"] + PAUSA[k]
    der = json.loads((A / "derivados.json").read_text())
    clips = json.loads((A / "clips.json").read_text()) if (A / "clips.json").exists() else {}
    tiempos = (TMP / "tiempos.txt").read_text() if (TMP / "tiempos.txt").exists() else ""
    dat = {"fps": FPS, "frases": frases, "cierre": round(t, 3), "dur": round(t + CIERRE, 3), "clips": clips, **der}
    (TMP / "datos.js").write_text("window.DATOS = " + json.dumps(dat, ensure_ascii=False) + ";\n")
    return dat


class Servidor:
    def __enter__(self):
        class Mudo(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *a): pass
        h = functools.partial(Mudo, directory=str(D))
        self.s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), h)
        threading.Thread(target=self.s.serve_forever, daemon=True).start()
        return f"http://127.0.0.1:{self.s.server_address[1]}/escena.html"

    def __exit__(self, *a): self.s.shutdown()


def capturar(tiempos, carpeta, patron, logo=True, escala=1, lote=120):
    """Captura reanudable: salta los cuadros que ya existen, reinicia el navegador cada `lote` cuadros y reintenta
    si una captura se queda colgada (pasa cuando el equipo entra en reposo o Chromium acumula imágenes)."""
    from playwright.sync_api import sync_playwright
    carpeta.mkdir(parents=True, exist_ok=True); errores = []
    faltan = [(i, t) for i, t in enumerate(tiempos) if not (carpeta / patron.format(i)).exists()]
    with Servidor() as url, sync_playwright() as p:
        intentos = 0
        while faltan and intentos < 14:
            tanda, intentos = faltan[:lote], intentos + 1
            b = p.chromium.launch()
            try:
                pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=escala)
                pg.on("console", lambda m: errores.append(m.text) if m.type == "error" else None)
                pg.on("pageerror", lambda e: errores.append(str(e)))
                pg.goto(url + ("" if logo else "?logo=0")); pg.wait_for_function("window.listo === true", timeout=120000)
                for i, t in tanda:
                    pg.evaluate(f"window.seek({t:.4f})"); destino = carpeta / patron.format(i)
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


def momentos(dat):
    """Un tiempo representativo por momento del guion (para la hoja de golpes)."""
    F = dat["frases"]; w = lambda f, i: F[f]["w"][i]
    return [0.12, w("f1", 1)["f"], w("f1", 2)["f"] + 0.05, w("f1", 6)["f"], w("f1", 8)["f"], w("f1", 10)["f"], F["f1"]["t1"] + 0.1,
            w("f2", 1)["f"], F["f2"]["t1"], w("f3", 6)["f"], w("f3", 9)["i"], w("f3", 11)["f"], F["f3"]["t1"],
            w("f4", 4)["f"], w("f4", 7)["f"], w("f4", 9)["f"], F["f4"]["t1"], w("f5", 3)["f"], w("f5", 7)["f"], F["f5"]["t1"],
            w("f6", 3)["f"], w("f6", 6)["f"], w("f6", 10)["f"], F["f6"]["t1"], w("f7", 2)["f"], F["f7"]["t1"],
            w("f8", 1)["f"], w("f8", 3)["f"], w("f8", 12)["f"], w("f8", 19)["f"], F["f8"]["t1"] + 0.3, dat["cierre"] + 1.6]


def hoja(dat, logo=True):
    from PIL import Image, ImageDraw
    ts = momentos(dat); d = TMP / "hoja"; shutil.rmtree(d, ignore_errors=True); capturar(ts, d, "h_{:03d}.png", logo)
    cols = 8; w, h = 270, 480; filas = -(-len(ts) // cols)
    out = Image.new("RGB", (cols * (w + 6), filas * (h + 6)), "white")
    for i, t in enumerate(ts):
        im = Image.open(d / f"h_{i:03d}.png").convert("RGB").resize((w, h), Image.LANCZOS)
        ImageDraw.Draw(im).text((6, 6), f"{t:.2f}s", fill=(255, 70, 70))
        out.paste(im, ((i % cols) * (w + 6), (i // cols) * (h + 6)))
    out.save(OUT / "hoja-de-golpes.jpg", quality=86); print(OUT / "hoja-de-golpes.jpg", out.size)


def efectos(dat):
    """(efecto, segundo, volumen) en los mismos tiempos que usa escena.html."""
    F = dat["frases"]; w = lambda f, i: F[f]["w"][i]["i"]; chat = w("f3", 7) - .05
    return [("clic", w("f1", 6) + .42, 1.6), ("pase", F["f2"]["t0"] - .2, .16), ("pluma", F["f3"]["t0"] - .05, 1.5), ("pluma", F["f3"]["t0"] + .9, 1.2),
            ("tecla", chat, .9), ("pop", chat + .94, .32), ("pop", w("f4", 7), .3), ("pop", w("f4", 9), .3), ("pop", w("f4", 9) + .3, .22),
            ("pop", w("f4", 12), .3), ("pop", w("f4", 14), .26), ("pase", F["f5"]["t0"] - .12, .14), ("pase", w("f5", 2), .14), ("pase", w("f5", 3), .14),
            ("clic", w("f6", 11) + .5, 1.6), ("papel", F["f8"]["t0"] - .1, 2.2), ("pluma", w("f8", 4) - .1, 1.1), ("pluma", w("f8", 9), 1.0),
            ("pluma", w("f8", 13), 1.0), ("pluma", w("f8", 20), 1.0), ("pop", dat["cierre"], .22)]


def audio(dat):
    """Voz en sus tiempos (acelerada TEMPO) + música con compresión lateral + efectos, a −14 LUFS."""
    F = dat["frases"]; entradas, filtros, mezclar = [], [], []
    for n, k in enumerate(ORDEN):
        mp3, _ = voz(k); entradas += ["-i", mp3]
        filtros.append(f"[{n}:a]aresample=48000,atempo={TEMPO},adelay={int(F[k]['t0'] * 1000)}:all=1[v{n}]"); mezclar.append(f"[v{n}]")
    n = len(ORDEN); dur = dat["dur"]
    filtros.append(f"{''.join(mezclar)}amix=inputs={n}:normalize=0,apad,atrim=0:{dur},asplit=2[vz][sc]")
    musica = sorted(AUD.glob(MUSICA + "_*.mp3"))
    capas = ["[vz]"]
    if musica:
        entradas += ["-i", musica[-1]]
        filtros.append(f"[{n}:a]aresample=48000,atrim=0:{dur},afade=t=in:d=0.3,afade=t=out:st={dur - 1.6}:d=1.6,volume=0.62[m]")
        filtros.append("[m][sc]sidechaincompress=threshold=0.03:ratio=7:attack=15:release=380[md]"); capas.append("[md]"); n += 1
    else:
        filtros.append("[sc]anullsink")
    for j, (nombre, t, vol) in enumerate(efectos(dat)):
        f = sorted(AUD.glob(f"sfx_{nombre}_*.mp3"))
        if not f: continue
        entradas += ["-i", f[-1]]
        filtros.append(f"[{n}:a]aresample=48000,volume={vol},adelay={int(max(0, t) * 1000)}:all=1[e{j}]"); capas.append(f"[e{j}]"); n += 1
    filtros.append(f"{''.join(capas)}amix=inputs={len(capas)}:normalize=0,atrim=0:{dur}[pre]")
    filtros.append("[pre]acompressor=threshold=-20dB:ratio=3:attack=6:release=140:makeup=3,loudnorm=I=-13.2:TP=-1.5:LRA=7,apad=pad_dur=1[a]")
    sh("ffmpeg", "-y", "-v", "error", *entradas, "-filter_complex", ";".join(filtros), "-map", "[a]", "-ar", "48000", "-t", dur, TMP / "mezcla0.wav")
    # segunda pasada: se mide la sonoridad integrada y se lleva a −14 LUFS con limitador
    med = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(TMP / "mezcla0.wav"), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    i = float([l for l in med.splitlines() if l.strip().startswith("I:")][-1].split()[1])
    sh("ffmpeg", "-y", "-v", "error", "-i", TMP / "mezcla0.wav", "-af", f"volume={-14.0 - i:.2f}dB,alimiter=limit=0.8:level=false,apad=whole_dur={dur}",
       "-ar", "48000", "-t", dur, TMP / "mezcla.wav")
    print(TMP / "mezcla.wav", "música:", musica[-1].name if musica else "sin música")


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "todo"; dat = datos()
    print(f"duración {dat['dur']:.2f} s · cierre en {dat['cierre']:.2f} s")
    if cmd == "datos": return
    if cmd == "previa":
        ts = [float(x) for x in sys.argv[2:]]
        for v in TMP.glob("previa_*.png"): v.unlink()
        capturar(ts, TMP, "previa_{:02d}.png"); return
    if cmd == "hoja": return hoja(dat, "sinlogo" not in sys.argv)
    if cmd == "audio": return audio(dat)
    logo = "sinlogo" not in sys.argv; suf = "" if logo else "-sin-logo-consulado"
    n = int(dat["dur"] * FPS); FR = TMP / ("cuadros" + suf)
    if "limpio" in sys.argv: shutil.rmtree(FR, ignore_errors=True)
    if not logo and (TMP / "cuadros").exists():
        FR.mkdir(exist_ok=True)
        for i in range(int(dat["cierre"] * FPS)):
            o, d = TMP / "cuadros" / f"c_{i:05d}.jpg", FR / f"c_{i:05d}.jpg"
            if o.exists(): shutil.copyfile(o, d)
    print(capturar([i / FPS for i in range(n)], FR, "c_{:05d}.jpg", logo))
    audio(dat); mudo = TMP / "mudo.mp4"; final = OUT / f"reel-9x16{suf}.mp4"
    sh("ffmpeg", "-y", "-v", "error", "-framerate", FPS, "-i", FR / "c_%05d.jpg", "-c:v", "libx264", "-pix_fmt", "yuv420p",
       "-preset", "slow", "-crf", "16", "-r", FPS, mudo)
    sh("ffmpeg", "-y", "-v", "error", "-i", mudo, "-i", TMP / "mezcla.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
       "-t", dat["dur"], "-map_metadata", "-1", "-fflags", "+bitexact", "-movflags", "+faststart", final)
    sh("ffmpeg", "-y", "-v", "error", "-i", final, "-vf", "crop=1080:1440:0:250", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "slow",
       "-crf", "16", "-c:a", "copy", "-map_metadata", "-1", "-fflags", "+bitexact", "-movflags", "+faststart", OUT / f"reel-3x4{suf}.mp4")
    if logo:   # portada: la invitación ya escrita sobre la tarjeta
        t = dat["frases"]["f8"]["t1"] + .25
        sh("ffmpeg", "-y", "-v", "error", "-i", FR / f"c_{int(t * FPS):05d}.jpg", "-q:v", "2", "-map_metadata", "-1", OUT / "portada.jpg")
    print("listo:", final)


if __name__ == "__main__":
    main()
