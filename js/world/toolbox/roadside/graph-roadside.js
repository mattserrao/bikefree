// Toolbox: a road-graph map's roadside signs, from its graph and a few lines of data ([maps port, 11 Dec] the Long Valley
// roadside — climb signs with the next stretch's gradient, village entry signs — made generic for the other maps; review
// /tmp/mapreview: CNY/SKAN "no sign that you are entering the village", PGH's trails "no mile markers").
//
//   profile.roadside = {
//     "climbs":     { "units": "mi", "everyM": 804.67, "minGainM": 45, "minGrade": 4.5, "minLenM": 700, "max": 40 },
//                   the graph's named roads chained end to end, their sustained climbs found (both ways), and a sign every
//                   everyM up each one counting down to the top: the climb's name, the distance to the top, the next
//                   stretch's gradient, the elevation (US style: a white board with a green head, on a post)
//     "villages":   [{ "name": "Skaneateles", "lat": 42.948, "lon": -76.429, "r": 1100, "inc": "1833" }, …]
//                   an incorporated village's green New York sign ("VILLAGE OF …", "INC. …") where each main road crosses
//                   into the circle, on the right, facing the traffic coming in; a hamlet ("hamlet": true) just its name
//     "trailMiles": { "match": "Trail", "everyM": 804.67 }   numbered posts every half mile along each named trail
//   }
//
// Pure planning (planClimbs, planVillageSigns, planTrailMiles: edges with x, z, ele — testable) and one builder
// (buildGraphRoadside) that draws the posts and boards per 400 m cell, shown within ~700 m (host.distanceLods).
import * as THREE from '../../../../vendor/three.js';
import { MeshBuilder } from '../core/mesh-builder.js';

const STEP = 10;   // (the graph's samples: every 10 m)
const MAIN = new Set(['primary', 'secondary', 'tertiary']);
const ROADS = new Set(['primary', 'secondary', 'tertiary', 'residential']);

/** Named ways joined end to end into chains: [{ name, kind, pts: [{ x, z, y }] }] (samples every ~10 m). */
export function chainEdges(edges, keep = (e) => ROADS.has(e.kind)) {
  const byName = new Map();
  for (const e of edges) { if (!e.name || !keep(e) || /^(Unnamed road|Street|Trail|Alley|Bridle Path|Plaza)$/.test(e.name)) continue; (byName.get(e.name) || byName.set(e.name, []).get(e.name)).push(e); }
  const out = [];
  for (const [name, list] of byName) {
    const at = new Map();   // node → [edge, …]
    for (const e of list) for (const n of [e.from, e.to]) (at.get(n) || at.set(n, []).get(n)).push(e);
    const used = new Set();
    const pts = (e, fwd) => { const o = []; for (let k = 0; k <= e.n; k++) { const i = fwd ? k : e.n - k; o.push({ x: e.x[i], z: e.z[i], y: e.ele[i] }); } return o; };
    // start at a chain's end (a node with one edge of the name), else anywhere
    const starts = [...at.entries()].filter(([, a]) => a.length === 1).map(([n]) => n).concat([...at.keys()]);
    for (const n0 of starts) {
      let node = n0, cur = null;
      const P = [];
      for (;;) {
        const nexts = (at.get(node) || []).filter((e) => !used.has(e));
        if (!nexts.length) break;
        // the way straight on (the smallest turn)
        let best = nexts[0];
        if (cur && nexts.length > 1 && P.length > 1) {
          const a = P[P.length - 2], b = P[P.length - 1], tx = b.x - a.x, tz = b.z - a.z;
          let bd = -Infinity;
          for (const e of nexts) { const q = pts(e, e.from === node); const d = q[Math.min(2, q.length - 1)]; const dot = ((d.x - b.x) * tx + (d.z - b.z) * tz) / (Math.hypot(d.x - b.x, d.z - b.z) * Math.hypot(tx, tz) || 1); if (dot > bd) { bd = dot; best = e; } }
        }
        used.add(best); cur = best;
        const q = pts(best, best.from === node);
        if (P.length) q.shift();
        P.push(...q);
        node = best.from === node ? best.to : best.from;
      }
      if (P.length > 2) out.push({ name, kind: list[0].kind, pts: P });
    }
  }
  return out;
}

/** Distances along a chain's points. */
const along = (P) => { const d = [0]; for (let i = 1; i < P.length; i++) d.push(d[i - 1] + Math.hypot(P[i].x - P[i - 1].x, P[i].z - P[i - 1].z)); return d; };

/**
 * The sustained climbs on the chains, both ways: [{ name, pts (from the foot to the top), d, gainM, lenM, grade }],
 * biggest gain first. A climb runs from a low point to the next high point (8 m hysteresis on a smoothed profile).
 */
export function planClimbs(chains, { minGainM = 45, minGrade = 4.5, minLenM = 700 } = {}) {
  const out = [];
  for (const c of chains) {
    const P = c.pts, n = P.length;
    if (n < 10) continue;
    const ys = P.map((p, i) => { let s = 0, k = 0; for (let j = Math.max(0, i - 3); j <= Math.min(n - 1, i + 3); j++) { s += P[j].y; k++; } return s / k; });
    // turning points with hysteresis (8 m): the lows and highs in turn
    const tp = [];
    let mode = 0, ext = 0, lo = 0, hi = 0;
    for (let i = 1; i < n; i++) {
      if (mode === 0) {
        if (ys[i] > ys[hi]) hi = i;
        if (ys[i] < ys[lo]) lo = i;
        if (ys[hi] - ys[lo] > 8) { if (hi > lo) { tp.push(lo); mode = 1; ext = hi; } else { tp.push(hi); mode = -1; ext = lo; } }
      } else if (mode === 1) { if (ys[i] > ys[ext]) ext = i; else if (ys[ext] - ys[i] > 8) { tp.push(ext); mode = -1; ext = i; } }
      else if (ys[i] < ys[ext]) ext = i; else if (ys[i] - ys[ext] > 8) { tp.push(ext); mode = 1; ext = i; }
    }
    if (mode !== 0) tp.push(ext);
    const d = along(P);
    for (let k = 0; k + 1 < tp.length; k++) {
      const a = tp[k], b = tp[k + 1], gain = ys[b] - ys[a], len = d[b] - d[a];
      if (Math.abs(gain) < minGainM || len < minLenM || Math.abs(gain) / len * 100 < minGrade) continue;
      const seg = P.slice(a, b + 1);
      const pts = gain > 0 ? seg : seg.reverse();
      out.push({ name: c.name, roadKind: c.kind, pts, d: along(pts), gainM: Math.abs(gain), lenM: len, grade: Math.abs(gain) / len * 100 });
    }
  }
  return out.sort((p, q) => q.gainM - p.gainM);
}

/** A point `s` m along pts: { x, z, y, tx, tz } (the tangent unit vector). */
function pointAt(pts, d, s) {
  let i = 1; while (i < pts.length - 1 && d[i] < s) i++;
  const a = pts[i - 1], b = pts[i], t = Math.max(0, Math.min(1, (s - d[i - 1]) / ((d[i] - d[i - 1]) || 1)));
  const L = Math.hypot(b.x - a.x, b.z - a.z) || 1;
  return { x: a.x + (b.x - a.x) * t, z: a.z + (b.z - a.z) * t, y: a.y + (b.y - a.y) * t, tx: (b.x - a.x) / L, tz: (b.z - a.z) / L };
}
const FRAC = ['', '¼', '½', '¾'];
const fmtDist = (m, units) => {
  if (units === 'km') return `${(m / 1000).toFixed(1)} km`;
  const q = Math.round(m / 1609.344 * 4), w = Math.floor(q / 4), f = q % 4;   // (to the nearest quarter mile, as the signs say it)
  return `${w || !f ? w : ''}${FRAC[f]} mi`;
};
const fmtElev = (m, units) => (units === 'km' ? `${Math.round(m)} m` : `${Math.round(m * 3.28084).toLocaleString('en-US')} ft`);

/** The climbs' signs: every `everyM` down from the top, facing the riders coming up. [{ x, z, y, tx, tz, face }] */
export function planClimbSigns(climbs, { everyM = 804.67, units = 'mi', max = 40 } = {}) {
  const out = [];
  const seen = [];
  for (const c of climbs) {
    if (out.length >= max) break;
    // (one climb up a road only once: two chains of the same road found twice, or overlapping turning points)
    if (seen.some((o) => o.name === c.name && Math.hypot(o.top.x - c.pts[c.pts.length - 1].x, o.top.z - c.pts[c.pts.length - 1].z) < 150)) continue;
    seen.push({ name: c.name, top: c.pts[c.pts.length - 1] });
    const L = c.d[c.d.length - 1];
    for (let k = 1; L - k * everyM > 60 && out.length < max; k++) {
      const s = L - k * everyM, p = pointAt(c.pts, c.d, s), q = pointAt(c.pts, c.d, Math.min(L, s + everyM));
      const g = (q.y - p.y) / Math.max(1, Math.min(everyM, L - s)) * 100;
      const half = units === 'km' ? (everyM >= 999 ? 'Next km' : `Next ${Math.round(everyM)} m`) : Math.abs(everyM - 804.67) < 5 ? 'Next ½ mi' : Math.abs(everyM - 402.34) < 5 ? 'Next ¼ mi' : `Next ${(everyM / 1609.344).toFixed(1)} mi`;
      out.push({ ...p, kind: 'climb', roadKind: c.roadKind, face: [c.name.toUpperCase(), `Summit ${fmtDist(L - s, units)}`, `${half} ${Math.max(0, g).toFixed(0)}%`, `Elev ${fmtElev(p.y, units)}`] });
    }
  }
  return out;
}

/**
 * Village entry signs: where a main road crosses into a village's circle (one per crossing), on the right of the road
 * for the traffic coming in. villages: [{ name, x, z, r, inc, hamlet }]. edges: { kind, n, x, z, ele }.
 */
export function planVillageSigns(edges, villages, { kinds = MAIN } = {}) {
  const out = [];
  for (const v of villages) {
    for (const e of edges) {
      if (!kinds.has(e.kind)) continue;
      for (let i = 0; i < e.n; i++) {
        const d0 = Math.hypot(e.x[i] - v.x, e.z[i] - v.z), d1 = Math.hypot(e.x[i + 1] - v.x, e.z[i + 1] - v.z);
        if ((d0 >= v.r) === (d1 >= v.r)) continue;
        const inward = d1 < v.r;   // travelling i → i+1 enters
        const a = inward ? i : i + 1, b = inward ? i + 1 : i;
        const L = Math.hypot(e.x[b] - e.x[a], e.z[b] - e.z[a]) || 1, tx = (e.x[b] - e.x[a]) / L, tz = (e.z[b] - e.z[a]) / L;
        if (out.some((o) => o.v === v && Math.hypot(o.x - e.x[a], o.z - e.z[a]) < 60 && o.tx * tx + o.tz * tz > .3)) continue;   // (a dual way's other half)
        out.push({ x: e.x[a], z: e.z[a], y: e.ele[a], tx, tz, kind: v.hamlet ? 'hamlet' : 'village', v, face: v.hamlet ? [v.name.toUpperCase()] : ['VILLAGE OF', v.name.toUpperCase(), v.inc ? `INC. ${v.inc}` : ''] });
      }
    }
  }
  return out;
}

/** Numbered posts every `everyM` along each named trail (chains of path edges whose name matches). */
export function planTrailMiles(edges, { match = 'Trail', everyM = 804.67, units = 'mi' } = {}) {
  const re = new RegExp(match);
  const chains = chainEdges(edges, (e) => e.kind === 'path' && re.test(e.name || ''));
  const out = [];
  for (const c of chains) {
    const d = along(c.pts), L = d[d.length - 1];
    for (let k = 1; k * everyM < L - 30; k++) {
      const p = pointAt(c.pts, d, k * everyM), n = Math.round(k * everyM / (units === 'km' ? 1000 : 1609.344) * 100) / 100;
      out.push({ ...p, kind: 'mile', face: [units === 'km' ? 'KM' : 'MILE', Number.isInteger(n) ? String(n) : n.toFixed(1)], trail: c.name });
    }
  }
  return out;
}

// ------------------------------------------------------------------ drawing
const CELLPX = 128, COLS = 8;
const canvasOf = (w, h) => (typeof document !== 'undefined' ? Object.assign(document.createElement('canvas'), { width: w, height: h }) : typeof OffscreenCanvas !== 'undefined' ? new OffscreenCanvas(w, h) : null);
const fit = (g, text, size, w, weight = 'bold') => { g.font = `${weight} ${size}px sans-serif`; while (g.measureText(text).width > w && size > 8) { size -= 1; g.font = `${weight} ${size}px sans-serif`; } return size; };

/** The faces' atlas (8 columns of 128 px cells; a face drawn once however many signs show it). */
function faceAtlas(faces) {
  const rows = Math.max(1, Math.ceil(faces.length / COLS)), cv = canvasOf(COLS * CELLPX, rows * CELLPX), g = cv?.getContext?.('2d');
  if (!g) return null;
  faces.forEach((f, k) => {
    const x = (k % COLS) * CELLPX, y = Math.floor(k / COLS) * CELLPX, C = CELLPX;
    g.save(); g.translate(x, y); g.textAlign = 'center'; g.textBaseline = 'middle';
    const L = f.lines;
    if (f.kind === 'climb') {
      g.fillStyle = '#f6f4ee'; g.fillRect(0, 0, C, C);
      g.fillStyle = '#1f5a3a'; g.fillRect(0, 0, C, 34);
      g.fillStyle = '#ffffff'; fit(g, L[0], 16, C - 10); g.fillText(L[0], C / 2, 18);
      g.fillStyle = '#1d1d1f'; fit(g, L[1], 17, C - 12, '600'); g.fillText(L[1], C / 2, 52);
      g.fillStyle = '#b0261e'; fit(g, L[2], 18, C - 10); g.fillText(L[2], C / 2, 78);
      g.fillStyle = '#3a3a3a'; fit(g, L[3], 14, C - 12, '600'); g.fillText(L[3], C / 2, 104);
      g.strokeStyle = '#1d1d1f'; g.lineWidth = 3; g.strokeRect(1.5, 1.5, C - 3, C - 3);
    } else if (f.kind === 'village' || f.kind === 'hamlet') {
      // (a 2:1 board: drawn in a 256 × 128 box squeezed into the cell)
      const W = 256; g.scale(C / W, 1);
      g.fillStyle = '#1e5a3c'; g.fillRect(0, 0, W, C);
      g.strokeStyle = '#f4f4f0'; g.lineWidth = 5; g.strokeRect(8, 8, W - 16, C - 16);
      g.fillStyle = '#f4f4f0';
      if (f.kind === 'hamlet') { fit(g, L[0], 44, W - 36); g.fillText(L[0], W / 2, C / 2 + 2); }
      else { fit(g, L[0], 20, W - 40); g.fillText(L[0], W / 2, 32); fit(g, L[1], 40, W - 34); g.fillText(L[1], W / 2, 66); if (L[2]) { fit(g, L[2], 18, W - 40, '600'); g.fillText(L[2], W / 2, 100); } }
    } else {
      g.fillStyle = '#5a4330'; g.fillRect(0, 0, C, C);
      g.strokeStyle = '#efe6d0'; g.lineWidth = 5; g.strokeRect(8, 8, C - 16, C - 16);
      g.fillStyle = '#f1ead6'; fit(g, L[0], 22, C - 24); g.fillText(L[0], C / 2, 38); fit(g, L[1], 46, C - 24); g.fillText(L[1], C / 2, 82);
    }
    g.restore();
  });
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  return { tex: t, rows };
}

/** Sizes of each sign: the board (w × h, its bottom at y0), the post(s). */
const SIGN = {
  climb: { w: .9, h: .9, y0: 1.25, posts: [[0, .09]], post: '#7a7f83' },
  village: { w: 2.4, h: 1.2, y0: 1.2, posts: [[-.8, .1], [.8, .1]], post: '#7a7f83', back: '#7d8186' },
  hamlet: { w: 1.8, h: .9, y0: 1.3, posts: [[-.55, .09], [.55, .09]], post: '#7a7f83', back: '#7d8186' },
  mile: { w: .34, h: .34, y0: .72, posts: [[0, .13]], post: '#5a4330', postH: 1.15 },
};

/**
 * Draw the planned signs into host.group (one solid mesh and one face mesh per 400 m cell, shown within reachM).
 * signs: [{ x, z, y, tx, tz, kind, face: [lines] }]; offsetOf(sign) → metres right of the way's centre line.
 */
export function buildGraphRoadside(host, signs, { offsetOf = () => 5, reachM = 700 } = {}) {
  if (!signs.length) return { count: 0, dispose() {} };
  const keyOf = (f) => `${f.kind}|${f.lines.join('|')}`;
  const faces = [], faceIx = new Map();
  for (const s of signs) { const f = { kind: s.kind, lines: s.face }, k = keyOf(f); if (!faceIx.has(k)) { faceIx.set(k, faces.length); faces.push(f); } s.cell = faceIx.get(k); }
  const atlas = faceAtlas(faces);
  const solidMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .7, metalness: .15 });
  const faceMat = atlas ? new THREE.MeshStandardMaterial({ map: atlas.tex, roughness: .55 }) : null;
  const cells = new Map();
  const V = (x, y, z) => new THREE.Vector3(x, y, z);
  for (const s of signs) {
    const S = SIGN[s.kind] || SIGN.climb, off = offsetOf(s);
    // right of the way for the traffic it faces (the rider moving along t): (−tz, tx)
    const x = s.x - s.tz * off, z = s.z + s.tx * off, y = s.y - .35;
    const ck = `${Math.floor(x / 400)},${Math.floor(z / 400)}`;
    let c = cells.get(ck); if (!c) cells.set(ck, (c = { M: new MeshBuilder(), F: new MeshBuilder(), x: 0, z: 0, n: 0 }));
    c.x += x; c.z += z; c.n++;
    const yaw = Math.atan2(-s.tx, -s.tz);   // the board's front (+Z) toward the oncoming rider
    const ca = Math.cos(yaw), sa = Math.sin(yaw), P = (lx, ly, lz) => V(x + lx * ca + lz * sa, y + ly, z - lx * sa + lz * ca);
    // posts, buried a little
    c.M.color(S.post);
    for (const [px, pw] of S.posts) { const p = P(px, 0, -.06); c.M.box(p.x, y - .5, p.z, pw, (S.postH ?? S.y0 + S.h) + .5, pw, yaw); }
    // the board's back and edges (a thin slab behind the face)
    const bc = P(0, 0, -.02);
    c.M.color(S.back || '#d9d6cc'); c.M.box(bc.x, y + S.y0, bc.z, S.w, S.h, .035, yaw);
    // the face
    if (atlas) {
      const col = s.cell % COLS, row = Math.floor(s.cell / COLS), u0 = col / COLS, u1 = (col + 1) / COLS, v1 = 1 - row / atlas.rows, v0 = 1 - (row + 1) / atlas.rows;
      const a = P(-S.w / 2, S.y0, 0), b = P(S.w / 2, S.y0, 0), cc = P(S.w / 2, S.y0 + S.h, 0), d = P(-S.w / 2, S.y0 + S.h, 0);
      c.F.quad(a, b, cc, d, [u0 + .002, v0 + .002, u1 - .002, v0 + .002, u1 - .002, v1 - .002, u0 + .002, v1 - .002]);
    }
  }
  const owned = [solidMat]; if (faceMat) owned.push(faceMat, atlas.tex);
  host.distanceLods ||= [];
  const group = new THREE.Group(); group.name = 'Roadside signs';
  for (const c of cells.values()) {
    const bands = [];
    for (const [B, mat, name] of [[c.M, solidMat, 'Roadside sign posts'], [c.F, faceMat, 'Roadside sign faces']]) {
      if (!mat || !B.i.length) continue;
      const m = new THREE.Mesh(B.geometry(), mat); m.name = name; m.castShadow = name.endsWith('posts'); m.receiveShadow = true;
      owned.push(m.geometry); group.add(m); bands.push([m, 0, reachM]);
    }
    host.distanceLods.push({ x: c.x / c.n, z: c.z / c.n, r: 220, bands });
  }
  host.group.add(group);
  return { count: signs.length, faces: faces.length, group, dispose() { group.removeFromParent(); for (const o of owned) o.dispose(); } };
}
