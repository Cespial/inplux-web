"""Elige qué momentos bajar: hasta 2 por video (prioridad LATAM), sin funcionarios de gobierno ni canales de voz sintética.

    python3 elegir.py      # coro/momentos.json → coro/elegibles.json
"""
import json, re
from pathlib import Path

D = Path(__file__).parent
FUERA = re.compile(r"ministr|mayor|alcald|president|AI Marketing|Mommy Zombie|Ministerio|Austrade", re.I)
PRI = {"latam": 0, "latinoamerica": 1, "america latina": 1, "latin america": 2}
mom = json.loads((D / "coro" / "momentos.json").read_text()); el, por = [], {}
for o in sorted(mom, key=lambda o: (PRI[o["pat"]], o["t"])):
    if FUERA.search(o["canal"] + " " + o["titulo"]): continue
    lst = por.setdefault(o["id"], [])
    if len(lst) >= (2 if o["pat"] == "latam" else 1) or any(abs(o["t"] - x["t"]) < 20 for x in lst): continue
    lst.append(o); el.append(o)
(D / "coro" / "elegibles.json").write_text(json.dumps(el, ensure_ascii=False, indent=1))
from collections import Counter
print(len(el), "tramos de", len(por), "videos ·", Counter(o["pat"] for o in el))
