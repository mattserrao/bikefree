// A gravel river in many channels, laid out from a line down its floor: which ground is gravel, where the channels weave, where willow bars stand. [denali treatment, 24 Dec 2026]
//
//   scene "braids": [{ "name", "path": [[lat, lon, m of bed to the left, m to the right], …] downstream, "channels": 8, "seed": 5, "flow": 1 (how wide its channels are), "pools": [[lat, lon, radius m], …] }]      at most five; the floor is levelled in the ground beforehand (tools/denali/ground.py for one)
//   const B = planBraids(list, toLocal)      { data: RGBA bytes, w, h, boxes: [[x0, z0, width m, depth m], …], uv: [[u0, v0, du, dv], …], at(x, z) → gravel 0–1, water(x, z) → m from the nearest bank (+ in the water) }
//   r: metres into the gravel (128 its edge, 40 m the whole range); g: metres into the water (128 the bank, 24 m the range); b: streaks along the flow; a: the way it flows (0–255 round the compass from +x towards +z)
// Pure: the engine draws it in the ground itself (js/engine/braid.js), other worlds as a sheet over it (braid-sheet.js).
import { randomSequence } from '../core/random.js';

export const CELL = 4, MOST = 5, GRAVEL_M = 40, WATER_M = 24;
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));

/** The line's points every `step` metres on a soft curve: [{ x, z, l, r, s, nx, nz }], n to the right of the flow        pure */
export function braidLine(P, step = 8) {
  const V = P.map((q) => [q.x, q.z, q.l, q.r]), out = [];
  for (let i = 0; i < V.length - 1; i++) { const a = V[Math.max(0, i - 1)], b = V[i], c = V[i + 1], d = V[Math.min(V.length - 1, i + 2)], n = Math.max(1, Math.round(Math.hypot(c[0] - b[0], c[1] - b[1]) / step)); for (let k = 0; k < n; k++) { const t = k / n; out.push(b.map((_, j) => .5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3))); } }
  out.push(V.at(-1)); let s = 0; return out.map((q, i) => { const a = out[Math.max(0, i - 1)], b = out[Math.min(out.length - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; if (i) s += Math.hypot(q[0] - a[0], q[1] - a[1]); return { x: q[0], z: q[1], l: q[2], r: q[3], s, nx: -(b[1] - a[1]) / l, nz: (b[0] - a[0]) / l }; });
}
/** A river's channels: for s metres down it and a bed from −l to r, [[middle, half width], …]; the first carries the most and never runs dry        pure */
export function braidChannels(n, seed) {
  const R = randomSequence(seed * 7919 + 13), C = Array.from({ length: n }, (_, k) => ({ at: n > 1 ? (k + .5) / n * 2 - 1 : 0, a: [.30 + .16 * R(), .16 + .12 * R(), .05 + .04 * R()], L: [150 + 130 * R(), 62 + 40 * R(), 21 + 9 * R()], p: [R() * 6.28, R() * 6.28, R() * 6.28], w: 4.5 + 6 * R(), wl: 70 + 90 * R(), wp: R() * 6.28 })); C.sort((a, b) => b.w - a.w); C[0].w = 13; if (C[1]) C[1].w = 9.5;
  return (s, l, r) => C.map((c, k) => { const u = clamp(c.at * .72 + c.a[0] * Math.sin(s / c.L[0] + c.p[0]) + c.a[1] * Math.sin(s / c.L[1] + c.p[1]) + c.a[2] * Math.sin(s / c.L[2] + c.p[2]), -.93, .93), tight = clamp((l + r) / 260, .35, 1), v = Math.sin(s / c.wl + c.wp) * .6 + Math.sin(s / c.wl * 2.7 + c.wp * 2) * .4; return [u < 0 ? u * l : u * r, c.w * tight ** .5 * (k < 2 ? .85 + .3 * v : .25 + .95 * v) - (k > 1 && tight < .6 ? 9 : 0)]; });
}
function noise2(seed) { const R = randomSequence(seed), T = Float32Array.from({ length: 4096 }, () => R()), at = (i, j) => T[((i & 63) << 6) | (j & 63)]; return (x, y) => { const i = Math.floor(x), j = Math.floor(y), a = x - i, b = y - j, u = a * a * (3 - 2 * a), v = b * b * (3 - 2 * b); return (at(i, j) * (1 - u) + at(i + 1, j) * u) * (1 - v) + (at(i, j + 1) * (1 - u) + at(i + 1, j + 1) * u) * v; }; }

function layOne(q, toLocal, cell) {
  const L = braidLine(q.path.map(([la, lo, l, r]) => ({ ...toLocal(la, lo), l, r }))), pad = 30; let x0 = 1e9, z0 = 1e9, x1 = -1e9, z1 = -1e9; for (const p of L) { const m = Math.max(p.l, p.r) + pad; x0 = Math.min(x0, p.x - m); x1 = Math.max(x1, p.x + m); z0 = Math.min(z0, p.z - m); z1 = Math.max(z1, p.z + m); }
  const w = Math.ceil((x1 - x0) / cell), h = Math.ceil((z1 - z0) / cell), D = new Uint8Array(w * h * 4), ch = braidChannels(q.channels || 8, q.seed || 1), N = noise2((q.seed || 1) + 91), C = L.map((p) => ch(p.s, p.l, p.r).map(([a, b]) => [a, b * (q.flow ?? 1)])), last = L.length - 1, widest = Math.max(...L.map((p) => Math.max(p.l, p.r))) + pad;
  // (which of the line's points is nearest: worked out for tiles first, then among its neighbours for each cell)
  const T = 12, tw = Math.ceil(w / T), th = Math.ceil(h / T), near = new Int32Array(tw * th).fill(-1); for (let j = 0; j < th; j++) for (let i = 0; i < tw; i++) { const x = x0 + (i + .5) * T * cell, z = z0 + (j + .5) * T * cell; let best = 1e18, b = 0; for (let m = 0; m <= last; m += 2) { const d = (L[m].x - x) ** 2 + (L[m].z - z) ** 2; if (d < best) { best = d; b = m; } } if (best < (widest + T * cell) ** 2) near[j * tw + i] = b; }
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
    const k = near[Math.floor(j / T) * tw + Math.floor(i / T)]; if (k < 0) continue; const x = x0 + (i + .5) * cell, z = z0 + (j + .5) * cell, o = (j * w + i) * 4; let best = 1e18, b = k; for (let m = Math.max(0, k - 16); m <= Math.min(last, k + 16); m++) { const d = (L[m].x - x) ** 2 + (L[m].z - z) ** 2; if (d < best) { best = d; b = m; } }
    if (best > widest * widest) continue; const p = L[b], dx = x - p.x, dz = z - p.z, t = dx * p.nx + dz * p.nz, along = dx * p.nz - dz * p.nx, s = p.s + along; if (((b === 0 && along < 0) || (b === last && along > 0)) && Math.abs(along) > 24) continue;
    const W = t < 0 ? p.l : p.r, e = Math.min(W - Math.abs(t), Math.min(s, L[last].s - s) * .35) + (N(x / 46, z / 46) - .5) * 26 + (N(x / 13, z / 13) - .5) * 9; let wet = -99; const f = clamp(along / 8, -1, 1), o2 = C[clamp(b + (f > 0 ? 1 : -1), 0, last)], C1 = C[b];
    for (let c = 0; c < C1.length; c++) { const g = Math.abs(f), m = C1[c][0] + (o2[c][0] - C1[c][0]) * g, hw = C1[c][1] + (o2[c][1] - C1[c][1]) * g, sl = (o2[c][0] - C1[c][0]) / 8; wet = Math.max(wet, hw - Math.abs(t - m) / Math.sqrt(1 + sl * sl)); }
    wet += (N(x / 7, z / 7) - .5) * 2.4; wet = Math.min(wet, e - 5 * Math.min(1, q.flow ?? 1)); const bar = N(s / 130 + 7, t / 34 + 3) * .7 + N(x / 21, z / 21) * .3, isle = Math.min(1, Math.max(0, (e - 24) / 30)) * Math.min(1, Math.max(0, (-wet - 7) / 8)) * Math.max(0, bar - .60) * 260;
    D[o] = clamp(128 + Math.min(e, 20 - isle) / GRAVEL_M * 255, 0, 255); D[o + 1] = clamp(128 + wet / WATER_M * 255, 0, 255); D[o + 2] = clamp((N(s / 38, t / 5.5) * .6 + N(s / 11 + 20, t / 2.2) * .4) * 255, 0, 255); D[o + 3] = Math.round((Math.atan2(-p.nx, p.nz) / (Math.PI * 2) + 1) % 1 * 255);
  }
  for (const [la, lo, r] of q.pools || []) { const p = toLocal(la, lo), n = Math.ceil((r * 1.7 + 6) / cell), ci = Math.floor((p.x - x0) / cell), cj = Math.floor((p.z - z0) / cell);      // (a still pond with a muddy rim, near the river: anywhere inside its box)
    for (let j = cj - n; j <= cj + n; j++) for (let i = ci - n; i <= ci + n; i++) { if (i < 0 || j < 0 || i >= w || j >= h) continue; const x = x0 + (i + .5) * cell - p.x, z = z0 + (j + .5) * cell - p.z, a = Math.atan2(z, x), e = r * (1 + .22 * Math.sin(a * 2 + 1) + .13 * Math.sin(a * 3 + 2.2) + .07 * Math.sin(a * 5)) - Math.hypot(x, z), o = (j * w + i) * 4; if (e < -9) continue; D[o] = Math.max(D[o], clamp(128 + (e + 2.5) / GRAVEL_M * 255, 0, 255)); D[o + 1] = Math.max(D[o + 1], clamp(128 + e / WATER_M * 255, 0, 255)); D[o + 2] = 40; D[o + 3] = 0; } }
  return { D, w, h, x0, z0, L };
}
export function planBraids(list, toLocal, cell = CELL) {
  const A = (list || []).slice(0, MOST).map((q) => layOne(q, toLocal, cell)); if (!A.length) return null; // (side by side on shelves, no picture side over 4096)
  const wide = Math.max(1400, ...A.map((q) => q.w)); let x = 0, y = 0, tall = 0, w = 0; for (const q of [...A].sort((a, b) => b.h - a.h)) { if (x + q.w > wide) { x = 0; y += tall; tall = 0; } q.ox = x; q.oy = y; x += q.w; w = Math.max(w, x); tall = Math.max(tall, q.h); } const h = y + tall, data = new Uint8Array(w * h * 4), boxes = [], uv = [];
  for (const q of A) { for (let j = 0; j < q.h; j++) data.set(q.D.subarray(j * q.w * 4, (j + 1) * q.w * 4), ((q.oy + j) * w + q.ox) * 4); boxes.push([q.x0, q.z0, q.w * cell, q.h * cell]); uv.push([q.ox / w, q.oy / h, q.w / w, q.h / h]); }
  const read = (x, z, c) => { for (const q of A) { const i = Math.floor((x - q.x0) / cell), j = Math.floor((z - q.z0) / cell); if (i >= 0 && j >= 0 && i < q.w && j < q.h) { const v = q.D[(j * q.w + i) * 4 + c]; if (v || c) return v; } } return 0; };
  return { data, w, h, cell, boxes, uv, lines: A.map((q) => q.L), at: (x, z) => clamp((read(x, z, 0) - 122) / 12, 0, 1), water: (x, z) => (read(x, z, 1) - 128) * WATER_M / 255 };
}
/** Round clearings that cover the gravel, for the woods: [{ x, z, r }]        pure */
export function braidClearings(plan) { const out = []; for (const L of plan?.lines || []) for (let i = 0; i < L.length; i += 4) { const p = L[i]; for (let t = Math.min(0, -p.l + 12); t <= Math.max(0, p.r - 6); t += 34) out.push({ x: p.x + p.nx * t, z: p.z + p.nz * t, r: Math.min(25, p.l + 5) }); } return out; }
