"""Corte de ~15 s para pauta, sacado de la pieza completa: gancho real + coro + muro → «AI» → «LATAM + AI» → fecha y cierre.

    python3.14 corte15.py en|es

Los empalmes caen en el pulso de la música (rejilla de 0,5 s) para que el ritmo no tropiece; 20 ms de fundido en cada uno.
"""
import subprocess, sys
from pathlib import Path

D = Path(__file__).resolve().parent; L = sys.argv[1] if len(sys.argv) > 1 else "en"
T = {"en": dict(futuro=2.75, compra=11.5, ia_b=18.0, hecha=19.5, G=25.5, ven=28.0),
     "es": dict(futuro=4.25, compra=11.5, ia_b=19.5, hecha=21.0, G=27.5, ven=30.75)}[L]
TRAMOS = [(T["futuro"], T["compra"]),                 # «The future of…» + 14 voces + muro de caras
          (T["ia_b"], T["hecha"] - 0.05),             # las últimas voces de «AI» y la tarjeta «LATAM + AI» (antes de que entre Collision)
          (T["G"] - 0.05, T["ven"] + 3.0)]            # golpe final: Golden Gate, fecha, ciudad y la tarjeta de cierre armada
fuente = D / "out" / L / "latam-9x16.mp4"; dest = D / "out" / L; dur = sum(b - a for a, b in TRAMOS)
fc = []
for j, (a, b) in enumerate(TRAMOS):
    fc.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS[v{j}]")
    fc.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={b - a - 0.02:.3f}:d=0.02[a{j}]")
fc.append("".join(f"[v{j}][a{j}]" for j in range(len(TRAMOS))) + f"concat=n={len(TRAMOS)}:v=1:a=1[v][a0]")
fc.append(f"[a0]afade=t=out:st={dur - 0.5:.3f}:d=0.5[a]")
for nombre, extra in (("latam-15s-9x16.mp4", []), ("latam-15s-4x5.mp4", ["-vf", "crop=1080:1350:0:285"])):
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", str(fuente), "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]"]
    if extra:
        cmd = ["ffmpeg", "-y", "-v", "error", "-i", str(dest / "latam-15s-9x16.mp4")] + extra + ["-c:a", "copy"]
    cmd += ["-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p"] + ([] if extra else ["-c:a", "aac", "-b:a", "256k"]) + ["-movflags", "+faststart", str(dest / nombre)]
    subprocess.run(cmd, check=True); print(dest / nombre, f"{dur:.2f} s")
