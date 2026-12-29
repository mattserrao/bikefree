// The band of light along the finish straight's stand: a hundred metres of lamps on the wall under the first row, which carry the lap, your clock, how you stand against your best and the best
// itself, and run slowly the way you ride. The last lap and a call from the announcer take the whole of it. [velodrome, 28 Dec 2026]
//
//   BAND                    where it lies: metres round the ring (from, to), one round of its words, its height
//   bandWords(d)            the pieces it shows, from the app's board (js/app/velodrome-ui.js boardData().band)     pure: [[label, value, colour]]
//   band(tint)              → { mesh, draw(d), tick(dt), dispose() }
import * as THREE from '../../../vendor/three.js';
import { indoor } from '../../engine/indoor.js';
import { ringAt, RING, RING_M, standBase } from '../../velodrome/ring.js';
import { canvas, FONT } from './build.js';

export const BAND = { from: 17, to: 123, words: 26, lo: -.16, hi: .68, speed: .55 };
const GOOD = '#7cf08f', BAD = '#ff7a6a', PLAIN = '#ffffff', GOLD = '#ffcf3a';
export function bandWords(d = {}) {
  const b = d.band || {}, out = []; if (d.call) return [['', String(d.call).toUpperCase().slice(0, 30), d.accent || GOLD]];
  if (b.lap) out.push(['LAP', b.lap, b.last ? GOLD : PLAIN]); out.push(['', b.clock || d.big || '', '#ffb066']);
  if (b.pace) out.push(['ON PACE', b.pace, PLAIN]); if (b.gap) out.push(['GAP', b.gap, b.behind ? BAD : GOOD]);   // [hour record]
  if (b.target != null) out.push(['TARGET', `${b.target} W`, PLAIN]); if (b.gapS != null) out.push(['GAP', `${b.gapS > 0 ? '+' : '−'}${Math.abs(b.gapS).toFixed(1)}`, b.gapS > 0 ? BAD : GOOD]);
  if (b.best) out.push(['BEST', b.best, PLAIN]); return out;
}
export function band(tint = '#ffb066') {
  const W = 2048, H = 72, [cv, x] = canvas(W, H), tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.wrapS = THREE.RepeatWrapping; tex.anisotropy = 8;
  const P = [], N = [], U = [], I = [], q = {}, n = 70, d = RING.front - .36; for (let i = 0; i <= n; i++) { const m = BAND.from + (BAND.to - BAND.from) * i / n; ringAt(m / RING_M, d, q); const y = standBase(q.s); P.push(q.x, y + BAND.lo, q.z, q.x, y + BAND.hi, q.z); N.push(-q.nx, 0, -q.nz, -q.nx, 0, -q.nz); U.push(m, 0, m, 1); if (i < n) { const o = i * 2; I.push(o, o + 2, o + 1, o + 2, o + 3, o + 1); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); g.computeBoundingSphere();
  const u = { uBand: { value: tex }, uRun: { value: 0 }, uEdge: { value: new THREE.Color(tint) } };
  const mat = indoor(new THREE.MeshStandardMaterial({ roughness: .3, side: THREE.DoubleSide }), { key: 'band', uniforms: u, twoSided: true, vpars: 'varying vec2 vU;', vertex: 'vU = uv;', pars: 'varying vec2 vU; uniform sampler2D uBand; uniform float uRun; uniform vec3 uEdge;',
    surface: /* glsl */`{ float hi = ${(BAND.hi - BAND.lo).toFixed(2)}, y = vU.y * hi; vec2 t = vec2((vU.x - uRun) / ${BAND.words.toFixed(1)}, clamp((vU.y - .07) / .86, 0., 1.)); vec3 c = textureGrad(uBand, t, vec2(dFdx(vU.x) / ${BAND.words.toFixed(1)}, dFdx(vU.y)), vec2(dFdy(vU.x) / ${BAND.words.toFixed(1)}, dFdy(vU.y))).rgb;
      vec2 q = vec2(vU.x, y) / .022, f = fract(q) - .5; float w = max(fwidth(q.x), fwidth(q.y)); c *= mix(1., 1.45 * smoothstep(.60, .22, length(f)), smoothstep(.6, .2, w));
      float fy = fwidth(vU.y) + 1e-4, e = clamp((.045 - min(vU.y, 1. - vU.y)) / fy + .5, 0., 1.); alb = vec3(.015); glow = mix(c * 1.35, mix(uEdge, vec3(1., .72, .25), uGala) * 1.5, e) * mix(.75, 1., uHouse); rough = .25; }` });
  const mesh = new THREE.Mesh(g, mat); mesh.name = 'velodrome-band'; mesh.matrixAutoUpdate = false; let was = '';
  return { mesh, tick(dt) { u.uRun.value = (u.uRun.value + dt * BAND.speed) % BAND.words; },
    draw(d) {
      const L = bandWords(d), key = JSON.stringify(L); if (key === was) return; was = key; const whole = L.length === 1 && !!d.call; x.fillStyle = whole ? L[0][2] : '#05070c'; x.fillRect(0, 0, W, H); x.textBaseline = 'middle';
      if (whole) { x.fillStyle = '#05070b'; x.textAlign = 'center'; x.font = `900 60px ${FONT}`; const w = x.measureText(L[0][1]).width, k = Math.max(1, Math.min(3, Math.floor(W / (w + 120)))); for (let i = 0; i < k; i++) x.fillText(L[0][1], W * (i + .5) / k, H / 2 + 3); }
      else { const box = W / L.length; x.textAlign = 'left'; L.forEach(([a, b, c], i) => { x.font = `700 30px ${FONT}`; const wa = a ? x.measureText(a).width + 16 : 0; x.font = `900 62px ${FONT}`; const wb = x.measureText(b).width, x0 = box * i + (box - wa - wb) / 2; x.fillStyle = c; x.fillText(b, x0 + wa, H / 2 + 3); if (a) { x.font = `700 30px ${FONT}`; x.fillStyle = '#93a0b4'; x.fillText(a, x0, H / 2 + 3); } x.fillStyle = tint; x.fillRect(box * i - 3, 16, 6, H - 32); }); }
      tex.needsUpdate = true;
    }, dispose() { g.dispose(); mat.dispose(); tex.dispose(); } };
}
