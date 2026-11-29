"""El gancho real: «the future of…» (en) y «el futuro de…» (es), cortado justo antes de la región.

    python3 gancho.py      # fuentes/gancho/*.mp4 → coro/gancho/<idioma>/{f/f_###.jpg, voz.wav, info.json}
"""
import json, shutil, subprocess
from pathlib import Path
import numpy as np

D = Path(__file__).parent; SR = 48000; FPS = 30
G = {"en": ("fxM9ZWkdaA0", "on the future of digital innovation in latin america thank you", ["the", "future", "of"], "Global Startups"),
     "es": ("b1B90llg0Rs", "cincuenta anos conectando el futuro de latinoamerica", ["el", "futuro", "de"], "Eventos UTPL")}
items = []
for lang, (vid, txt, _, _) in G.items():
    w = Path(f"/tmp/gancho_{lang}.wav"); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", D / "fuentes" / "gancho" / f"{vid}.mp4", "-ac", "1", "-ar", "16000", w], check=True)
    items.append({"clave": lang, "wav": str(w), "texto": txt})
ent, sal = Path("/tmp/g_in.json"), Path("/tmp/g_out.json"); ent.write_text(json.dumps(items))
subprocess.run(["uv", "run", "-q", "--with", "torch", "--with", "torchaudio", "--with", "soundfile", str(D / "alinear.py"), str(ent), str(sal)], check=True)
ali = json.loads(sal.read_text())
for lang, (vid, txt, frase, canal) in G.items():
    ws = ali[lang]; k = next(i for i in range(len(ws)) if [w for w, _, _ in ws[i:i + 3]] == frase)
    a = max(0.0, ws[k][1] - 0.04); b = ws[k + 2][2] + 0.05; sig = ws[k + 3][1]; b = min(b, sig - 0.01)
    pal = [(w, round(x - a, 3)) for w, x, _ in ws[k:k + 3]]
    mp4 = D / "fuentes" / "gancho" / f"{vid}.mp4"; dst = D / "coro" / "gancho" / lang; shutil.rmtree(dst, ignore_errors=True); (dst / "f").mkdir(parents=True)
    pre = 0.6                                  # cuadros desde 0,6 s antes: la persona ya está en pantalla cuando empieza a hablar
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0, a - pre):.3f}", "-t", f"{b - a + pre + 0.3:.3f}", "-i", mp4, "-vf", f"fps={FPS}", "-q:v", "2", dst / "f" / "f_%03d.jpg"], check=True)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32).reshape(-1, 2).T.copy(); y = x[:, int(a * SR):int(b * SR)].copy(); fd = int(0.012 * SR)
    y[:, :fd] *= np.linspace(0, 1, fd); y[:, -fd:] *= np.linspace(1, 0, fd)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", dst / "voz.wav"], input=y.T.tobytes(), check=True)
    info = {"id": vid, "canal": canal, "dur": round(b - a, 3), "pre": min(pre, a), "palabras": pal}
    (dst / "info.json").write_text(json.dumps(info, ensure_ascii=False)); print(lang, info)
