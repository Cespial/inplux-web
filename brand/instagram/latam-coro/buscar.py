"""Coro de «LATAM»: transcribe los audios CC BY con Whisper y recorta cada vez que alguien dice la región.

    python3 buscar.py            # fuentes/audio/*.m4a → fuentes/whisper/*.json → coro/candidatos.json + coro/clips/*.wav

Busca «LATAM», «Latin America», «Latinoamérica», «América Latina». Los tiempos de Whisper se adelantan o atrasan
hasta ~0,5 s: el corte se ajusta al valle de energía más cercano a cada lado de la palabra.
"""
import json, re, subprocess, unicodedata
from pathlib import Path
import numpy as np

D = Path(__file__).parent; AU = D / "fuentes/audio"; WH = D / "fuentes/whisper"; WH.mkdir(parents=True, exist_ok=True)
CL = D / "coro/clips"; CL.mkdir(parents=True, exist_ok=True); TMP = Path("/tmp/latam-coro"); TMP.mkdir(exist_ok=True)
MODELO = Path.home() / "whisper-modelos/ggml-large-v3-turbo-q5_0.bin"
SR = 48000


def plano(s): return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()


def transcribir(m4a):
    js = WH / f"{m4a.stem}.json"
    if js.exists(): return json.loads(js.read_text())
    wav = TMP / f"{m4a.stem}.wav"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", m4a, "-ar", "16000", "-ac", "1", wav], check=True)
    subprocess.run(["whisper-cli", "-m", MODELO, "-l", "auto", "-ojf", "-dtw", "large.v3.turbo", "-of", WH / m4a.stem, "-f", wav],
                   check=True, capture_output=True)
    wav.unlink(); return json.loads(js.read_text())


def palabras(j):
    out = []
    for seg in j["transcription"]:
        for t in seg.get("tokens", []):
            tx = t["text"]
            if tx.startswith("[_") or not tx.strip(): continue
            ini, fin = t["offsets"]["from"] / 1000, t["offsets"]["to"] / 1000
            if tx.startswith(" ") or not out: out.append({"w": tx.strip(), "i": ini, "f": fin, "p": [t["p"]]})
            else: out[-1]["w"] += tx; out[-1]["f"] = fin; out[-1]["p"].append(t["p"])
    return out


PATRONES = [("latam", 1), ("latinoamerica", 1), ("latin america", 2), ("america latina", 2)]


def aciertos(ws):
    for k in range(len(ws)):
        for pat, n in PATRONES:
            texto = " ".join(re.sub(r"[^a-z ]", "", plano(w["w"])) for w in ws[k:k + n])
            if texto.startswith(pat) or (n == 1 and pat in texto.replace("#", "")):
                grupo = ws[k:k + n]
                yield {"pat": pat, "i": grupo[0]["i"], "f": grupo[-1]["f"], "p": float(np.mean(sum((w["p"] for w in grupo), []))),
                       "ctx": " ".join(w["w"] for w in ws[max(0, k - 8):k + n + 6])}
                break


def leer(m4a, a, b):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", m4a, "-ac", "1", "-ar", str(SR),
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def ajustar(x, i, f):
    """Bordes en el valle de energía (ventanas de 10 ms) más cercano fuera de la palabra estimada."""
    h = SR // 100; rms = np.sqrt(np.convolve(x ** 2, np.ones(h) / h, "same"))[::h]
    e = 20 * np.log10(rms + 1e-6); piso = np.percentile(e, 10)
    def valle(desde, paso, lim):
        k = desde
        while 0 < k < len(e) - 1 and abs(k - desde) < lim:
            if e[k] < piso + 8: return k
            k += paso
        return k
    a = valle(int(i * 100), -1, 30); b = valle(int(f * 100), +1, 40)
    return a / 100, b / 100, float(e.max() - piso)


def main():
    cands = []
    for m4a in sorted(AU.glob("*.m4a")):
        try: ws = palabras(transcribir(m4a))
        except Exception as ex: print("ERROR", m4a.stem, ex); continue
        n = 0
        for h in aciertos(ws):
            a0 = max(0, h["i"] - 0.6); x = leer(m4a, a0, h["f"] + 0.8)
            a, b, rango = ajustar(x, h["i"] - a0, h["f"] - a0)
            if not 0.25 < b - a < 1.6: continue
            nom = f"{m4a.stem}_{h['i']:07.2f}"
            pista = x[int(a * SR):int(b * SR)]
            fade = int(0.012 * SR); pista = pista.copy(); pista[:fade] *= np.linspace(0, 1, fade); pista[-fade:] *= np.linspace(1, 0, fade)
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", CL / f"{nom}.wav"],
                           input=pista.tobytes(), check=True)
            cands.append({"clip": nom, "video": m4a.stem, "pat": h["pat"], "t": round(a0 + a, 2), "dur": round(b - a, 2),
                          "p": round(h["p"], 3), "rango_db": round(rango, 1), "ctx": h["ctx"]}); n += 1
        print(m4a.stem, len(ws), "palabras,", n, "aciertos", flush=True)
    (D / "coro/candidatos.json").write_text(json.dumps(cands, ensure_ascii=False, indent=1))
    print(len(cands), "candidatos")


if __name__ == "__main__":
    main()
