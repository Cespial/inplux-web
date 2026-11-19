"""Pantallas reales de productos de INPLUX navegándose, como secuencias nítidas (2880×1800) para los planos en macro.

    python3 grabar_productos.py [gobia kelsen tribai]   # → assets/productos/<nombre>/f_%03d.jpg

No graba video (el de Playwright sale blando): toma capturas a doble densidad mientras navega. En Gobia recorre la demo
pública; en Kelsen busca «responsabilidad del Estado»; en Tribai escribe una consulta genérica. Cierra los avisos de
cookies con la opción más privada.
"""
import re, shutil, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

D = Path(__file__).parent; OUT = D / "assets" / "productos"
SITIOS = {"gobia": "https://www.gobia.co/demo", "kelsen": "https://kelsen.io/explorador", "tribai": "https://app.tribai.co"}
CONSULTA = "¿Cuándo se presenta la declaración de renta de personas naturales?"
PRIVADO = ["Solo necesarias", "Solo esenciales", "Rechazar", "Saltar tour", "Saltar", "Omitir"]


def cerrar(pg):
    pg.wait_for_timeout(1200)
    for t in PRIVADO:
        try:
            e = pg.get_by_text(t, exact=True)
            if e.count(): e.first.click(timeout=1200); pg.wait_for_timeout(400)
        except Exception: pass


with sync_playwright() as p:
    b = p.chromium.launch()
    for n in (sys.argv[1:] or SITIOS):
        d = OUT / n; shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True); k = 0
        cx = b.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=2, locale="es-CO", color_scheme="dark")
        pg = cx.new_page()
        def foto():
            global k
            pg.screenshot(path=str(d / f"f_{k:03d}.jpg"), type="jpeg", quality=92); k += 1
        try:
            pg.goto(SITIOS[n], wait_until="domcontentloaded", timeout=45000); pg.wait_for_timeout(4000); cerrar(pg); pg.wait_for_timeout(800)
            if n == "tribai":
                caja = pg.get_by_placeholder(re.compile("pregunta", re.I)).first; caja.click(timeout=6000)
                for i, c in enumerate(CONSULTA):
                    pg.keyboard.type(c)
                    if i % 2 == 0: foto()
                pg.keyboard.press("Enter")
                for _ in range(40): pg.wait_for_timeout(180); foto()
            elif n == "kelsen":
                caja = pg.locator("input[type=search], input[type=text]").first; caja.click(timeout=6000)
                for c in "responsabilidad del Estado": pg.keyboard.type(c); foto()
                pg.keyboard.press("Enter")
                for _ in range(26): pg.wait_for_timeout(160); foto()
            else:
                alto = pg.evaluate("document.documentElement.scrollHeight - innerHeight"); pasos = 70
                for i in range(pasos):
                    v = i / (pasos - 1); e = 2 * v * v if v < .5 else 1 - (-2 * v + 2) ** 2 / 2
                    pg.evaluate(f"scrollTo(0, {min(alto, 2600) * e:.0f})"); pg.wait_for_timeout(60); foto()
        except Exception as e: print(n, "ERROR", str(e)[:200])
        print(n, k, "cuadros", pg.url, pg.title()[:60], flush=True); cx.close()
    b.close()
