"""Alinea los planos nuevos a la onda canónica de ../onda/onda.py, con las carpetas de esta pieza.

    python3 alinear.py reja mj-mercado-h-1.jpg [espejo] [gira]
    python3 alinear.py alinear [plano] [16x9|9x16]
    python3 alinear.py hoja
"""
import json, sys
from pathlib import Path

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent / "onda"))
import onda  # noqa: E402

onda.D, onda.O, onda.A, onda.TMP = D, D / "mj" / "originales", D / "assets", D / "tmp"

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "alinear"
    if cmd == "reja": onda.reja(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] != "gira" else "", gira="gira" in sys.argv)
    elif cmd == "hoja":
        for f in onda.FORMATOS: onda.hoja(f)
    else:
        P = json.loads((D / "planos.json").read_text()); solo = [a for a in sys.argv[2:] if a not in onda.FORMATOS]; fs = [a for a in sys.argv[2:] if a in onda.FORMATOS] or list(onda.FORMATOS)
        for f in fs:
            for n, cfg in P.get(f, {}).items():
                if not solo or n in solo: onda.alinear(n, f, cfg)
