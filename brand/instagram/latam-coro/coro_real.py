"""Prepara cada tramo real para el coro: palabra exacta (Whisper), cuadros, máscara de persona (Vision) y audio.

    python3 coro_real.py         # fuentes/tramos/*.mp4 → coro/real/<tramo>/{f_###.jpg, m_###.png, voz.wav, info.json} + coro/real.json

El tramo empieza 1,2 s antes del momento que marcan los subtítulos. Whisper con tiempos por palabra afina el inicio y
el fin; luego se ajustan al valle de energía. Se descarta el tramo si no hay persona a cámara durante la palabra.
"""
import json, re, shutil, subprocess, unicodedata
from pathlib import Path
import numpy as np, cv2

import sys
D = Path(__file__).parent; IA = "ia" in sys.argv[1:]; SUF = "_ia" if IA else ""
TR = D / "fuentes" / f"tramos{SUF}"; RE = D / "coro" / f"real{SUF}"; RE.mkdir(parents=True, exist_ok=True)
MOD = Path.home() / "whisper-modelos/ggml-large-v3-turbo-q5_0.bin"; SR = 48000; FPS = 30
EL = {}
for e in json.loads((D / "coro" / f"elegibles{SUF}.json").read_text()):
    EL[f"{e['id']}_{e['t']:07.2f}"] = e; EL[f"{e['id']}_{max(0, e['t'] - 1.2):07.2f}"] = e     # antes y después del renombre
EL["Htp6P-QYJMY_0015.87"] = {"id": "Htp6P-QYJMY", "t": 15.87, "pat": "america latina", "canal": "CAF -banco de desarrollo de Latam y el Caribe-", "titulo": "Innovation in Latin America"}
plano = lambda s: re.sub(r"[^a-z]", "", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower())
PRIMERA = {"latam": "latam", "latinoamerica": "latinoamerica", "latin america": "latin", "america latina": "america",
           "ai": "ai", "artificial intelligence": "artificial", "inteligencia artificial": "inteligencia"}
ULTIMA = {"latam": "latam", "latinoamerica": "latinoamerica", "latin america": "america", "america latina": "latina",
          "ai": "ai", "artificial intelligence": "intelligence", "inteligencia artificial": "artificial"}
DOS = ("latin america", "america latina", "artificial intelligence", "inteligencia artificial")


def sh(*a, **k): return subprocess.run([str(x) for x in a], check=True, capture_output=True, **k)


def texto(mp4):
    """Texto del tramo con Whisper (en el texto acierta; en los tiempos no): minúsculas, sin tildes ni números."""
    wav = Path("/tmp/cr.wav"); sh("ffmpeg", "-v", "error", "-y", "-i", mp4, "-ac", "1", "-ar", "16000", wav)
    t = sh("whisper-cli", "-m", MOD, "-l", "auto", "-nt", "-f", wav, text=True).stdout
    return " ".join(w for w in (plano(x) for x in t.split()) if w and w.isalpha())


def alinear(items):
    """Lote al alineador forzado (entorno aislado con torch)."""
    ent, sal = Path("/tmp/al_in.json"), Path("/tmp/al_out.json"); ent.write_text(json.dumps(items))
    subprocess.run(["uv", "run", "-q", "--with", "torch", "--with", "torchaudio", "--with", "soundfile", str(D / "alinear.py"), str(ent), str(sal)],
                   check=True, capture_output=True)
    return json.loads(sal.read_text())


def palabra(ws, pat):
    """(inicio, fin) de la palabra más cercana a 1,2 s en la alineación."""
    n = 2 if pat in DOS else 1; mejor = None
    for k, (w, a, b) in enumerate(ws):
        if not (w == "ai" if pat == "ai" else w.startswith(PRIMERA[pat])): continue
        if n == 2 and not (k + 1 < len(ws) and ws[k + 1][0].startswith(ULTIMA[pat])): continue
        fin = ws[k + n - 1][2]; previa = ws[k - 1][2] if k > 0 else 0.0; sig = ws[k + n][1] if k + n < len(ws) else fin + 0.2
        ini = max(a - 0.03, previa + 0.01); fin = min(fin + 0.07, sig - 0.005)
        if mejor is None or abs(a - 1.2) < abs(mejor[0] - 1.2): mejor = (ini, fin)
    return mejor


def pat_corto(e): return e["pat"] == "ai"


def leer(mp4):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(mp4), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).T.copy()


def ajustar(x, a, b):
    """Los márgenes ya vienen de palabra(): sin invadir la palabra anterior ni la siguiente."""
    return max(0.0, a), b


def main():
    res, nuevos = [], []
    for mp4 in sorted(TR.glob("*.mp4")):
        e = EL.get(mp4.stem)
        if not e: continue
        canon = f"{e['id']}_{e['t']:07.2f}"; info = RE / canon / "info.json"
        if info.exists():
            d = json.loads(info.read_text())
            if all(x["tramo"] != d["tramo"] for x in res): res.append(d)
            continue
        if any(x["clave"] == canon for x in nuevos): continue
        w = Path(f"/tmp/cr_{mp4.stem}.wav"); sh("ffmpeg", "-v", "error", "-y", "-i", mp4, "-ac", "1", "-ar", "16000", w)
        nuevos.append({"clave": canon, "archivo": mp4.stem, "wav": str(w), "texto": texto(mp4)}); print(mp4.stem, "|", nuevos[-1]["texto"], flush=True)
    ali = alinear(nuevos) if nuevos else {}
    for it in nuevos:
        mp4 = TR / f"{it['archivo']}.mp4"; e = EL[it["clave"]]; dst = RE / it["clave"]; info = dst / "info.json"
        ws = ali.get(it["clave"])
        p = palabra(ws, e["pat"]) if isinstance(ws, list) else None
        if not p: print(mp4.stem, "sin palabra"); continue
        x = leer(mp4); a, b = ajustar(x, *p)
        if not (0.15 if pat_corto(e) else 0.25) < b - a < 1.8: print(mp4.stem, "duración rara", b - a); continue
        shutil.rmtree(dst, ignore_errors=True); (dst / "f").mkdir(parents=True)
        sh("ffmpeg", "-v", "error", "-y", "-ss", f"{max(0, a - 0.1):.3f}", "-t", f"{b - a + 0.25:.3f}", "-i", mp4, "-vf", f"fps={FPS}", "-q:v", "2", dst / "f" / "f_%03d.jpg")
        sh(D / "mascaras", dst / "f", dst / "m")
        y = x[:, int(a * SR):int(b * SR)].copy(); fd = int(0.01 * SR); y[:, :fd] *= np.linspace(0, 1, fd); y[:, -fd:] *= np.linspace(1, 0, fd)
        sh("ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", dst / "voz.wav", input=y.T.tobytes())
        # ¿hay persona? fracción media de la máscara y altura de su caja
        ms = [cv2.imread(str(f), 0) for f in sorted((dst / "m").glob("*.png"))]; fr = float(np.mean([(m > 128).mean() for m in ms])) if ms else 0
        d = {"tramo": it["clave"], "id": e["id"], "pat": e["pat"], "canal": e["canal"], "titulo": e["titulo"], "dur": round(b - a, 2), "persona": round(fr, 3)}
        info.write_text(json.dumps(d, ensure_ascii=False)); res.append(d); print(it["clave"], d["pat"], d["dur"], "persona", d["persona"], flush=True)
    (D / "coro" / f"real{SUF}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1)); print(len(res), "tramos listos")


if __name__ == "__main__":
    main()
