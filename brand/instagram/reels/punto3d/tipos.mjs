// Capa tipográfica 2D sobre los render 3D (la tipografía plana va nítida, no en 3D).
// Uso: node tipos.mjs estilo_gancho estilo_tribai estilo_trama → out/<escena>/tipos.png
import { chromium } from 'playwright';
import { readFileSync, existsSync, readdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { homedir } from 'node:os';
import { fileURLToPath } from 'node:url';

const D = dirname(fileURLToPath(import.meta.url));
const FUENTE = join(D, '../assets/RethinkSans.woff2');
const C = { iv: '#f6f2ec', ink: '#0c0c0b', teal: '#00d7ca', mut: '#77726b', mutd: '#a39d94' };
const cab = (pal, col) => `<div style="position:absolute;left:90px;top:150px;color:${col}">
  <div style="font-size:48px;font-weight:500;letter-spacing:-.5px">Construimos</div>
  <div style="font-size:74px;font-weight:700;letter-spacing:-2px;line-height:.95">${pal}</div></div>`;
const CAPAS = {
  estilo_gancho: `<div style="position:absolute;left:0;right:0;top:1060px;text-align:center;color:${C.ink}">
      <div style="font-size:88px;font-weight:600;letter-spacing:-2px">documentos</div>
      <div style="font-size:42px;font-weight:500;color:${C.mut};margin-top:6px">leídos para responder una pregunta</div></div>`,
  estilo_tribai: cab('asistentes', C.iv) + `<div style="position:absolute;left:90px;bottom:170px;color:${C.iv}">
      <div style="font-size:100px;font-weight:600;letter-spacing:-3px;line-height:1">4 <span style="font-size:48px;font-weight:500;letter-spacing:0;color:${C.mutd}">fuentes verificadas</span></div>
      <div style="font-size:34px;font-weight:500;color:${C.mut};margin-top:18px;letter-spacing:1px">app.tribai.co · captura del 11-nov-2026</div></div>`,
  estilo_trama: `<div style="position:absolute;left:90px;bottom:170px;color:${C.iv}">
      <div style="font-size:46px;font-weight:500;color:${C.mutd}">5.447 documentos.</div>
      <div style="font-size:78px;font-weight:600;letter-spacing:-1.5px;line-height:1.08;margin-top:14px">La siguiente pregunta<br>es la suya<span style="display:inline-block;width:22px;height:22px;border-radius:50%;background:${C.teal};box-shadow:0 0 24px ${C.teal};margin-left:8px"></span></div></div>`,
};

const cands = ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ...(() => {
  const c = join(homedir(), 'Library/Caches/ms-playwright');
  return existsSync(c) ? readdirSync(c).filter(d => d.startsWith('chromium_headless_shell')).sort().reverse()
    .map(d => join(c, d, 'chrome-headless-shell-mac-arm64/chrome-headless-shell')) : [];
})()].filter(existsSync);
let nav; for (const e of cands) { try { nav = await chromium.launch({ executablePath: e }); break; } catch {} }
const pag = await nav.newPage({ viewport: { width: 1080, height: 1920 } });
await pag.route('http://t.local/**', r => {
  const f = decodeURIComponent(new URL(r.request().url()).pathname);
  if (f === '/f.woff2') return r.fulfill({ body: readFileSync(FUENTE), contentType: 'font/woff2' });
  return r.fulfill({ body: readFileSync(join(D, 'out', f)), contentType: 'image/png' });
});
for (const esc of process.argv.slice(2)) {
  await pag.setContent(`<html><head><style>@font-face{font-family:R;src:url(http://t.local/f.woff2) format("woff2");font-weight:400 800}
    *{margin:0;padding:0}body{width:1080px;height:1920px;overflow:hidden;font-family:R;-webkit-font-smoothing:antialiased;
    background:url(http://t.local/${esc}/0000.png) 0 0/1080px 1920px}</style></head><body>${CAPAS[esc]}</body></html>`);
  await pag.evaluate(() => document.fonts.ready);
  await pag.screenshot({ path: join(D, 'out', esc, 'tipos.png') });
  console.log('listo', esc);
}
await nav.close();
