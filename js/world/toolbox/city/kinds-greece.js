// Greek building styles for a city drawn from the map: Athens's blocks of flats with a balcony along every floor and canvas tents let down over them, their top floors stepped back; low suburbs, white seaside houses,
// painted neoclassical fronts, marble embassies, glass offices; the boards in Greek. [athens treatment, 24 Dec 2026]
//
//   "cityBlocks": { "boards": "gr", "zones": [{ fromM, toM, side?, "kind": "gr-flats" | "gr-avenue" | "gr-suburb" | "gr-coast" | "gr-neo" | "gr-marble" | "gr-office" }] }      minM, maxM as for every kind
//                 "leave": { "underM2": 260, "outside": [[from, to], …] }      a mixed route: beyond these stretches of city a map house smaller than this is not a block of flats: it is left to "homes" (leaveSmall)
//
// The walls are drawn by city-blocks.js (its types: 1 curtain wall, 2 punched stone, 3 ribbon windows, 4 stone fins, 6 flats with balconies, 9.x tall windows with shutters). Here are the numbers, the words, and what stands out from the flats:
// tents, rails, the set-back floors (greekFront, greekRoof). A route that names none of them is not touched. No words here are a real shop's.
import * as THREE from '../../../../vendor/three.js';
const h01 = (a, b = 0) => { const s = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return s - Math.floor(s); };
const WHITE = ['#f0eadd', '#e8dfcf', '#f4f0e8', '#ded4c2', '#eae1d2', '#d9d0c1', '#ecdcc2', '#e4d2b4', '#efe6d4'], WARM = ['#e8cfa6', '#dcb98c', '#e6c7b0', '#d8a98a', '#ecd9b4'], MARBLE = ['#ebe6da', '#e2dccd', '#f1ede3', '#d8d1c1'], GLASS = ['#6b8290', '#7f959f', '#55697a', '#8b9ea6'];
const GR = { lit: .28, warm: .85, blades: 0, cornice: 0, awn: 0, run: [], flat: 1, trim: '#7a7266' };
export const GREECE = {
  'gr-flats': { ...GR, mix: [[6, .88], [2, .06], [3, .06]], walls: [...WHITE, ...WHITE, ...WARM], minM: 15.5, maxM: 22, fh: 3.05, shop: .92, tents: .62, retire: 1 },
  'gr-avenue': { ...GR, mix: [[6, .56], [3, .16], [1, .16], [4, .12]], walls: [...WHITE, ...WHITE, ...MARBLE], minM: 19, maxM: 28, fh: 3.15, shop: .95, tents: .5, retire: 1 },
  'gr-suburb': { ...GR, mix: [[6, .92], [2, .08]], walls: [...WHITE, ...WHITE, ...WARM], minM: 9.6, maxM: 14, fh: 3.05, shop: .3, tents: .5, retire: 1 },
  'gr-coast': { ...GR, mix: [[6, .7], [9.1, .3]], walls: ['#f5f2ea', '#efe9dc', '#f7f4ee', '#e9dcc4', '#dfe6ea'], minM: 7, maxM: 12.5, fh: 3.05, shop: .7, tents: .7, tint: 1, trim: '#2f6a9e', cornice: .25 },
  'gr-neo': { ...GR, mix: [[9.1, .7], [9, .3]], walls: ['#e6c48a', '#d9a27a', '#eadcb8', '#dcb676', '#cf8f6e', '#efe4c8', '#d8c7a2'], minM: 9.5, maxM: 15, fh: 3.9, shop: .16, cornice: 1, foot: '#d8cfbd', trim: '#3f5f4e', tiles: ['#b06a4a', '#a45f42', '#bb7655'] },
  'gr-marble': { ...GR, mix: [[2, .5], [4, .3], [3, .2]], walls: MARBLE, minM: 16, maxM: 25, fh: 3.7, shop: .2, cornice: .8, foot: '#d9d2c2' },
  'gr-office': { ...GR, mix: [[1, .56], [3, .24], [4, .2]], walls: [...GLASS, ...GLASS, ...MARBLE], minM: 20, maxM: 36, fh: 3.7, shop: .55, lit: .42, warm: .6 },
};
/** what each kind sells: rooms of the city's one sheet */
export const GREECE_SHOPS = { 'gr-flats': [5, 4, 11, 9, 0, 7, 8], 'gr-avenue': [5, 0, 4, 8, 9, 11, 7, 10, 1], 'gr-suburb': [5, 4, 9, 11], 'gr-coast': [5, 7, 11, 4], 'gr-neo': [5, 0, 8], 'gr-marble': [10, 12], 'gr-office': [10, 12, 5, 8] };
const NAME = ['ΑΥΡΑ', 'ΗΛΙΟΣ', 'ΤΟ ΣΤΕΚΙ', 'ΑΛΚΥΩΝ', 'Η ΓΩΝΙΑ', 'ΔΑΦΝΗ', 'ΟΡΙΖΩΝ', 'ΜΕΛΙΣΣΑ', 'Ο ΦΑΡΟΣ', 'ΝΕΦΕΛΗ', 'Η ΕΛΙΑ', 'ΚΥΚΛΟΣ', 'ΑΝΕΜΟΣ', 'Ο ΚΗΠΟΣ', 'ΑΣΤΡΟ', 'ΤΟ ΡΟΔΙ', 'ΙΡΙΣ', 'ΠΕΤΡΑ', 'ΧΕΛΙΔΟΝΙ', 'Η ΑΥΛΗ', 'ΘΥΜΑΡΙ', 'ΚΑΝΕΛΑ', 'ΜΑΪΣΤΡΟΣ', 'ΛΕΥΚΗ'];
const TRADE = [['ΜΟΔΑ', 'ΡΟΥΧΑ'], ['ΚΟΣΜΗΜΑΤΑ', 'ΡΟΛΟΓΙΑ'], ['ΠΑΝΤΟΠΩΛΕΙΟ', 'ΤΡΟΦΙΜΑ'], ['ΨΗΣΤΑΡΙΑ', 'ΤΑΒΕΡΝΑ'], ['ΒΙΒΛΙΑ', 'ΧΑΡΤΙΚΑ'], ['ΚΑΦΕ', 'ΚΑΦΕΝΕΙΟ'], ['ΚΟΜΜΩΤΗΡΙΟ', 'ΚΟΥΡΕΙΟ'], ['ΦΟΥΡΝΟΣ', 'ΓΛΥΚΑ'], ['ΠΑΠΟΥΤΣΙΑ', 'ΔΕΡΜΑ'], ['ΦΑΡΜΑΚΕΙΟ', 'ΥΓΕΙΑ'], ['ΓΡΑΦΕΙΑ', 'ΜΕΓΑΡΟ'], ['ΑΝΘΗ', 'ΦΥΤΑ'], ['ΧΡΩΜΑΤΑ', 'ΣΙΔΕΡΙΚΑ']];
const TALL = ['ΚΑΦΕ', 'ΨΩΜΙ', 'ΓΛΥΚΑ', 'ΑΝΘΗ', 'ΒΙΒΛΙΑ', 'ΡΟΥΧΑ', 'ΨΑΡΙ', 'ΚΡΑΣΙ', 'ΦΡΟΥΤΑ', 'ΜΕΛΙ', 'ΛΑΔΙ', 'ΜΟΔΑ'];
/** a wide board: its trade first, then its name; board i is for room i % 13, eight of each        pure */
export const wideGr = (i) => `${TRADE[i % 13][Math.floor(i / 13) % 2]} ${NAME[(i * 11 + Math.floor(i / 13) * 5) % 24]}`;
/** an upright one, a letter to a line        pure */
export const uprightGr = (i) => TALL[(i * 7) % 12];
/** The city's sheet of signs written over in Greek (city-blocks.js signSheet: 96 upright ones in rows of 32, 104 wide in rows of 8). */
export function greekSheet(x, look, nu, nw) {
  const F = '"Noto Sans","Helvetica Neue",Arial,sans-serif', S = '"Noto Serif",Georgia,serif';
  for (let i = 0; i < nu; i++) { const X = (i % 32) * 64, Y = Math.floor(i / 32) * 320, [bg, fg] = look[(i * 5 + Math.floor(i / 12)) % 12], t = [...uprightGr(i)], n = t.length, st = Math.min(58, 252 / n); x.fillStyle = bg; x.fillRect(X, Y, 64, 320); x.fillStyle = fg; x.font = `700 ${Math.min(46, st * .86)}px ${i % 3 ? F : S}`; t.forEach((ch, j) => x.fillText(ch, X + 32, Y + 166 + (j - (n - 1) / 2) * st)); }
  for (let i = 0; i < nw; i++) { const X = (i % 8) * 256, Y = 960 + Math.floor(i / 8) * 64, [bg, fg] = look[(i * 7 + 2) % 12], t = wideGr(i); x.fillStyle = bg; x.fillRect(X, Y, 256, 64); x.fillStyle = fg; let z = 36; do x.font = `700 ${z}px ${i % 4 === 1 ? S : F}`; while (x.measureText(t).width > 226 && (z -= 2)); x.fillText(t, X + 128, Y + 34); }
}

/** "leave": a mixed route's houses in two lots: those the city draws, and those left to the region's own homes: [city, left]        pure (sAt: how far along the ride a place lies) */
export function leaveSmall(buildings, leave, sAt) {
  const city = [], left = [], area = (p) => { let a = 0; for (let i = 0; i < p.length; i++) { const [x, z] = p[i], [u, w] = p[(i + 1) % p.length]; a += x * w - u * z; } return Math.abs(a) / 2; };
  for (const b of buildings) { const s = b.s ?? sAt(b.x, b.z); (!(leave.outside || []).some(([a, e]) => s >= a && s < e) && area(b.pts) < (leave.underM2 ?? 260) ? left : city).push(b); }
  return [city, left];
}

const TENT = ['#2f6a4c', '#d9c49a', '#c8702f', '#3f6f96', '#e6dcc4', '#8f3a30', '#6f8a5a', '#d8b05a'], POT = ['#b5654a', '#a85a40', '#c07858'], LEAF = ['#5a7a3a', '#4c6a34', '#7a8f4a', '#b0457a'];
/** What stands out from a front of flats: on each floor some bays with their tent let down, a pot or two on the rail, now and then a cooler on the wall; over the shops a canopy. S: city-blocks.js Skin; w: the wall. */
export function greekFront(S, b, w, { y, gh, fh, floors, n, bw, shop, low }) {
  if (w.L < 3.4 || low && b.near > 30) return; const { K } = b, ux = (w.u - w.x) / w.L, uz = (w.w - w.z) / w.L, P = (u, o) => [w.x + ux * u + w.nx * o, w.z + uz * u + w.nz * o], hue = new THREE.Color(K.tint ? TENT[[3, 4, 1][Math.floor(h01(b.x, 17) * 3)]] : TENT[Math.floor(h01(b.x, 17) * TENT.length)]), D = 1.15;
  const flap = (u0, u1, y0, y1, o0, o1, c) => { const A = P(u0, o0), B = P(u1, o0), C = P(u1, o1), E = P(u0, o1); S.slope(C, E, A, B, y0, y1, c); S.wall(E[0], E[1], C[0], C[1], y0 - .26, y0, y0, c, c, [0, 0, 1, 1], [0, 0, 0, 0]); };
  if (b.type === 6) for (let f = 0; f < floors; f++) {
    const y0 = y + gh + f * fh, down = h01(b.z + f, 23) * .5 + K.tents * .75;
    for (let i = 0; i < n; i++) { const r = h01(w.x + i * 3.1, w.z + f * 7.7), u0 = i * bw + .3, u1 = Math.min(w.L - .25, (i + 1) * bw - .3); if (u1 - u0 < 1.6) continue;
      if (r < down * .72) flap(u0, u1, y0 + fh * (r < .16 ? .42 : .60), y0 + fh - .16, .1, D + .22, hue);
      if (b.near < 34 && r > .5 && r < .78) { const u = u0 + (u1 - u0) * h01(r, 3), o = D - .02; S.out({ ...w, x: P(0, o)[0], z: P(0, o)[1], u: P(w.L, o)[0], w: P(w.L, o)[1] }, u - .12, u + .12, y0 + 1.0, y0 + 1.17, .18, new THREE.Color(POT[i % 3])); S.out({ ...w, x: P(0, o - .12)[0], z: P(0, o - .12)[1], u: P(w.L, o - .12)[0], w: P(w.L, o - .12)[1] }, u - .19, u + .19, y0 + 1.16, y0 + 1.36, .28, new THREE.Color(LEAF[(i + f) % 4])); }
    }
  }
  if (shop && w.front && b.near < 46) for (let i = 0; i < n; i += 2) { if (h01(w.x + i, w.z) > .58) continue; const u0 = i * bw + .2, u1 = Math.min(w.L - .1, (i + 2) * bw - .2); if (u1 - u0 < 2) continue; const g = w.steps?.find((q) => u0 < q.u1) || { y, gh }; flap(u0, u1, g.y + g.gh - 1.75, g.y + g.gh - 1.05, .06, 1.7, new THREE.Color(TENT[Math.floor(h01(w.z + i, 5) * TENT.length)])); }
}
/** The two top floors stand back behind a terrace, each a little more; a heater's tank and its panel on the roof, an aerial.  inset, tidy: city-blocks.js; yT: the roof */
export function greekRoof(S, b, yT, { inset, box, c, t, fh, lit, warm, low }) {
  if (b.kind === 'small' || b.near > 170) return yT; let p = b.pts, y = yT; const K = b.K;
  if (K.retire && b.type === 6 && b.A > 175) for (let k = 0; k < (b.H > 14 ? 2 : 1); k++) { const q = inset(p, k ? 2.0 : 2.3); if (!q) break;
    q.forEach((a, i) => { const e = q[(i + 1) % q.length], L = Math.hypot(e[0] - a[0], e[1] - a[1]), n = Math.max(1, Math.round(L / 3.6)); S.wall(a[0], a[1], e[0], e[1], y, y + fh, y, c, t, [2, b.sd, fh, L / n], [0, lit, warm, 0]); });
    const r = inset(p, k ? 1.0 : 1.2) || q; S.prism(r, y + fh - .14, y + fh + .06, c, true, true); p = q; y += fh; }
  if (low || b.near > 90) return y; const o = box(p); if (!o) return y; const T = (u, v, w, d, h, col, up = 0) => { const x = o.x + o.ux * u - o.uz * v, z = o.z + o.uz * u + o.ux * v; S.prism([[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([i, j]) => [x + o.ux * i * w / 2 - o.uz * j * d / 2, z + o.uz * i * w / 2 + o.ux * j * d / 2]), y + up, y + up + h, new THREE.Color(col)); };
  T(o.w * .22, o.d * .1, Math.min(3.4, o.w * .3), Math.min(3, o.d * .3), 2.5, '#e2dacb'); for (let i = 0; i < 3; i++) { const u = (h01(b.x, 40 + i) - .5) * o.w * .7, v = (h01(b.z, 40 + i) - .5) * o.d * .6; T(u, v, 1.5, .5, .5, '#e9e9e6', .9); T(u, v + .55, 1.5, .9, .5, '#2f4a66', .3); }
  return y;
}
