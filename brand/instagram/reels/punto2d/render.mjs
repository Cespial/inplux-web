// Render del reel «El punto» v3 (gráfica plana con desenfoque de movimiento por subcuadros).
//   node render.mjs cuadros 0.5,2.3,10.6 [sub]   → out/cuadro_XX.XX.png
//   node render.mjs hoja 0,1,32 [sub]             → out/hoja.png (desde, paso, cantidad; 8 por fila, 1/6 de tamaño)
//   node render.mjs video [sub]                   → out/punto_v3_mudo.mp4 (30 fps, 936 cuadros, sin metadatos)
import { chromium } from 'playwright';
import { spawn, execFileSync } from 'node:child_process';
import { readFileSync, mkdirSync, writeFileSync, existsSync, readdirSync, rmSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { homedir } from 'node:os';
import { fileURLToPath } from 'node:url';

const D = dirname(fileURLToPath(import.meta.url));
const OUT = join(D, 'out'); mkdirSync(OUT, { recursive: true });
const FILES = {
  'reel.html': [join(D, 'reel.html'), 'text/html'],
  'RethinkSans.woff2': [join(D, '../assets/RethinkSans.woff2'), 'font/woff2'],
  'galeria.jpg': [join(D, '../../dia-d-reglas/mj-bn/galeria.jpg'), 'image/jpeg'],
};
const FPS = 30;
const [modo = 'video', a1 = '', a2 = ''] = process.argv.slice(2);

const CANDIDATOS = ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  ...(() => { const c = join(homedir(), 'Library/Caches/ms-playwright'); return existsSync(c) ? readdirSync(c).filter(d => d.startsWith('chromium_headless_shell')).sort().reverse()
      .map(d => join(c, d, 'chrome-headless-shell-mac-arm64/chrome-headless-shell')) : []; })()].filter(existsSync);
let nav;
for (const exe of CANDIDATOS) { try { nav = await chromium.launch({ executablePath: exe, args: ['--force-color-profile=srgb'] }); break; } catch { console.error('no arrancó:', exe); } }
if (!nav) throw new Error('ningún Chromium disponible');
const pag = await nav.newPage({ viewport: { width: 1080, height: 1920 } });
pag.on('pageerror', e => console.error('error en la página:', e.message));
pag.on('console', m => m.type() === 'error' && console.error('consola:', m.text()));
await pag.route('http://punto.local/**', r => {
  const f = FILES[new URL(r.request().url()).pathname.slice(1)];
  return f ? r.fulfill({ body: readFileSync(f[0]), contentType: f[1] }) : r.fulfill({ status: 404 });
});
await pag.goto('http://punto.local/reel.html');
await pag.waitForFunction(() => window.listo === true, null, { timeout: 60000 });
const DUR = await pag.evaluate(() => window.DUR);
const cuadro = (t, sub, tipo = 'image/jpeg', rot = false) => pag.evaluate(([t, sub, tipo, rot]) => { cuadro(t, sub);
  if (rot) { const c = document.getElementById('c').getContext('2d'); c.fillStyle = 'rgba(0,0,0,.6)'; c.fillRect(0, 0, 230, 90);
    c.fillStyle = '#ff0'; c.font = 'bold 72px sans-serif'; c.fillText(t.toFixed(1), 14, 70); }
  return document.getElementById('c').toDataURL(tipo, .95).split(',')[1]; }, [t, sub, tipo, rot]);

if (modo === 'cuadros') {
  const sub = Number(a2 || 10);
  for (const s of a1.split(',').map(Number))
    writeFileSync(join(OUT, `cuadro_${s.toFixed(2).padStart(5, '0')}.png`), Buffer.from(await cuadro(s, sub, 'image/png'), 'base64'));
  console.log('cuadros listos en', OUT);
} else if (modo === 'hoja') {
  const [desde, paso, n] = a1.split(',').map(Number), sub = Number(a2 || 6), tmp = join(OUT, 'hoja_tmp');
  rmSync(tmp, { recursive: true, force: true }); mkdirSync(tmp);
  for (let i = 0; i < n; i++) writeFileSync(join(tmp, `${String(i).padStart(3, '0')}.jpg`), Buffer.from(await cuadro(desde + i * paso, sub, 'image/jpeg', true), 'base64'));
  const filas = Math.ceil(n / 8);
  execFileSync('ffmpeg', ['-y', '-v', 'error', '-framerate', '1', '-i', join(tmp, '%03d.jpg'), '-vf',
    `scale=180:320,tile=8x${filas}`, '-frames:v', '1', join(OUT, 'hoja.png')]);
  rmSync(tmp, { recursive: true, force: true });
  console.log('hoja lista:', join(OUT, 'hoja.png'));
} else {
  const sub = Number(a1 || 10), n = Math.round(DUR * FPS), dest = join(OUT, 'punto_v3_mudo.mp4');
  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', String(FPS), '-i', '-',
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-pix_fmt', 'yuv420p', '-r', String(FPS),
    '-map_metadata', '-1', '-movflags', '+faststart', dest], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let i = 0; i < n; i++) {
    const ok = ff.stdin.write(Buffer.from(await cuadro(i / FPS, sub), 'base64'));
    if (!ok) await new Promise(r => ff.stdin.once('drain', r));
    if (i % 90 === 0) process.stdout.write(`  ${(i / FPS).toFixed(1)} s\n`);
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r));
  console.log('video listo:', dest);
}
await nav.close();
