// Pista sintetizada del reel «El punto»: 120 BPM, 31,2 s, sin muestras de terceros.
// Forma de energía copiada del referente (medida, no su música): entra a los 3 s, cae al pasar a negro (10,5),
// respira en 13–15,5, acumula en la cuenta (20–23,2), golpe al revelar (23,25), pico en la firma (28).
// Un «pop» agudo marca cada aterrizaje del punto. Uso: node musica.mjs → out/musica.wav
import { writeFileSync, mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const D = dirname(fileURLToPath(import.meta.url)); mkdirSync(join(D, 'out'), { recursive: true });
const SR = 48000, DUR = 31.2, N = Math.round(SR * DUR), B = 0.5;
const L = new Float32Array(N), R = new Float32Array(N);
let seed = 7; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647) * 2 - 1;
const add = (i, v, pan = 0) => { if (i >= 0 && i < N) { L[i] += v * (1 - pan) ; R[i] += v * (1 + pan); } };
const en = (t, tramos) => tramos.some(([a, b]) => t >= a - 1e-6 && t < b - 1e-6);

const LLENO = [[3, 9], [10.5, 13], [15.5, 20], [24, 31.2]];
// acordes por compás (2 s): Am · F · C · G
const ACORDES = [[220, 261.63, 329.63], [174.61, 220, 261.63], [196, 261.63, 329.63], [196, 246.94, 293.66]];
const RAIZ = [55, 43.65, 65.41, 49];

function bombo(t0, g = 1, largo = .32) {
  const s = Math.round(t0 * SR); let ph = 0;
  for (let k = 0; k < largo * SR; k++) { const tt = k / SR, f = 48 + 110 * Math.exp(-tt * 28); ph += 2 * Math.PI * f / SR;
    add(s + k, Math.sin(ph) * Math.exp(-tt * 9) * .9 * g); }
}
function plato(t0, g = .12, dec = 45) {
  const s = Math.round(t0 * SR); let prev = 0;
  for (let k = 0; k < .09 * SR; k++) { const n = rnd(), h = n - prev; prev = n; add(s + k, h * Math.exp(-k / SR * dec) * g, .25); }
}
function pop(t0, g = .22) {   // el sonido del punto
  const s = Math.round(t0 * SR); let ph = 0;
  for (let k = 0; k < .18 * SR; k++) { const tt = k / SR, f = 1500 - 500 * Math.min(1, tt * 20); ph += 2 * Math.PI * f / SR;
    add(s + k, Math.sin(ph) * Math.exp(-tt * 30) * g, -.15); }
}
function impacto(t0, g = 1) {
  bombo(t0, 1.3 * g, .9);
  const s = Math.round(t0 * SR); let lp = 0;
  for (let k = 0; k < 1.2 * SR; k++) { lp += .08 * (rnd() - lp); add(s + k, lp * Math.exp(-k / SR * 3.5) * .5 * g); }
}

// pad (siempre), bajo y percusión por tramos
let lpB = 0, phB = 0, lpP = [0, 0, 0];
const phP = [0, 0, 0];
for (let i = 0; i < N; i++) {
  const t = i / SR, c = Math.floor(t / 2) % 4;
  // pad: tres senos con vibrato lento; más presente en los respiros
  const padG = en(t, [[13, 15.5], [20, 23.25]]) ? .07 : t < 3 ? .05 : .045;
  let pad = 0;
  ACORDES[c].forEach((f, j) => { phP[j] += 2 * Math.PI * f * (1 + .002 * Math.sin(t * 5 + j)) / SR; pad += Math.sin(phP[j]) + .3 * Math.sin(2 * phP[j]); });
  const ataque = Math.min(1, (t % 2) / .25);
  add(i, pad * padG * ataque * (t > 31.0 ? (31.2 - t) / .2 : 1), Math.sin(t * .7) * .2);
  // bajo en corcheas, diente de sierra filtrado, con «sidechain» del bombo
  if (en(t, LLENO)) {
    const f = RAIZ[c] * ((Math.floor(t / .25) % 4 === 3) ? 2 : 1);
    phB = (phB + f / SR) % 1; const saw = 2 * phB - 1;
    const corte = .02 + .05 * (t > 27.5 ? 1.6 : 1);
    lpB += corte * (saw - lpB);
    const side = 1 - .7 * Math.exp(-((t % B)) * 12);
    const nota = Math.exp(-((t % .25)) * 5);
    add(i, lpB * .55 * side * nota);
  }
}
// percusión
for (let k = 0; k * .25 < DUR; k++) {
  const t = k * .25, tiempo = k % 2 === 0;
  if (tiempo && en(t, LLENO)) bombo(t);
  if (!tiempo && en(t, LLENO)) plato(t, t > 27.5 ? .16 : .12);
  if (en(t, [[20, 23.25]])) plato(t, .05 + .1 * (t - 20) / 3.25, 70);   // la cuenta acelera
}
for (let t = 20; t < 23.25; t += .125) if (t > 22) plato(t, .09, 80);
// riser de la cuenta
{ let lp = 0; for (let i = Math.round(20 * SR); i < Math.round(23.25 * SR); i++) { const t = i / SR, k = (t - 20) / 3.25;
  lp += (.01 + .25 * k * k) * (rnd() - lp); add(i, lp * .35 * k * k); } }
bombo(1.0, 1.0, .6);
impacto(10.5, .8); impacto(23.25, 1); impacto(28.0, .6);
// aterrizajes del punto (mismos tiempos que punto.html)
[1.0, 3.0, 4.6, 5.55, 7.25, 8.8, 9.55, 10.45, 12.2, 15.1, 16.85, 18.6, 26.1, 28.3].forEach(t => pop(t));

// mezcla: saturación suave y pico a −1 dBFS
let pk = 0; for (let i = 0; i < N; i++) { L[i] = Math.tanh(L[i] * 1.2); R[i] = Math.tanh(R[i] * 1.2); pk = Math.max(pk, Math.abs(L[i]), Math.abs(R[i])); }
const g = .89 / pk, buf = Buffer.alloc(44 + N * 4);
buf.write('RIFF', 0); buf.writeUInt32LE(36 + N * 4, 4); buf.write('WAVEfmt ', 8); buf.writeUInt32LE(16, 16);
buf.writeUInt16LE(1, 20); buf.writeUInt16LE(2, 22); buf.writeUInt32LE(SR, 24); buf.writeUInt32LE(SR * 4, 28);
buf.writeUInt16LE(4, 32); buf.writeUInt16LE(16, 34); buf.write('data', 36); buf.writeUInt32LE(N * 4, 40);
for (let i = 0; i < N; i++) { buf.writeInt16LE(Math.round(L[i] * g * 32767), 44 + i * 4); buf.writeInt16LE(Math.round(R[i] * g * 32767), 46 + i * 4); }
writeFileSync(join(D, 'out/musica.wav'), buf); console.log('musica.wav lista');
