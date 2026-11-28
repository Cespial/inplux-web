"""Arma el coro real: hasta N voces de coro/real.json, una por canal cuando se puede, «LATAM» al principio y al final.

    python3 ordenar.py [N]      # → coro/seleccion_real.json
"""
import json, sys
from pathlib import Path

D = Path(__file__).parent; N = int(sys.argv[1]) if len(sys.argv) > 1 else 16
rs = [r for r in json.loads((D / "coro" / "real.json").read_text()) if 0.3 <= r["dur"] <= 1.4]
rs.sort(key=lambda r: (r["persona"] < 0.05, -r["persona"]))                 # primero quien sale a cámara
elegidos, canales = [], {}
for r in rs:
    if canales.get(r["canal"], 0) >= (1 if len(rs) > N * 1.5 else 3): continue
    elegidos.append(r); canales[r["canal"]] = canales.get(r["canal"], 0) + 1
    if len(elegidos) == N: break
latam = [r for r in elegidos if r["pat"] == "latam"]; otros = [r for r in elegidos if r["pat"] != "latam"]
orden = latam[:1] + [x for par in zip(otros, latam[1:-2] + [None] * len(otros)) for x in par if x] + latam[max(1, len(latam) - 2):]
vistos = set(); orden = [r for r in orden if not (r["tramo"] in vistos or vistos.add(r["tramo"]))]
(D / "coro" / "seleccion_real.json").write_text(json.dumps(orden, ensure_ascii=False, indent=1))
print(len(orden), "voces:", " · ".join(f"{r['pat']}({r['canal'][:12]})" for r in orden))
