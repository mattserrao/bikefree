// A painted wall along the road: birds, leaves, hills, a sun and riders in flat bright paint, drawn here and belonging to nobody else. [km18 treatment, 24 Dec 2026]
// It is only the paint: a strip that follows the road's bend, 3 cm before a wall that already stands there ("roadWalls" with graffiti 0, or a house end). One picture, one draw a wall.
// { "ends": true } paints the bare walls at which an old street's rows of houses begin and end ("oldTown"): each its own picture, all in one draw. It also closes what those houses' shed roofs leave open to the sky at the sides.
//
//   "murals": [{ "fromM", "toM", "side": "left" | "right", "offM" (m from the road's middle to the wall's face), "heightM", "footM"? (bare wall under the paint), "seed"?, "words"?: ["CALI"], "paints"?: ["#…", six or more] }]
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';

// (no leaf green: the engine takes that for foliage and lays leaves on it)
export const PAINTS = ['#e29a22', '#c8412f', '#17777a', '#264f8a', '#ecd9ac', '#b5ad3a', '#d56f94', '#17233f'];
const TAU = Math.PI * 2, ROWS = 4, PANEL = 30;      // (a picture holds four panels of 30 m, one over the other)

/** Four grounds for walls that stand near each other: morning, evening, rain, noon        (the same places in the list: sky's edge, sun, hills, farther hills, sky, leaf, petal, ink) */
export const GROUNDS = [PAINTS, ['#c8412f', '#ecd9ac', '#5b2f63', '#8a3f5c', '#e88f4a', '#d8b23a', '#ecd9ac', '#2a1830'], ['#264f8a', '#e29a22', '#1c3f5e', '#17777a', '#9cc0c4', '#e29a22', '#c8412f', '#101f33'], ['#d56f94', '#e29a22', '#a8502c', '#c8412f', '#f0d8c4', '#17777a', '#264f8a', '#3a1d18']];

/** What stands on each metre of a wall, so that no two things of one kind meet: [{ kind, u 0–1, k size, flip, c }]        pure */
export function layout(lengthM, seed = 1, words = [], pad = 3, start = null) {
  const R = randomSequence(seed), out = [], kinds = ['bird', 'leaf', 'hummer', 'rider', 'leaf', 'bird', 'flower', 'leaf']; let m = pad, i = start ?? Math.floor(R() * 8), w = 0;
  while (m < lengthM - pad) { const word = words.length && i % 6 === 4 ? words[w++ % words.length] : null, kind = word ? 'word' : kinds[i % kinds.length], wide = kind === 'word' ? 2 + word.length * 1.25 : { bird: 5.2, leaf: 3.4, hummer: 4.2, rider: 4.6, flower: 3 }[kind]; if (m + wide > lengthM - pad / 3) break; out.push({ kind, word, m: m + wide / 2, wide, k: .88 + R() * .2, flip: R() < .5 ? -1 : 1, c: Math.floor(R() * 97) }); m += wide + .25 + R() * .7; i++; }
  return out;
}

function paint(g, W, H, lengthM, spec) {      // one long band, 1 unit = 1 m, y up from the paint's foot
  const P = spec.paints || PAINTS, R = randomSequence((spec.seed ?? 1) + 11), ink = P[7] || '#1d2b4a', col = (n) => P[((n % 7) + 7) % 7], shape = (f, c) => { g.beginPath(); f(); g.closePath(); g.fillStyle = c; g.fill(); }, ell = (x, y, a, b, r = 0) => g.ellipse(x, y, a, b, r, 0, TAU);
  // the ground of it: a warm sky, a sun every so often, two lines of hills
  g.fillStyle = P[4]; g.fillRect(0, 0, W, H); { const s = g.createLinearGradient(0, 0, 0, H); s.addColorStop(0, P[4]); s.addColorStop(.6, P[4]); s.addColorStop(1, P[0]); g.fillStyle = s; g.fillRect(0, 0, W, H); }
  for (let x = W < 12 ? [W * .72, W * .3, W * 2][spec.sun ?? 0] : 9; x < W; x += 34) { for (let i = 0; i < 18; i++) shape(() => { const a = i / 18 * TAU; g.moveTo(x, H * .5); g.arc(x, H * .5, H * 1.5, a, a + TAU / 40); }, P[0]); shape(() => ell(x, H * .5, H * .36, H * .36), P[1]); }
  for (const [y, a, c] of [[.50, .20, P[2]], [.30, .15, P[3]]]) shape(() => { g.moveTo(0, 0); for (let x = 0; x <= W; x += .25) g.lineTo(x, H * (y + a * (Math.sin(x * .31 + y * 40) * .6 + Math.sin(x * .83 + y * 9) * .4))); g.lineTo(W, 0); }, c);
  const D = {
    leaf(q, w) { for (let i = -3; i <= 3; i++) { const a = i * .33; g.save(); g.rotate(-a); const h = H * (.92 - Math.abs(i) * .07); shape(() => { g.moveTo(0, 0); g.quadraticCurveTo(-w * .17, h * .55, 0, h); g.quadraticCurveTo(w * .17, h * .55, 0, 0); }, i % 2 ? P[5] : '#2a6d74'); g.strokeStyle = P[4]; g.lineWidth = .035; g.beginPath(); g.moveTo(0, .1); g.lineTo(0, h * .9); g.stroke(); g.restore(); } },
    flower(q, w) { g.strokeStyle = '#2a6d74'; g.lineWidth = .12; g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(.3, H * .5, 0, H * .86); g.stroke(); for (let i = 0; i < 5; i++) { const s = i % 2 ? 1 : -1, y = H * (.30 + i * .13); shape(() => { g.moveTo(0, y); g.quadraticCurveTo(s * w * .22, y - .05, s * w * .36, y + H * .16); g.quadraticCurveTo(s * w * .12, y + H * .12, 0, y + H * .10); }, P[1]); shape(() => { g.moveTo(s * w * .22, y + H * .07); g.lineTo(s * w * .36, y + H * .16); g.lineTo(s * w * .18, y + H * .11); }, P[0]); } },
    bird(q, w) { const b = col(q.c), c = col(q.c + 3), y = H * .52; g.strokeStyle = ink; g.lineWidth = .1; g.beginPath(); g.moveTo(-w * .46, y - H * .27); g.lineTo(w * .46, y - H * .22); g.stroke(); shape(() => { g.moveTo(-w * .12, y - .1); g.lineTo(-w * .46, y - H * .34); g.lineTo(-w * .36, y - H * .40); g.lineTo(-w * .02, y - H * .22); }, c); shape(() => ell(0, y, w * .23, H * .25, .5), b); shape(() => ell(w * .19, y + H * .23, H * .16, H * .15), b); shape(() => ell(.02 * w, y - H * .06, w * .12, H * .15, .5), P[4]); shape(() => { g.moveTo(-w * .02, y + H * .15); g.quadraticCurveTo(-w * .28, y + H * .05, -w * .26, y - H * .22); g.quadraticCurveTo(-w * .02, y - H * .16, w * .06, y + H * .02); }, ink === b ? c : ink); shape(() => { g.moveTo(w * .235, y + H * .29); g.lineTo(w * .36, y + H * .20); g.lineTo(w * .235, y + H * .17); }, P[0]); shape(() => ell(w * .20, y + H * .26, .075, .075), '#ffffff'); shape(() => ell(w * .205, y + H * .26, .042, .042), ink); },
    hummer(q, w) { const y = H * .52; for (const [a, l, c] of [[2.3, .56, P[2]], [1.9, .5, '#7cc4b4'], [.95, .42, P[2]]]) { g.save(); g.translate(-w * .02, y + .08); g.rotate(a - Math.PI / 2); shape(() => ell(0, H * l * .5, H * .085, H * l * .5), c); g.restore(); } shape(() => ell(0, y, w * .17, H * .13, .62), P[5]); shape(() => { g.moveTo(-w * .10, y - H * .06); g.lineTo(-w * .32, y - H * .34); g.lineTo(-w * .22, y - H * .37); g.lineTo(-w * .03, y - H * .15); }, P[3]); shape(() => ell(w * .15, y + H * .16, H * .10, H * .09), P[5]); shape(() => ell(w * .15, y + H * .10, H * .075, H * .055), P[6]); g.strokeStyle = ink; g.lineWidth = .055; g.beginPath(); g.moveTo(w * .18, y + H * .17); g.lineTo(w * .43, y + H * .25); g.stroke(); shape(() => ell(w * .165, y + H * .185, .045, .045), '#ffffff'); },
    rider(q, w) { const r = H * .20, y = H * .06 + r, x = w * .26; g.strokeStyle = ink; g.lineWidth = .085; for (const s of [-x, x]) { g.beginPath(); g.arc(s, y, r, 0, TAU); g.stroke(); } g.lineCap = 'round'; const L = (c, lw, ...p) => { g.strokeStyle = c; g.lineWidth = lw; g.beginPath(); p.forEach(([a, b], i) => g[i ? 'lineTo' : 'moveTo'](a, b)); g.stroke(); }; L(P[1], .09, [-x, y], [-.1, y + .02], [x * .8, y + H * .24], [-x * .45, y + H * .25], [-x, y]); L(P[1], .09, [-.1, y + .02], [-x * .5, y + H * .31]); L(P[1], .09, [x, y], [x * .75, y + H * .33]); L('#8a5a3c', .17, [-x * .48, y + H * .35], [x * .12, y + H * .22], [-.06, y - .02]); L(P[0], .34, [-x * .45, y + H * .38], [x * .22, y + H * .54]); L('#8a5a3c', .13, [x * .22, y + H * .52], [x * .55, y + H * .40], [x * .82, y + H * .36]); shape(() => ell(x * .46, y + H * .64, H * .085, H * .09), '#8a5a3c'); shape(() => { g.arc(x * .44, y + H * .67, H * .10, -.15, Math.PI + .1); }, P[1]); g.lineCap = 'butt'; },
    word(q, w) { g.save(); g.scale(1, -1); g.font = `900 ${H * .74}px "Arial Black", Impact, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round'; const k = Math.min(1, w * .94 / g.measureText(q.word).width); g.scale(k, 1); g.lineWidth = .34; g.strokeStyle = ink; g.strokeText(q.word, 0, -H * .5); g.fillStyle = col(q.c); g.fillText(q.word, 0, -H * .5); g.restore(); },
  };
  for (const q of layout(lengthM, spec.seed, spec.words, spec.pad, spec.start)) { g.save(); g.translate(q.m, 0); g.scale(q.k * (q.kind === 'word' ? 1 : q.flip), q.k); D[q.kind](q, q.wide); g.restore(); }
  // weather: rain from the top, dust at the foot, a few patches gone
  for (let i = 0; i < lengthM * 1.6; i++) { const x = R() * W, l = H * (.15 + R() * .5); g.fillStyle = `rgba(60,52,44,${.04 + R() * .07})`; g.fillRect(x, H - l, .05 + R() * .16, l); } { const s = g.createLinearGradient(0, 0, 0, H * .3); s.addColorStop(0, 'rgba(96,80,62,.5)'); s.addColorStop(1, 'rgba(96,80,62,0)'); g.fillStyle = s; g.fillRect(0, 0, W, H * .3); }
  for (let i = 0; i < lengthM / 9; i++) { const x = R() * W, y = H * (R() < .6 ? .04 + R() * .1 : .3 + R() * .6), r = .12 + R() * .28; shape(() => { for (let a = 0; a < 9; a++) g.lineTo(x + Math.cos(a / 9 * TAU) * r * (.6 + R() * .7), y + Math.sin(a / 9 * TAU) * r * .6 * (.6 + R() * .7)); }, '#aaa59b'); }
}

/** The bare wall at one end of a town house, in its own metres: { z0, z1 (front to back), top } or null; sx −1 | 1: which end        pure */
export function endWall(P, w, sx) {
  let z0 = 1e9, z1 = -1e9; const V = []; for (let i = 0; i < P.length; i += 3) if (Math.abs(P[i] - sx * w / 2) < .14) { V.push([P[i + 1], P[i + 2]]); if (P[i + 1] < 2.6) { z0 = Math.min(z0, P[i + 2]); z1 = Math.max(z1, P[i + 2]); } } z0 = Math.max(0, z0); if (z1 - z0 < 3) return null;
  const top = (z) => V.reduce((m, [y, q]) => (Math.abs(q - z) < .5 ? Math.max(m, y) : m), 0); return { z0, z1, top: Math.min(top(z0), top(z1)) };
}
/** The ends of a plan's rows: a house with nobody within 3 m of that side, [{ h, sx }]        pure */
export function rowEnds(houses) {
  const out = []; for (const h of houses) for (const e of [0, 1]) { const s = e ? h.b : h.a; if (houses.some((q) => q !== h && q.sd === h.sd && (e ? q.a - s > -3 && q.a - s < 3 : s - q.b > -3 && s - q.b < 3))) continue; const c = Math.cos(h.rot), n = Math.sin(h.rot); out.push({ h, sx: (c * h.tx - n * h.tz) * (e ? 1 : -1) > 0 ? 1 : -1 }); } return out;
}

/** What a shed-roofed town house leaves open: its side walls end level, its roof climbs to the back. { z0, z1, wall, front, back (roof at z0 and z1), porch: { z, y } | null } or null        pure */
export function openSide(P, w) {
  const E = [], B = []; let wall = 0, z1 = -1e9, pz = 0, py = null; for (let i = 0; i < P.length; i += 3) { const d = Math.abs(P[i]) - w / 2, y = P[i + 1], z = P[i + 2]; if (d > .08 && d < .36 && y > 2.4) E.push([z, y]); if (Math.abs(d) < .08 && y < 2.6 && z > z1) z1 = z; if (y > -.6 && y < .2 && z < pz) { pz = z; } if (y > -.6 && y < -.2 && z < -.5) py = Math.min(py ?? 0, y); }
  if (E.length < 4 || z1 < 3) return null; for (let i = 0; i < P.length; i += 3) if (Math.abs(Math.abs(P[i]) - w / 2) < .08 && P[i + 2] > z1 - .3 && P[i + 1] > 2.4) B.push(P[i + 1]); if (!B.length) return null; wall = Math.min(...B);
  const za = Math.min(...E.map((e) => e[0])), zb = Math.max(...E.map((e) => e[0])), low = (z) => Math.min(...E.filter((e) => Math.abs(e[0] - z) < .3).map((e) => e[1])), a = low(za), b = low(zb); if (!(b - a > .6)) return null; const at = (z) => a + (b - a) * (z - za) / (zb - za); return { z0: 0, z1, wall, front: at(0), back: at(z1), porch: py == null ? null : { z: pz, y: py } };
}

export class Murals {
  /** The open wedges under the shed roofs of a street's houses, and the foot of the porches at its ends, in each house's own paint: one draw. */
  _gables(town, K) {
    const V = [], N = [], C = [], c = new THREE.Color(), seen = new Map(), ends = rowEnds(town);
    for (const h of town) {
      const a = K(h.asset); if (!a) continue; if (!seen.has(h.asset)) seen.set(h.asset, openSide(a.geos[0].attributes.position.array, a.w)); const o = seen.get(h.asset); if (!o) continue; c.set(h.paint || '#cfc6b4').multiplyScalar(.86);
      const cs = Math.cos(h.rot), sn = Math.sin(h.rot), at = (x, y, z) => { const lx = x * h.sx, lz = z * h.sz; return [h.x + lx * cs + lz * sn, h.y + y * h.sy, h.z - lx * sn + lz * cs]; }, tri = (p, q, r, nx, nz) => { for (const v of [p, q, r]) { V.push(...v); N.push(nx * cs + nz * sn, 0, -nx * sn + nz * cs); C.push(c.r, c.g, c.b); } }, both = (p, q, r, s, nx, nz) => { tri(p, q, r, nx, nz); tri(p, r, s, nx, nz); tri(p, r, q, nx, nz); tri(p, s, r, nx, nz); };
      const k = Math.max(0, Math.min(1, (o.wall - o.front) / (o.back - o.front))), zs = o.z0 + (o.z1 - o.z0) * k; for (const s of [-1, 1]) { const x = s * (a.w / 2 - .03); both(at(x, o.wall - .05, zs), at(x, o.wall - .05, o.z1), at(x, o.back, o.z1), at(x, Math.max(o.wall, o.front), zs), s, 0); } const w = a.w / 2 - .03; both(at(-w, o.wall - .05, o.z1 - .03), at(w, o.wall - .05, o.z1 - .03), at(w, o.back, o.z1 - .03), at(-w, o.back, o.z1 - .03), 0, 1);
      if (o.porch) for (const e of ends) if (e.h === h) { const x = e.sx * (a.w / 2 - .02); c.multiplyScalar(.8); both(at(x, -1.6, o.porch.z + .04), at(x, -1.6, .05), at(x, o.porch.y + .3, .05), at(x, o.porch.y + .3, o.porch.z + .04), e.sx, 0); }
    }
    if (!V.length) return; const g = new THREE.BufferGeometry(), mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .95 }); g.setAttribute('position', new THREE.Float32BufferAttribute(V, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.computeBoundingSphere(); const q = new THREE.Mesh(g, mat); q.name = 'House gables'; q.castShadow = q.receiveShadow = true; this.group.add(q); this.own.push(g, mat);
  }
  _ends(m, town, K, low) {
    const W = 8.5, H = 4.5, k = low ? 50 : 100, c = document.createElement('canvas'); c.width = c.height = low ? 1024 : 2048; const g = c.getContext('2d'), V = [], N = [], U = [], I = []; let n = 0; const cell = (i) => [i % 2 * (W * k + 8), (i >> 1) * (H * k + 8)];
    for (let i = 0; i < 8; i++) { const [x, y] = cell(i); g.save(); g.beginPath(); g.rect(x, y, W * k, H * k); g.clip(); g.translate(x, y + H * k); g.scale(k, -k); paint(g, W, H, W, { ...m, words: [], seed: (m.seed ?? 1) + i * 7, pad: .35, start: [0, 6, 3, 2, 5, 1, 0, 3][i], paints: m.paints || GROUNDS[i % 4], sun: i % 3 }); g.restore(); }
    for (const { h, sx } of rowEnds(town)) {
      const a = K(h.asset), e = a && endWall(a.geos[0].attributes.position.array, a.w, sx); if (!e) continue; const d = (e.z1 - e.z0) * h.sz - .7, top = Math.min(e.top * h.sy - .35, H + .25); if (d < 3 || top < 2) continue;
      const wide = Math.min(d, (top - .25) * W / H * 1.25), mid = (e.z0 + e.z1) / 2 * h.sz, [cx, cy] = cell(n % 8), f = Math.min(1, wide / W / ((top - .25) / H)), C = Math.cos(h.rot), S = Math.sin(h.rot), lx = sx * (a.w / 2 * h.sx + .05), b = V.length / 3;
      for (const [u, v] of [[0, 0], [0, 1], [1, 0], [1, 1]]) { const lz = mid + (u - .5) * wide * -sx, y = h.y + .25 + v * (top - .25); V.push(h.x + lx * C + lz * S, y, h.z - lx * S + lz * C); N.push(sx * C, 0, -sx * S); U.push((cx + (.5 + (u - .5) * f) * W * k) / c.width, 1 - (cy + (1 - v) * H * k) / c.height); } I.push(b, b + 2, b + 1, b + 1, b + 2, b + 3); n++;
    }
    if (!n) return; const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; const mat = new THREE.MeshStandardMaterial({ map: t, roughness: .9 }), o = new THREE.BufferGeometry(); o.setAttribute('position', new THREE.Float32BufferAttribute(V, 3)); o.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); o.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); o.setIndex(I); o.computeBoundingSphere(); const q = new THREE.Mesh(o, mat); q.name = `Painted house ends (${n})`; q.receiveShadow = true; this.group.add(q); this.own.push(o, mat, t);
  }
  constructor(parent, list, { frameAt, low = false, town = null, houseOf = null }) {
    this.group = new THREE.Group(); this.group.name = 'Painted walls'; parent.add(this.group); this.own = [];
    for (const m of list) {
      if (m.ends) { if (town?.length) { this._ends(m, town, houseOf, low); this._gables(town, houseOf); } continue; }
      const len = m.toM - m.fromM, foot = m.footM ?? .1, H = (m.heightM ?? 2.6) - foot, sd = m.side === 'left' ? -1 : 1, n = Math.ceil(len / PANEL), rows = Math.min(ROWS, n), pw = low ? 1024 : 2048, k = pw / PANEL, ph = Math.ceil(H * k), c = document.createElement('canvas'); c.width = pw; c.height = 1; while (c.height < ph * rows) c.height *= 2; const g = c.getContext('2d');
      for (let r = 0; r < rows; r++) { g.save(); g.beginPath(); g.rect(0, r * ph, pw, ph); g.clip(); g.translate(-r * pw, (r + 1) * ph); g.scale(k, -k); paint(g, rows * PANEL, H, Math.min(len, rows * PANEL), m); g.restore(); }
      const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; const mat = new THREE.MeshStandardMaterial({ map: t, roughness: .9 }), V = [], N = [], U = [], I = [], step = 1.5, at = (s) => { const f = frameAt(s), l = sd * (m.offM - .03); return [f.x - f.fz * l, f.y, f.z + f.fx * l, f.fz * sd, -f.fx * sd]; };
      // the picture reads from the viewer's left to his right on both sides of the road: along the ride on the left, against it on the right
      for (let p = 0; p < n; p++) { const a = p * PANEL, L = Math.min(PANEL, len - a), q = Math.max(1, Math.ceil(L / step)), r = p % rows; for (let i = 0; i <= q; i++) { const d = a + L * i / q, [x, y, z, nx, nz] = at(sd < 0 ? m.fromM + d : m.toM - d); for (const j of [0, 1]) { V.push(x, y - .1 + foot + j * H, z); N.push(nx, 0, nz); U.push(L * i / q / PANEL, 1 - ((r + 1 - j) * ph + (j ? .5 : -.5)) / c.height); } if (i) { const b = V.length / 3 - 4; I.push(b, b + 2, b + 1, b + 1, b + 2, b + 3); } } }
      const o = new THREE.BufferGeometry(); o.setAttribute('position', new THREE.Float32BufferAttribute(V, 3)); o.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); o.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); o.setIndex(I); o.computeBoundingSphere(); const q = new THREE.Mesh(o, mat); q.name = `Painted wall ${(m.fromM / 1000).toFixed(2)} km`; q.receiveShadow = true; this.group.add(q); this.own.push(o, mat, t);
    }
  }
  tick() {}
  dispose() { for (const o of this.own) o.dispose(); this.group.removeFromParent(); }
}
