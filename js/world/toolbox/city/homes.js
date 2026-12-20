// A region's own free-standing houses, sheds, yards and the middle of its villages (tools/blender/homes → models/homes/homes-<set>.json). [building sets, 20 Dec 2026]
// (owner: "house and building models … region appropriate and available in the toolbox", in the old streets' finish, on all four sides)
//
//   "homes": { "set": "patagonia",
//     "place": [{ "asset": "pt_iglesia", "atM": 1200, "side": "left", "offM": 16, "turn": 0 }],                    one by one: offM from the road's middle to the front, turn in degrees from facing it
//     "villages": [{ "fromM": 900, "toM": 1500, "setbackM": 11, "centre": ["pt_escuela", "pt_panaderia"], "sheds": 0.6, "yards": true }],   houses along the road, each on its plot
//     "map": true }                                                                                               in place of the map's buildings near the road: each takes what fits it
//
//   const K = await loadHomes(cfg)
//   const plan = planHomes(cfg, { frameAt, index, dist, heightAt, buildings, config, solid })      pure: { houses, things, keep, missed }
//   const homes = makeHomes(parent, K, plan, { cfg, low, sky })                                    an OldTown: tick(camera, wet, night) · dispose()
//
// Opt-in: a scene without "homes" loads nothing of this. A new region: its models, and a line in HOME_SETS.
import { loadTown, OldTown } from './old-town.js';
import { HOME_MODELS } from './home-models.js';
import { planFrontRow, boxOf } from '../roadside/front-row.js';

/** walls: the paints, one a house; trims: [joinery, roof], which go together; key: the models' own set; native: the countries it belongs to */
export const HOME_SETS = {
  patagonia: { key: 'pt', kit: 'models/homes/homes-pt.json', native: ['chile', 'argentina'],
    walls: ['#d8d2c2', '#c9b183', '#7f9aa6', '#a9b59a', '#b9705a', '#d9c98f', '#8c8f8a', '#c4cdd0', '#9c7f62', '#6f8a7a'],
    trims: [['#5a2f26', '#8a3a2e'], ['#2f4a3c', '#3f5f4a'], ['#e6e1d4', '#6f777a'], ['#33506a', '#3f5d78'], ['#6b4a30', '#9a9f9e'], ['#e6e1d4', '#7c3b30']] },
};
const h01 = (a, b = 0) => { const s = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return s - Math.floor(s); };
const ROAD = 3.5, CLEAR = 1.4, DIG = 1.0;   // (the walls reach 1.2 m into the ground)
export const homeSet = (cfg) => { const s = HOME_SETS[cfg.set || 'patagonia']; if (!s) throw new Error(`homes: no set "${cfg.set}"`); return s; };
export const homeModels = (key, cls) => Object.entries(HOME_MODELS).filter(([, m]) => m.set === key && (!cls || [cls].flat().includes(m.cls))).map(([name, m]) => ({ name, ...m }));

export const loadHomes = (cfg) => loadTown(cfg.kit || homeSet(cfg).kit);

/** Do two turned rectangles { x, z, ux, uz, w, d } (u: the way of w) touch? */
export function touch(a, b, gap = 0) {
  const dx = b.x - a.x, dz = b.z - a.z;
  for (const [x, z] of [[a.ux, a.uz], [-a.uz, a.ux], [b.ux, b.uz], [-b.uz, b.ux]]) {
    const r = (q) => Math.abs(q.ux * x + q.uz * z) * q.w / 2 + Math.abs(-q.uz * x + q.ux * z) * q.d / 2; if (Math.abs(dx * x + dz * z) > r(a) + r(b) + gap) return false;
  }
  return true;
}

export function planHomes(cfg, { frameAt, index, dist, heightAt = () => 0, buildings = [], config = {}, solid = [] }) {
  const S = homeSet(cfg), seed = cfg.seed ?? 1, paints = cfg.walls || S.walls, houses = [], things = [], taken = [], missed = [], M = HOME_MODELS;
  let keep = buildings, n = 0; const end = dist?.length ? dist[dist.length - 1] : Infinity;
  /** a model with its front's middle at (x, z), looking along (fx, fz) */
  const rect = (x, z, fx, fz, w, d, yard = false) => ({ x: yard ? x : x - fx * d / 2, z: yard ? z : z - fz * d / 2, ux: -fz, uz: fx, w, d });
  const corners = (r) => [[-.5, -.5], [.5, -.5], [.5, .5], [-.5, .5], [0, 0], [0, .5], [0, -.5], [.5, 0], [-.5, 0]].map(([a, b]) => [r.x + r.ux * r.w * a - r.uz * r.d * b, r.z + r.uz * r.w * a + r.ux * r.d * b]);
  const onRoad = (r, gap = CLEAR) => corners(r).some(([x, z]) => index.nearest(x, z, ROAD + gap));
  const free = (r, gap = .4) => !taken.some((t) => touch(r, t, gap)) && !solid.some((q) => touch(r, { x: q.x, z: q.z, ux: 1, uz: 0, w: q.r * 2, d: q.r * 2 }));
  const ground = (r) => { let lo = Infinity, hi = -Infinity; for (const [x, z] of corners(r)) { const h = heightAt(x, z); lo = Math.min(lo, h); hi = Math.max(hi, h); } return { lo, hi }; };
  const paintAt = (x, z) => { let k = Math.floor(h01(x * .7 + seed, z * 1.3) * paints.length); for (const q of houses.slice(-3)) if (q.paint === paints[k] && Math.hypot(q.x - x, q.z - z) < 60) k = (k + 3) % paints.length; return paints[k]; };
  const stand = (asset, x, z, fx, fz, o = {}) => {
    const a = M[asset], w = a.w * (o.sx || 1), d = a.d * (o.sz || 1), r = rect(x, z, fx, fz, w, d), g = ground(r); if (!o.force && (g.hi - g.lo > DIG + (o.steep || .5) || onRoad(r) || !free(r, o.gap ?? .4))) return null;
    const q = { asset, x, z, y: Math.min(g.hi, g.lo + DIG) + .02, rot: Math.atan2(-fx, -fz), sx: o.sx || 1, sy: o.sy || 1, sz: o.sz || 1, paint: o.paint || paintAt(x, z), s: o.s, fx, fz, w, d, cls: a.cls }; houses.push(q); taken.push(r); return q;
  };
  /** what stands round a house: u along its front from the middle, v out from the front */
  const thing = (h, asset, u, v, turn = 0, gap = .05, road = .5) => {
    const c = Math.cos(turn), s = Math.sin(turn), rx = -h.fz, rz = h.fx, x = h.x + rx * u + h.fx * v, z = h.z + rz * u + h.fz * v, fx = h.fx * c + rx * s, fz = h.fz * c + rz * s, a = M[asset], flat = asset.endsWith('huella');
    const r = flat ? rect(x, z, fx, fz, a.w, a.d) : rect(x, z, fx, fz, a.w, a.d, true); if (onRoad(r, flat ? -1 : road) || !free(r, gap)) return null;
    const g = ground(r); if (flat && g.hi - g.lo > .35) return null; const t = { asset, x, z, y: (flat ? g.hi : heightAt(x, z)) + .01, rot: Math.atan2(-fx, -fz), scale: 1, s: h.s }; things.push(t); taken.push(r); return t;
  };
  const K = S.key, has = (id) => M[`${K}_${id}`] ? `${K}_${id}` : null;
  /** a plot: its fence and gate toward the road, the drive, a shed, the wood, the washing, the greenhouse */
  const yard = (h, plot, front, o = {}) => {
    const q = h01(h.x, h.z), sd = q < .5 ? -1 : 1, shed = (a, u, v) => { if (!a) return null; const rx = -h.fz, rz = h.fx; return stand(a, h.x + rx * u + h.fx * v, h.z + rz * u + h.fz * v, h.fx, h.fz, { s: h.s, paint: h01(h.z, 3) < .6 ? h.paint : undefined }); };
    const room = (plot - h.w) / 2, W = (id) => M[has(id)]?.w || 0;
    let garage = null; if (h01(h.x, 7.7) < (o.sheds ?? .6)) garage = shed(has('garaje'), sd * (h.w / 2 + .8 + W('garaje') / 2), -1.6);
    if (garage && has('huella')) { const u = sd * (h.w / 2 + .8 + W('garaje') / 2); for (let v = -1.5; v < front - .2; v += 5.9) thing(h, has('huella'), u, v + 5.95, 0, -.2); }
    const drive = garage ? sd * (h.w / 2 + .8 + W('garaje') / 2) : null;
    if (front > 2.4 && has('cerco')) {      // the fence, 3 m a piece, a gate before the door
      const m = Math.floor(plot / 3), gate = Math.floor(m * (.4 + .2 * q)), stone = has('pirca') && h01(h.z, 5.1) < .18;
      if (stone) { const k = Math.floor(plot / 4); for (let i = 0; i < k; i++) { const u = (i - (k - 1) / 2) * 4; if (i !== (k >> 1) && !(drive !== null && Math.abs(u - drive) < 3.6)) thing(h, has('pirca'), u, front, 0, -.3); } }
      else for (let i = 0; i < m; i++) { const u = (i - (m - 1) / 2) * 3; if (drive !== null && Math.abs(u - drive) < 2.9) continue; thing(h, i === gate ? has('portillo') : has('cerco'), u, front, 0, -.3); }
    }
    const back = -h.d - 2.4, pick = h01(h.x * 1.9, h.z);
    if (pick < .5) shed(has('lenera'), -sd * (h.w / 2 - 2.2), back - .6); else if (pick < .72) shed(has('cobertizo'), -sd * (h.w / 2 - 1.6), back - .8);
    if (h01(h.z * 2.3, h.x) < .5) shed(has('invernadero'), sd * (h.w / 2 - 3), back - 3);
    if (has('lena') && pick >= .5) thing(h, has('lena'), -sd * (h.w / 2 + .95), -h.d * .55, -sd * Math.PI / 2, 0);
    if (has('tubos') && h01(h.x, 2.2) < .6) thing(h, has('tubos'), -sd * (h.w / 2 + .75), -h.d * .85, -sd * Math.PI / 2, 0);
    if (has('tendedero') && room > 2.6 && h01(h.z, 8.8) < .55) thing(h, has('tendedero'), -sd * (h.w / 2 + room * .55), -h.d * .3, Math.PI / 2 + .2);
    if (has('lupinos') && front > 2) for (const u of [-.3, .34]) if (h01(h.x + u * 9, h.z) < .62) thing(h, has('lupinos'), u * h.w, Math.max(.9, front - 1), 0, .1);
    if (has('bote') && front > 5 && h01(h.x, h.z * 3.1) < .14) thing(h, has('bote'), -sd * h.w * .3, front * .5, .5);
  };

  // 1 · one by one
  for (const p of cfg.place || []) {
    const a = M[p.asset]; if (!a) { missed.push({ asset: p.asset, why: 'no such model' }); continue; }
    const f = frameAt(p.atM), sd = p.side === 'left' ? -1 : 1, lx = -f.fz * sd, lz = f.fx * sd, c = Math.cos((p.turn || 0) * Math.PI / 180), s = Math.sin((p.turn || 0) * Math.PI / 180), nx = -lx * c + lz * s, nz = -lz * c - lx * s, x = f.x + lx * (p.offM ?? 12), z = f.z + lz * (p.offM ?? 12);
    if (a.cls === 'yard') { const r = rect(x, z, nx, nz, a.w, a.d, true); if (onRoad(r, .2)) { missed.push({ ...p, why: 'on the road' }); continue; } things.push({ asset: p.asset, x, z, y: heightAt(x, z) + .01, rot: Math.atan2(-nx, -nz), scale: p.scale || 1, s: p.atM }); taken.push(r); continue; }
    const h = stand(p.asset, x, z, nx, nz, { paint: p.paint, s: p.atM, steep: 1.5 }); if (!h) missed.push({ ...p, why: 'on the road, in another, or too steep' }); else if (p.yard) yard(h, h.w + 8, Math.max(0, (p.offM ?? 12) - ROAD - 2.2), cfg);
  }

  // 2 · in place of the map's buildings near the road
  if (cfg.map) {
    const within = (b) => cfg.map === true || cfg.map.some(([f, t]) => b.s >= f && b.s <= t), list = buildings.filter(within), rest = buildings.filter((b) => !within(b)), reasons = new Map();
    const from = Object.fromEntries(homeModels(K, ['house', 'row']).filter((m) => !m.ell).map((m) => [m.name, { set: K, size: [m.w, m.d], floors: m.floors, cls: m.cls === 'row' && m.floors > 1 ? 'town' : 'house', row: m.cls === 'row', tints: ['#ffffff'], w: 1.2 - m.rare, h: m.h }]));
    const fr = planFrontRow(list, index, { sets: [K], from, config, heightAt, why: (b, r) => reasons.set(b, r) }), boxes = list.map((b) => boxOf(b.pts)).filter(Boolean);
    for (const p of fr.place) { const x = p.x + p.fx * p.d / 2, z = p.z + p.fz * p.d / 2; stand(p.asset, x, z, p.fx, p.fz, { sx: p.sx, sz: p.sz, sy: p.sy, s: p.s, force: true }); }
    const outs = homeModels(K, 'out'), ells = homeModels(K).filter((m) => m.ell), left = [];
    for (const b of fr.keep) {      // sheds too small for a house, and plans with a wing
      const why = reasons.get(b), o = boxOf(b.pts), near = o && index.nearest(b.x, b.z, 45); if (!near || why === 'kind' && !['shed', 'garage', 'garages', 'barn', 'farm', 'industrial', 'greenhouse'].includes(b.kind)) { left.push(b); continue; }
      const tx = index.xs[near.i] - o.x, tz = index.zs[near.i] - o.z, [fx, fz, W, D] = [[o.ux, o.uz, o.d, o.w], [-o.ux, -o.uz, o.d, o.w], [-o.uz, o.ux, o.w, o.d], [o.uz, -o.ux, o.w, o.d]].reduce((p, q) => (q[0] * tx + q[1] * tz > p[0] * tx + p[1] * tz ? q : p));
      let best = null; for (const m of why === 'ragged' ? ells : outs) { const sx = W / m.w, sz = D / m.d, e = Math.abs(Math.log(sx)) + Math.abs(Math.log(sz)) + m.rare * .3 + .25 * h01(b.x, m.w); if (sx > .6 && sx < 1.5 && sz > .6 && sz < 1.5 && (!best || e < best.e)) best = { m, sx, sz, e }; }
      const r = best && rect(o.x + fx * D / 2, o.z + fz * D / 2, fx, fz, W, D); if (!best || onRoad(r, 1)) { left.push(b); continue; }
      stand(best.m.name, o.x + fx * D / 2, o.z + fz * D / 2, fx, fz, { sx: best.sx, sz: best.sz, sy: Math.max(.9, Math.min(1.1, Math.sqrt(best.sx * best.sz))), s: b.s, force: true });
    }
    for (const b of left) { const o = boxOf(b.pts); if (o && index.nearest(b.x, b.z, 70)) taken.push({ x: o.x, z: o.z, ux: o.ux, uz: o.uz, w: o.w, d: o.d }); missed.push({ s: b.s, kind: b.kind, why: reasons.get(b) }); }
    if (cfg.yards !== false) for (const h of houses.slice()) if (h.cls === 'house') { let front = 0; for (let v = .5; v < 9; v += .5) { if (index.nearest(h.x + h.fx * v, h.z + h.fz * v, ROAD + Math.max(2, (config.andenes?.widthM || 0) + .8))) break; front = v; } if (front > 1.5) yard(h, h.w + 5, Math.min(front, 6), { sheds: .25 }); }
    keep = [...rest, ...left];
  }

  // 3 · a village of its own along the road
  for (const v of cfg.villages || []) {
    const pool = homeModels(K, ['house', 'row']).filter((m) => !v.houses || v.houses.includes(m.name)), centre = (v.centre || []).filter((a) => M[a] || (missed.push({ asset: a, why: 'no such model' }), false)), mid = (v.fromM + v.toM) / 2, span = (v.toM - v.fromM) / 2;
    (v.sides || ['left', 'right']).forEach((side, k) => {
      const sd = side === 'left' ? -1 : 1, mine = centre.filter((_, i) => i % (v.sides?.length || 2) === k), last = []; let s = v.fromM;
      while (s < Math.min(v.toM, end)) {
        n++; const r = h01(n * 1.7, seed * 3.1 + k); let a = null;
        if (mine.length && s > mid - span * .45) a = { name: mine.shift() };      // (the middle first: the church and the shops near each other)
        else { let best = -9; for (const m of pool) { const q = h01(n * 2.3 + m.w, m.d + seed) - m.rare - (m.cls === 'row' ? .25 : 0) - (last.includes(m.name) ? 1.2 - .25 * (last.length - last.lastIndexOf(m.name)) : 0); if (q > best) { best = q; a = m; } } }
        const m = M[a.name], gap = m.cls === 'centre' ? 8 : 6 + 8 * r, plot = m.w + gap, off = (v.setbackM ?? 11) + (m.cls === 'centre' ? 1 : 3 * h01(n, 4.4) - 1), f = frameAt(Math.min(end, s + plot / 2)), lx = -f.fz * sd, lz = f.fx * sd;
        const t = (h01(n, 9.1) - .5) * .12, nx = -lx * Math.cos(t) + lz * Math.sin(t), nz = -lz * Math.cos(t) - lx * Math.sin(t), h = stand(a.name, f.x + lx * off, f.z + lz * off, nx, nz, { s: s + plot / 2, gap: 1.2 });
        if (!h) { if (m.cls === 'centre') mine.unshift(a.name); s += 4; continue; }
        last.push(a.name); if (last.length > 5) last.shift(); if (v.yards !== false && m.cls === 'house') yard(h, plot - .6, off - ROAD - 2.4, { sheds: v.sheds ?? .6 }); s += plot;
      }
      for (const a of mine) missed.push({ asset: a, why: 'no room in the village' });
    });
  }
  return { houses, things, walks: [], strings: [], keep, missed, at: null };
}

export function makeHomes(parent, K, plan, { cfg = {}, low = false, sky = {} } = {}) {
  const S = homeSet(cfg), T = new OldTown(parent, K, plan, { cfg: { wear: .12, trims: S.trims, under: { color: '#8f8a80', surface: 10 }, ...cfg }, low, sky }); T.group.name = 'Homes';
  for (const q of T.items) if (!q.paint) q.reach = /cerco|portillo|pirca|huella|bote/.test(q.asset) ? (low ? 130 : 260) : low ? 80 : 160;
  const m = T.material, own = m.onBeforeCompile;      // the iron's ribs run down a roof that falls to the side too (an old street's roofs all fall to the street)
  m.onBeforeCompile = (s, r) => { own(s, r); const a = 'uv = an.x > .8 ? vec2(vTp.z, -vTp.y)'; if (!s.fragmentShader.includes(a)) console.warn('homes: roof line not found'); s.fragmentShader = s.fragmentShader.replace(a, 'uv = an.y > .2 && an.x > an.z ? vec2(vTp.z, vTp.x * (vTn.x < 0. ? -1. : 1.) / max(.3, an.y)) : an.x > .8 ? vec2(vTp.z, -vTp.y)'); };
  m.customProgramCacheKey = () => 'bf-homes-1'; return T;
}
