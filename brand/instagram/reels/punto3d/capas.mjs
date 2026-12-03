// Capa tipográfica 2D del reel «El punto» v2: un PNG transparente por cuadro, encima del 3D.
// Uso: node capas.mjs [desde hasta] → out/capas/NNNN.png (1080×1920, fondo transparente)
// Los tiempos siguen a animacion.py (30 fps, un tiempo = 0,5 s). Cifras de src/content/work.ts.
import { chromium } from 'playwright';
import { readFileSync, existsSync, readdirSync, mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { homedir } from 'node:os';
import { fileURLToPath } from 'node:url';

const D = dirname(fileURLToPath(import.meta.url));
const OUT = join(D, 'out/capas'); mkdirSync(OUT, { recursive: true });
const [desde = 0, hasta = 935] = process.argv.slice(2).map(Number);

const HTML = `<html><head><style>
@font-face{font-family:R;src:url(http://t.local/f.woff2) format("woff2");font-weight:400 800}
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1920px;overflow:hidden;font-family:R;-webkit-font-smoothing:antialiased;background:transparent}
.c{position:absolute;opacity:0;will-change:transform,opacity}
.cab{left:90px;top:150px}.cab .a{font-size:48px;font-weight:500;letter-spacing:-.5px}
.cab .b{font-size:74px;font-weight:700;letter-spacing:-2px;line-height:.95}
.pie{left:90px;bottom:170px}
.n{font-size:100px;font-weight:600;letter-spacing:-3px;line-height:1}
.n small{font-size:46px;font-weight:500;letter-spacing:0;margin-left:14px}
.f{font-size:34px;font-weight:500;letter-spacing:1px;margin-top:18px}
.pt{display:inline-block;width:22px;height:22px;border-radius:50%;background:#00d7ca;box-shadow:0 0 24px #00d7ca;margin-left:8px}
</style></head><body>
<div class="c" id="doc" style="left:0;right:0;top:1060px;text-align:center;color:#0c0c0b">
  <div style="font-size:88px;font-weight:600;letter-spacing:-2px">documentos</div>
  <div style="font-size:42px;font-weight:500;color:#77726b;margin-top:6px">leídos para responder una pregunta</div></div>
<div class="c cab" id="cab"><div class="a">Construimos</div><div class="b" id="cabp"></div></div>
<div class="c pie" id="pie"><div class="n" id="pn"></div><div class="f" id="pf"></div></div>
<div class="c pie" id="cierre" style="color:#f6f2ec">
  <div style="font-size:46px;font-weight:500;color:#a39d94">5.447 documentos.</div>
  <div style="font-size:78px;font-weight:600;letter-spacing:-1.5px;line-height:1.08;margin-top:14px">La siguiente pregunta<br>es la suya<span class="pt"></span></div></div>
<div class="c" id="velo" style="inset:0;background:radial-gradient(ellipse 75% 40% at 50% 50%,rgba(8,8,8,.88),rgba(8,8,8,.55) 70%,rgba(8,8,8,.35))"></div>
<div class="c" id="firma" style="left:0;right:0;top:760px;text-align:center;color:#f6f2ec">
  <div style="font-size:150px;font-weight:700;letter-spacing:-5px">INPLUX</div>
  <div style="font-size:44px;font-weight:500;color:#a39d94;margin-top:24px">Buscadores · Asistentes · Productos</div>
  <div style="font-size:52px;font-weight:600;margin-top:70px">inplux<span class="pt" style="width:16px;height:16px;margin:0 4px"></span>co</div></div>
</body></html>`;

// --------------------------------------------------------------- guion de la capa (corre en la página)
function render(t) {
  const cl = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), seg = (t, a, b) => cl((t - a) / (b - a));
  const eo = k => 1 - (1 - k) ** 3;
  const $ = id => document.getElementById(id);
  // entra subiendo 40 px en 0,3 s y sale bajando en 0,2 s
  const ver = (el, a, b, sube = 40) => {
    const ki = eo(seg(t, a, a + 0.3)), ko = seg(t, b - 0.2, b);
    el.style.opacity = t < a || t > b ? 0 : ki * (1 - ko);
    el.style.transform = `translateY(${(1 - ki) * sube + ko * 20}px)`;
  };
  const miles = n => n.toLocaleString('es-CO').replace(/,/g, '.');
  const C = { iv: '#f6f2ec', ink: '#0c0c0b', mut: '#77726b', mutd: '#a39d94' };

  ver($('doc'), 1.05, 2.4);

  // cabecera «Construimos ___»
  const cab = $('cab'), cabp = $('cabp');
  const tramos = [[5.2, 10.25, 'buscadores', C.ink], [11.0, 14.25, 'asistentes', C.iv], [14.4, 19.95, 'productos', C.iv]];
  const tr = tramos.find(([a, b]) => t >= a && t <= b);
  if (tr) { cabp.textContent = tr[2]; cab.style.color = tr[3]; ver(cab, tr[0], tr[1], 30); } else cab.style.opacity = 0;

  // pie con la prueba de cada tramo
  const pie = $('pie'), pn = $('pn'), pf = $('pf');
  let p = null;
  if (t >= 6.5 && t <= 10.2) {
    const filas = [[6.5, '2.660', 'laudos arbitrales'], [7.5, '2.787', 'providencias del Consejo de Estado'], [8.5, '1985–2026', 'cobertura']];
    const f = filas.filter(([a]) => t >= a).pop();
    const k = eo(seg(t, f[0], f[0] + 0.45));
    const num = /^\d/.test(f[1]) && f[1].includes('.') ? miles(Math.round(k * Number(f[1].replace('.', '')))) : f[1];
    p = [6.5, 10.2, num, f[2], 'laudos.co · captura del 11-nov-2026', C.ink, C.mut];
    if (t >= 9.3) p = [6.5, 10.2, '5.447', 'en un solo buscador', 'laudos.co · captura del 11-nov-2026', C.ink, C.mut];
  } else if (t >= 11.9 && t <= 14.2) {
    const n = [12.0, 12.5, 13.0, 13.5].filter(a => t >= a).length;
    p = [11.9, 14.2, String(Math.max(1, n)), n === 1 ? 'fuente verificada' : 'fuentes verificadas', 'app.tribai.co · captura del 11-nov-2026', C.iv, C.mut];
  } else if (t >= 14.6 && t <= 19.9) {
    const prods = [['Tribai', 'Tributación · tribai.co'], ['Gobia', 'Gestión pública · gobia.co'], ['Laudos', 'Arbitraje · laudos.co'],
                   ['Porkia', 'Porcicultura · porkia.co'], ['MiMotoYa', 'Movilidad']];
    const i = Math.min(4, Math.floor((t - 14.6) / 1.08));
    const a = 14.6 + i * 1.08;
    p = [a + 0.15, Math.min(19.9, a + 1.05), prods[i][0], '', prods[i][1], C.iv, C.mutd];
  } else if (t >= 20.0 && t <= 23.4) {
    const pasos = [[20.0, 1], [20.25, 2], [20.5, 4], [20.75, 8], [21.0, 16], [21.5, 64], [22.0, 256], [22.5, 1024], [23.0, 5447]];
    const n = pasos.filter(([a]) => t >= a).pop()[1];
    p = [20.0, 23.4, miles(n), n === 1 ? 'documento' : 'documentos', '', C.iv, C.mutd];
  }
  if (p) {
    const largo = p[3].length > 20 ? 'display:block;margin:10px 0 0 4px;' : '';
    pn.innerHTML = p[2] + (p[3] ? `<small style="${largo}color:${p[6]}">${p[3]}</small>` : '');
    pf.textContent = p[4]; pf.style.color = p[6]; pie.style.color = p[5];
    if (t >= 14.6 && t <= 19.9) pn.style.fontSize = '110px'; else pn.style.fontSize = '';
    ver(pie, p[0], p[1], 30);
  } else pie.style.opacity = 0;

  ver($('cierre'), 24.9, 27.4);
  ver($('firma'), 27.7, 31.3, 50);
  $('velo').style.opacity = t < 27.5 ? 0 : eo(seg(t, 27.5, 28.0));
}

// --------------------------------------------------------------- navegador
const cands = ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ...(() => {
  const c = join(homedir(), 'Library/Caches/ms-playwright');
  return existsSync(c) ? readdirSync(c).filter(d => d.startsWith('chromium_headless_shell')).sort().reverse()
    .map(d => join(c, d, 'chrome-headless-shell-mac-arm64/chrome-headless-shell')) : [];
})()].filter(existsSync);
let nav; for (const e of cands) { try { nav = await chromium.launch({ executablePath: e }); break; } catch {} }
const pag = await nav.newPage({ viewport: { width: 1080, height: 1920 } });
await pag.route('http://t.local/**', r => r.fulfill({ body: readFileSync(join(D, '../assets/RethinkSans.woff2')), contentType: 'font/woff2' }));
await pag.setContent(HTML);
await pag.evaluate(() => document.fonts.ready);
await pag.evaluate(`window.render = ${render.toString()}`);
for (let f = desde; f <= hasta; f++) {
  await pag.evaluate(t => window.render(t), f / 30);
  await pag.screenshot({ path: join(OUT, String(f).padStart(4, '0') + '.png'), omitBackground: true });
  if (f % 150 === 0) console.log('capa', f);
}
await nav.close();
