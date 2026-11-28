"""Momentos en que alguien dice la región, leídos de los subtítulos automáticos originales de YouTube (json3, tiempo por palabra).

    python3 momentos.py        # subs/*-orig.json3 → coro/momentos.json (id, segundo, palabra, contexto)
"""
import json, re, unicodedata
from pathlib import Path

D = Path(__file__).parent
plano = lambda s: unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
PAT = [("latam", 1), ("latinoamerica", 1), ("latin america", 2), ("america latina", 2)]
META = {l.split("\t")[0]: l.rstrip("\n").split("\t") for l in (D / "candidatos.tsv").open()}

out = []
for f in sorted((D / "subs").glob("*-orig.json3")):
    vid = f.name.split(".")[0]; j = json.loads(f.read_text()); ws = []
    for e in j.get("events", []):
        for s in e.get("segs") or []:
            w = s.get("utf8", "").strip()
            if w: ws.append((w, (e["tStartMs"] + s.get("tOffsetMs", 0)) / 1000))
    for k in range(len(ws)):
        for pat, n in PAT:
            txt = " ".join(re.sub(r"[^a-z ]", "", plano(w)) for w, _ in ws[k:k + n])
            if txt == pat or txt == pat + "s":
                fin = ws[k + n][1] if k + n < len(ws) else ws[k][1] + 1.2
                out.append({"id": vid, "t": round(ws[k][1], 2), "fin": round(min(fin, ws[k][1] + 1.6), 2), "pat": pat,
                            "canal": META.get(vid, ["", "", ""])[2], "titulo": META.get(vid, ["", "", "", ""])[3][:70],
                            "ctx": " ".join(w for w, _ in ws[max(0, k - 6):k + n + 5])})
                break
(D / "coro" / "momentos.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
from collections import Counter
print(len(out), "momentos en", len({o["id"] for o in out}), "videos ·", Counter(o["pat"] for o in out))
