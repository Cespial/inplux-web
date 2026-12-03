// Render del reel «El punto». Uso (desde la raíz del repo):
//   node brand/instagram/reels/punto/render.mjs cuadros 0.5,2.3,10.6     → out/cuadro_XX.XX.png
//   node brand/instagram/reels/punto/render.mjs video                    → out/punto_mudo.mp4 (30 fps, 936 cuadros)
// Los archivos se sirven por una ruta http falsa para que el canvas pueda leer los píxeles del orador.
import { chromium } from 'playwright';
import { spawn } from 'node:child_process';
import { readFileSync, mkdirSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const D = dirname(fileURLToPath(import.meta.url));
const OUT = join(D, 'out'); mkdirSync(OUT, { recursive: true });
const FILES = {
  'punto.html': [join(D, 'punto.html'), 'text/html'],
  'RethinkSans.woff2': [join(D, '../assets/RethinkSans.woff2'), 'font/woff2'],
  'wordmark-white.svg': [join(D, '../assets/wordmark-white.svg'), 'image/svg+xml'],
  'galeria.jpg': [join(D, '../../dia-d-reglas/mj-bn/galeria.jpg'), 'image/jpeg'],
};
const FPS = 30;
const [modo = 'video', lista = ''] = process.argv.slice(2);

// Chrome instalado; si está a medio actualizar, el headless-shell que Playwright ya tiene en caché.
import { existsSync, readdirSync } from 'node:fs';
import { homedir } from 'node:os';
const CANDIDATOS = ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  ...(() => { const c = join(homedir(), 'Library/Caches/ms-playwright'); return existsSync(c) ? readdirSync(c).filter(d => d.startsWith('chromium_headless_shell')).sort().reverse()
      .map(d => join(c, d, 'chrome-headless-shell-mac-arm64/chrome-headless-shell')) : []; })()].filter(existsSync);
let nav;
for (const exe of CANDIDATOS) { try { nav = await chromium.launch({ executablePath: exe, args: ['--force-color-profile=srgb'] }); break; } catch { console.error('no arrancó:', exe); } }
if (!nav) throw new Error('ningún Chromium disponible');
const pag = await nav.newPage({ viewport: { width: 1080, height: 1920 } });
pag.on('pageerror', e => console.error('error en la página:', e.message));
await pag.route('http://punto.local/**', r => {
  const f = FILES[new URL(r.request().url()).pathname.slice(1)];
  return f ? r.fulfill({ body: readFileSync(f[0]), contentType: f[1] }) : r.fulfill({ status: 404 });
});
await pag.goto('http://punto.local/punto.html');
await pag.evaluate(() => window.listo);
const DUR = await pag.evaluate(() => window.DUR);
const cuadro = (t, tipo = 'image/jpeg') => pag.evaluate(([t, tipo]) => { render(t); return document.getElementById('c').toDataURL(tipo, .96).split(',')[1]; }, [t, tipo]);

if (modo === 'cuadros') {
  for (const s of lista.split(',').map(Number)) {
    writeFileSync(join(OUT, `cuadro_${s.toFixed(2).padStart(5, '0')}.png`), Buffer.from(await cuadro(s, 'image/png'), 'base64'));
  }
  console.log('cuadros listos en', OUT);
} else {
  const n = Math.round(DUR * FPS), dest = join(OUT, 'punto_mudo.mp4');
  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', String(FPS), '-i', '-',
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-r', String(FPS),
    '-map_metadata', '-1', '-movflags', '+faststart', dest], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let i = 0; i < n; i++) {
    const ok = ff.stdin.write(Buffer.from(await cuadro(i / FPS), 'base64'));
    if (!ok) await new Promise(r => ff.stdin.once('drain', r));
    if (i % 90 === 0) process.stdout.write(`  ${(i / FPS).toFixed(1)} s\n`);
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r));
  console.log('video listo:', dest);
}
await nav.close();
