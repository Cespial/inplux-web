"""Segundo coro: momentos en que alguien dice «AI», «artificial intelligence» o «inteligencia artificial» (subtítulos originales).

    python3 ia.py          # subs/*-orig.json3 → coro/momentos_ia.json y coro/elegibles_ia.json (1 por video, sin funcionarios)
    python3 tramos.py bajar elegibles_ia.json tramos_ia
"""
import json, re, unicodedata
from pathlib import Path

D = Path(__file__).parent
plano = lambda s: unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
META = {l.split("\t")[0]: l.rstrip("\n").split("\t") for l in (D / "candidatos.tsv").open()}
FUERA = re.compile(r"ministr|mayor|alcald|president|AI Marketing|Mommy Zombie|Ministerio|Austrade", re.I)
MALOS = set(json.loads((D / "coro" / "curaduria.json").read_text())["excluir"])
MALOS_ID = {t.split("_0")[0] for t in MALOS} | {"Tsj8-RjtwNA", "UMWT3xB3FlQ", "cbGjOwzUdCA", "IQ0kcdMd5NY", "UyFYqSHpdE8", "2MB54kfFdIc",
                                                  "Gg85W5cdG3c", "jbNDv8vEQtQ", "qK8yKRiYbmw", "Em59M65gdg", "AgGU14DJBuA", "LAyvvoHhgWk", "G_yMzImbRnw"}
out = []
for f in sorted((D / "subs").glob("*-orig.json3")):
    vid, lang = f.name.split(".")[0], f.name.split(".")[1][:2]; j = json.loads(f.read_text()); ws = []
    for e in j.get("events", []):
        for s in e.get("segs") or []:
            w = s.get("utf8", "").strip()
            if w: ws.append((re.sub(r"[^a-z]", "", plano(w)), (e["tStartMs"] + s.get("tOffsetMs", 0)) / 1000))
    for k in range(len(ws)):
        dos = " ".join(w for w, _ in ws[k:k + 2]); pat = None
        if dos in ("artificial intelligence", "inteligencia artificial"): pat = dos
        elif lang == "en" and ws[k][0] == "ai": pat = "ai"
        if pat: out.append({"id": vid, "t": round(ws[k][1], 2), "pat": pat, "canal": META.get(vid, ["", "", ""])[2],
                            "titulo": META.get(vid, ["", "", "", ""])[3][:70], "ctx": " ".join(w for w, _ in ws[max(0, k - 5):k + 6])})
(D / "coro" / "momentos_ia.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
PRI = {"ai": 0, "inteligencia artificial": 1, "artificial intelligence": 2}; el, por = [], {}
for o in sorted(out, key=lambda o: (PRI[o["pat"]], o["t"])):
    if FUERA.search(o["canal"] + " " + o["titulo"]) or o["id"] in MALOS_ID or o["t"] < 3: continue
    if o["id"] in por: continue
    por[o["id"]] = o; el.append(o)
(D / "coro" / "elegibles_ia.json").write_text(json.dumps(el, ensure_ascii=False, indent=1))
from collections import Counter
print(len(out), "momentos;", len(el), "elegibles ·", Counter(o["pat"] for o in el))
