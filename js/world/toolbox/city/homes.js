// A region's own free-standing houses, sheds, yards and the middle of its villages (tools/blender/homes → models/homes/homes-<set>.json). [building sets, 20 Dec 2026]
// (owner: "house and building models … region appropriate and available in the toolbox", in the old streets' finish, on all four sides)
//
//   "homes": { "set": "patagonia",
//     "place": [{ "asset": "pt_iglesia", "atM": 1200, "side": "left", "offM": 16, "turn": 0 }],                    one by one: offM from the road's middle to the front, turn in degrees from facing it
//     "villages": [{ "fromM": 900, "toM": 1500, "setbackM": 11, "centre": ["pt_escuela", "pt_panaderia"], "sheds": 0.6, "yards": true }],   houses along the road, each on its plot
//     "fields": [{ "fromM": 2000, "toM": 2600, "side": "right", "offM": [10, 70], "asset": ["fm_vigna"] }],                  farmland (no asset: the set's own farm)
//     "map": true }                                                                                               in place of the map's buildings near the road: each takes what fits it
//
//   const K = await loadHomes(cfg)
//   const plan = planHomes(cfg, { frameAt, index, dist, heightAt, buildings, config, solid })      pure: { houses, things, keep, missed }
//   const homes = makeHomes(parent, K, plan, { cfg, low, sky })                                    an OldTown: tick(camera, wet, night) · dispose()
//
// Opt-in: a scene without "homes" loads nothing of this. A new region: its models, and a line in HOME_SETS.
import * as THREE from '../../../../vendor/three.js';
import { loadTown, OldTown } from './old-town.js';
import { HOME_MODELS, HOME_SET_INFO } from './home-models.js';
import { planFrontRow, boxOf } from '../roadside/front-row.js';

/** key: the set's own models; kits: its file and the shared ones (yard pieces, farmland); walls: the paints, one a house; trims: [joinery, roof], which go together; native: the countries it belongs to;
 *  farm: what its fields grow by default (fields without an asset); wear 0 … 1: how much of the old finish shows */
const SHARED = ['models/homes/homes-yd.json', 'models/homes/homes-fm.json'];
export const HOME_SETS = {
  patagonia: { key: 'pt', native: ['chile', 'argentina'], farm: ['fm_rotoballe', 'fm_muro', 'fm_mulino', 'fm_corral'],
    walls: ['#d8d2c2', '#c9b183', '#7f9aa6', '#a9b59a', '#b9705a', '#d9c98f', '#8c8f8a', '#c4cdd0', '#9c7f62', '#6f8a7a'],
    trims: [['#5a2f26', '#8a3a2e'], ['#2f4a3c', '#3f5f4a'], ['#e6e1d4', '#6f777a'], ['#33506a', '#3f5d78'], ['#6b4a30', '#9a9f9e'], ['#e6e1d4', '#7c3b30']] },
  // …and every other region, from the scripts (tools/blender/homes/homes_*.py, region()): keyed by name
  ...Object.fromEntries(Object.entries(HOME_SET_INFO).map(([key, { name, ...i }]) => [name, { key, ...i }])),
};
const EVERYDAY = 'models/homes/homes-ev.json';   // [gpx upload] halls, a supermarket, a filling station, offices: what stands at the edge of any town ("halls": true)
export const setKits = (S, cfg = null) => [S.kit || `models/homes/homes-${S.key}.json`, ...(S.shared || SHARED), ...(cfg?.halls ? [EVERYDAY] : [])];
export const setKeys = (S, cfg = null) => [S.key, ...(S.sharedKeys || ['yd', 'fm']), ...(cfg?.halls ? ['ev'] : [])];
const h01 = (a, b = 0) => { const s = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return s - Math.floor(s); };
const ROAD = 3.5, CLEAR = 1.4, DIG = 1.0;   // (the walls reach 1.2 m into the ground)
export const homeSet = (cfg) => { const s = HOME_SETS[cfg.set || 'patagonia']; if (!s) throw new Error(`homes: no set "${cfg.set}"`); return s; };
export const homeModels = (key, cls) => Object.entries(HOME_MODELS).filter(([, m]) => [key].flat().includes(m.set) && (!cls || [cls].flat().includes(m.cls))).map(([name, m]) => ({ name, ...m }));

export const loadHomes = (cfg) => loadTown(cfg.kit || setKits(homeSet(cfg), cfg), { snow: cfg.snow || 0 });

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
  const plinths = [], cores = [];
  const corners = (r) => [[-.5, -.5], [.5, -.5], [.5, .5], [-.5, .5], [0, 0], [0, .5], [0, -.5], [.5, 0], [-.5, 0]].map(([a, b]) => [r.x + r.ux * r.w * a - r.uz * r.d * b, r.z + r.uz * r.w * a + r.ux * r.d * b]);
  const onRoad = (r, gap = CLEAR) => corners(r).some(([x, z]) => index.nearest(x, z, ROAD + gap));
  const free = (r, gap = .4) => !taken.some((t) => touch(r, t, gap)) && !solid.some((q) => touch(r, { x: q.x, z: q.z, ux: 1, uz: 0, w: q.r * 2, d: q.r * 2 }));
  const ground = (r) => { let lo = Infinity, hi = -Infinity; for (const [x, z] of corners(r)) { const h = heightAt(x, z); lo = Math.min(lo, h); hi = Math.max(hi, h); } return { lo, hi }; };
  const paintAt = (x, z) => { let k = Math.floor(h01(x * .7 + seed, z * 1.3) * paints.length); for (const q of houses.slice(-3)) if (q.paint === paints[k] && Math.hypot(q.x - x, q.z - z) < 60) k = (k + 3) % paints.length; return paints[k]; };
  const stand = (asset, x, z, fx, fz, o = {}) => {
    const a = M[asset], w = a.w * (o.sx || 1), d = a.d * (o.sz || 1), r = rect(x, z, fx, fz, w, d), g = ground(r); if (!o.force && (g.hi - g.lo > DIG + (o.steep || .5) || onRoad(r) || !free(r, o.gap ?? .4))) return null;
    const q = { asset, x, z, y: Math.min(g.hi, g.lo + DIG) + .02, rot: Math.atan2(-fx, -fz), sx: o.sx || 1, sy: o.sy || 1, sz: o.sz || 1, paint: o.paint || paintAt(x, z), s: o.s, fx, fz, w, d, cls: a.cls };
    if (o.force && g.hi - q.y > a.h * (o.sy || 1) * .72) return null;   // (inside the rock: only bits of its roof would show — Patios, km 1.5)
    // [route audit, 23 Dec 2026] a mapped house below its road stands by its front door, on a stone foot down to the ground: set on the lowest ground under it, its roof lay at the riders' shoulders (Sydney's terraces, Valle Sagrado's finish)
    if (o.force && index.nearest(x, z, 40)) { const front = Math.max(...[-.35, 0, .35].map((k) => heightAt(x + fx * 1.4 - fz * w * k, z + fz * 1.4 + fx * w * k))) - .12, up = Math.min(front, g.lo + 7); if (up - q.y > .5) { q.y = up; plinths.push({ x: r.x, z: r.z, ux: r.ux, uz: r.uz, w: w - .1, d: d - .1, y0: g.lo - .8, y1: up - .6 }); } }
    if (cfg.core?.[asset]) { const [y0, y1] = cfg.core[asset]; cores.push({ x: r.x, z: r.z, ux: r.ux, uz: r.uz, w: w - .7, d: d - .7, y0: q.y + y0 * q.sy, y1: q.y + y1 * q.sy - .65 }); }   // [lofoten treatment] "core": { model: [from, to m] }: a dark inside, for a house with slits between its boards on ground that climbs inside it
    houses.push(q); taken.push(r); return q;
  };
  /** what stands round a house: u along its front from the middle, v out from the front */
  /** [route audit, 23 Dec 2026] a length of wall or fence goes with the land: its rise per metre along it, and the ground at its middle (laid level, the uphill end lay in the earth: loose slabs in a field) */
  const along = (x, z, rot, w) => { const cx = Math.cos(rot) * w / 2, cz = -Math.sin(rot) * w / 2, a = heightAt(x - cx, z - cz), b = heightAt(x + cx, z + cz); return { lean: Math.max(-.6, Math.min(.6, (b - a) / w)), y: (a + b) / 2 }; };
  const thing = (h, asset, u, v, turn = 0, gap = .05, road = cfg.yardRoadM ?? .5) => { if (!asset) return null;
    const c = Math.cos(turn), s = Math.sin(turn), rx = -h.fz, rz = h.fx, x = h.x + rx * u + h.fx * v, z = h.z + rz * u + h.fz * v, fx = h.fx * c + rx * s, fz = h.fz * c + rz * s, a = M[asset], flat = asset.endsWith('huella');
    const r = flat ? rect(x, z, fx, fz, a.w, a.d) : rect(x, z, fx, fz, a.w, a.d, true); if (onRoad(r, flat ? -1 : road) || !free(r, gap)) return null;
    const g = ground(r); if (flat && g.hi - g.lo > .35) return null; if (cfg.yardFlat && (g.hi - g.lo > cfg.yardFlat || Math.abs(heightAt(x, z) - h.y) > cfg.yardFlat)) return null;      // [km18 treatment, 24 Dec 2026] (no gate, wall or shed of a yard on the bank below its house)
    const t = { asset, x, z, y: (flat ? g.hi : heightAt(x, z)) + .01, rot: Math.atan2(-fx, -fz), scale: 1, s: h.s }; if (['fence', 'wall'].includes(a.role)) Object.assign(t, along(x, z, t.rot, a.w)); things.push(t); taken.push(r); return t;
  };
  const K = S.key, KEYS = setKeys(S, cfg), byRole = new Map();
  for (const [n, m] of Object.entries(M)) if (m.role && KEYS.includes(m.set) && !cfg.without?.includes(n)) (byRole.get(m.role) || byRole.set(m.role, []).get(m.role)).push(n);
  /** a model for a role: the set's own first, then the shared ones; the same house gets the same */
  const pick = (role, a = 0, b = 0) => { const L = byRole.get(role); if (!L) return null; const own = KEYS.map((k) => L.filter((n) => M[n].set === k)).find((q) => q.length); return own[Math.floor(h01(a + seed, b) * own.length) % own.length]; };
  /** a plot: its fence and gate toward the road, the drive, a shed, the wood, the washing, the greenhouse */
  const yard = (h, plot, front, o = {}) => {
    const q = h01(h.x, h.z), sd = q < .5 ? -1 : 1, shed = (a, u, v) => { if (!a) return null; const rx = -h.fz, rz = h.fx; return stand(a, h.x + rx * u + h.fx * v, h.z + rz * u + h.fz * v, h.fx, h.fz, { s: h.s, paint: h01(h.z, 3) < .6 ? h.paint : undefined }); };
    const room = (plot - h.w) / 2, W = (a) => M[a]?.w || 0, gar = pick('garage', h.x, 1);
    let garage = null; if (h01(h.x, 7.7) < (o.sheds ?? .6)) garage = shed(gar, sd * (h.w / 2 + .8 + W(gar) / 2), -1.6);
    const drive = garage ? sd * (h.w / 2 + .8 + W(gar) / 2) : null, dr = pick('drive');
    if (garage && dr) for (let v = -1.5; v < front - .2; v += M[dr].d - .05) thing(h, dr, drive, v + M[dr].d - .05, 0, -.2);
    const fence = pick('fence', h.x, h.z), gate = pick('gate', h.x, 2), wall = pick('wall', h.z, 3);
    if (front > 2.4 && fence) {      // the fence or wall toward the road, a gate before the door
      const useWall = wall && h01(h.z, 5.1) < (o.walls ?? cfg.yardWalls ?? .2), piece = useWall ? wall : fence, L = M[piece].w, n = Math.floor(plot / L), g = Math.floor(n * (.4 + .2 * q));
      for (let i = 0; i < n; i++) { const u = (i - (n - 1) / 2) * L; if (drive !== null && Math.abs(u - drive) < L / 2 + 1.4) continue; thing(h, i === g && gate && !useWall ? gate : i === g && useWall ? null : piece, u, front, 0, -.3); }
    }
    const back = -h.d - 2.4, p = h01(h.x * 1.9, h.z);
    if (p < .5) shed(pick('woodshed', h.x), -sd * (h.w / 2 - 2.2), back - .6); else if (p < .72) shed(pick('shed', h.x), -sd * (h.w / 2 - 1.6), back - .8);
    if (h01(h.z * 2.3, h.x) < (o.greenhouse ?? .5)) shed(pick('greenhouse', h.z), sd * (h.w / 2 - 3), back - 3);
    const wood = pick('wood', h.x); if (wood && p >= .5) thing(h, wood, -sd * (h.w / 2 + .95), -h.d * .55, -sd * Math.PI / 2, 0);
    const bot = pick('bottles', h.z); if (bot && h01(h.x, 2.2) < .6) thing(h, bot, -sd * (h.w / 2 + .75), -h.d * .85, -sd * Math.PI / 2, 0);
    const wash = pick('washing', h.x); if (wash && room > 2.6 && h01(h.z, 8.8) < .55) thing(h, wash, -sd * (h.w / 2 + room * .55), -h.d * .3, Math.PI / 2 + .2);
    if (front > 2) for (const u of [-.3, .34]) if (h01(h.x + u * 9, h.z) < .62) { const f = pick(h01(u, h.x) < .5 ? 'flowers' : 'pots', h.x + u, h.z); f && thing(h, f, u * h.w, Math.max(.9, front - 1), 0, .1); }
    const boat = pick('boat'); if (boat && front > 5 && h01(h.x, h.z * 3.1) < .14) thing(h, boat, -sd * h.w * .3, front * .5, .5);
    const veg = h01(h.z, 4.4) < .35 && pick('flowers', 9, 9); veg && M[veg].w > 3 && thing(h, veg, sd * h.w * .25, -h.d - 3.2, 0, .1);
  };
  /** fields along the road, plot by plot: each one crop in rows (or grazing with a few bales), a fence or wall along its edge to the road, now and then a pump, a pen or a tractor */
  const FILL = ['vines', 'orchard', 'crop', 'paddy', 'tea', 'rows', 'terrace'];
  const fields = (F) => {
    const list = [F.asset || F.assets || S.farm || []].flat().filter((a) => M[a] || (missed.push({ asset: a, why: 'no such model' }), false)); if (!list.length) return;
    const of = (r) => list.filter((a) => [r].flat().includes(M[a].role)), crops = of(FILL), hay = of('hay'), edge = of(['fieldfence']), ones = of('pen'), sd = F.side === 'left' ? -1 : 1, [o0, o1] = F.offM || [9, 60], plotM = F.plotM ?? 70;
    const put = (a, s, off, turn = 0) => { const m = M[a], f = frameAt(s), lx = -f.fz * sd, lz = f.fx * sd, t = turn + (F.turn || 0) * Math.PI / 180, nx = -lx * Math.cos(t) + lz * Math.sin(t), nz = -lz * Math.cos(t) - lx * Math.sin(t), x = f.x + lx * off, z = f.z + lz * off, r = rect(x, z, nx, nz, m.w, m.d, true);
      if (onRoad(r, 1) || !free(r, -.05)) return false; const g = ground(r); if (g.hi - g.lo > (F.steep ?? (m.role === 'terrace' ? 3 : m.role === 'fieldfence' ? 2.6 : 1.4))) return false; const rot = Math.atan2(-nx, -nz); things.push({ asset: a, x, z, y: m.role === 'terrace' ? g.hi - 1.6 : g.lo + .01, rot, scale: 1, s, ...(m.role === 'fieldfence' ? along(x, z, rot, m.w) : {}) }); taken.push(r); return true; };
    for (let s0 = F.fromM, k = 0; s0 < Math.min(F.toM, end); s0 += plotM, k++) {
      const s1 = Math.min(s0 + plotM - 4, F.toM, end), r = h01(s0 * .13, seed + sd), steep = (() => { const f = frameAt((s0 + s1) / 2), lx = -f.fz * sd, lz = f.fx * sd; return Math.abs(heightAt(f.x + lx * o1, f.z + lz * o1) - heightAt(f.x + lx * o0, f.z + lz * o0)) / Math.max(1, o1 - o0) > .08; })();
      const can = crops.filter((a) => steep || M[a].role !== 'terrace'), crop = can.length && (!hay.length || r < (F.crop ?? .7)) ? can[Math.floor(h01(s0, 7.7 + seed) * can.length) % can.length] : null;   // (terraces where the ground climbs; on the flat the same farm's other crops)
      const e = edge.length ? edge[Math.floor(h01(k, sd + seed) * edge.length) % edge.length] : null; if (e) for (let s = s0; s < s1 - M[e].w * .5; s += M[e].w) put(e, s + M[e].w / 2, o0);
      if (crop) { const m = M[crop]; for (let s = s0 + 1; s + m.w <= s1; s += m.w + (F.gapM ?? .3)) for (let off = o0 + 1.2 + m.d / 2; off + m.d / 2 < o1; off += m.d + (m.role === 'terrace' ? 0 : F.gapM ?? .3)) put(crop, s + m.w / 2, off); }
      else if (hay.length) for (let i = 0; i < (s1 - s0) * (o1 - o0) / 700; i++) put(hay[i % hay.length], s0 + 4 + h01(i, s0) * (s1 - s0 - 8), o0 + 4 + h01(s0, i) * (o1 - o0 - 8), h01(i, 3) * 6);
      if (ones.length && h01(s0, 2.2 + seed) < (F.extras ?? .45)) put(ones[Math.floor(h01(s0, 9) * ones.length) % ones.length], s0 + (s1 - s0) * (.2 + .6 * h01(k, 4)), Math.min(o1 - 6, o0 + 6 + (o1 - o0) * .5 * h01(k, 5)));
    }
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
    const from = Object.fromEntries(homeModels(K, ['house', 'row']).filter((m) => !m.ell && !cfg.leave?.includes(m.name)).map((m) => [m.name, { set: K, size: [m.w, m.d], floors: m.floors, cls: m.cls === 'row' && m.floors > 1 ? 'town' : 'house', row: m.cls === 'row', tints: ['#ffffff'], w: 1.2 - m.rare, h: m.h }]));
    const fr = planFrontRow(list, index, { sets: [K], from, config, heightAt, why: (b, r) => reasons.set(b, r) }), boxes = list.map((b) => boxOf(b.pts)).filter(Boolean);
    for (const p of fr.place) { const x = p.x + p.fx * p.d / 2, z = p.z + p.fz * p.d / 2; stand(p.asset, x, z, p.fx, p.fz, { sx: p.sx, sz: p.sz, sy: p.sy, s: p.s, force: true }); }
    const outs = homeModels(KEYS, 'out'), ells = homeModels(K).filter((m) => m.ell), left = [];
    for (const b of fr.keep) {      // sheds too small for a house, and plans with a wing
      const why = reasons.get(b), o = boxOf(b.pts), near = o && index.nearest(b.x, b.z, 45); const hall = !!cfg.halls && ['industrial', 'commercial', 'retail', 'warehouse', 'supermarket', 'office', 'public'].includes(b.kind);   // ([gpx upload] "halls": a works, a shop or a depot of the map takes a hall of the everyday kit, stretched to its plan)
      if (!near || why === 'kind' && !hall && !['shed', 'garage', 'garages', 'barn', 'farm', 'industrial', 'greenhouse'].includes(b.kind)) { left.push(b); continue; }
      const tx = index.xs[near.i] - o.x, tz = index.zs[near.i] - o.z, [fx, fz, W, D] = [[o.ux, o.uz, o.d, o.w], [-o.ux, -o.uz, o.d, o.w], [-o.uz, o.ux, o.w, o.d], [o.uz, -o.ux, o.w, o.d]].reduce((p, q) => (q[0] * tx + q[1] * tz > p[0] * tx + p[1] * tz ? q : p));
      let best = null; for (const m of why === 'ragged' && !hall ? ells : hall ? outs.filter((q) => q.role === 'hall') : outs.filter((q) => q.role !== 'hall' || b.kind === 'industrial')) { const sx = W / m.w, sz = D / m.d, lim = m.role === 'hall' ? [.45, 2.3] : [.6, 1.5], e = Math.abs(Math.log(sx)) + Math.abs(Math.log(sz)) + m.rare * .3 + .25 * h01(b.x, m.w); if (sx > lim[0] && sx < lim[1] && sz > lim[0] && sz < lim[1] && (!best || e < best.e)) best = { m, sx, sz, e }; }
      const r = best && rect(o.x + fx * D / 2, o.z + fz * D / 2, fx, fz, W, D); if (!best || onRoad(r, 1)) { left.push(b); continue; }
      stand(best.m.name, o.x + fx * D / 2, o.z + fz * D / 2, fx, fz, { sx: best.sx, sz: best.sz, sy: Math.max(.9, Math.min(1.1, Math.sqrt(best.sx * best.sz))), s: b.s, force: true });
    }
    for (const b of left) { const o = boxOf(b.pts); if (o && index.nearest(b.x, b.z, 70)) taken.push({ x: o.x, z: o.z, ux: o.ux, uz: o.uz, w: o.w, d: o.d }); missed.push({ s: b.s, kind: b.kind, why: reasons.get(b) }); }
    if (cfg.yards !== false) for (const h of houses.slice()) if (h.cls === 'house') { let front = 0; for (let v = .5; v < 9; v += .5) { if (index.nearest(h.x + h.fx * v, h.z + h.fz * v, ROAD + Math.max(2, (config.andenes?.widthM || 0) + .8))) break; front = v; } if (front > 1.5) yard(h, h.w + 5, Math.min(front, 6), { sheds: .25 }); }
    keep = [...rest, ...(cfg.dropM ? left.filter((b) => !index.nearest(b.x, b.z, cfg.dropM)) : left)];      // ([vallesagrado treatment] dropM: a building of the map no model fits is left out so near the road)
  }

  // 3 · a village of its own along the road
  for (const v of cfg.villages || []) {
    const pool = homeModels(v.set || K, ['house', 'row']).filter((m) => !v.houses || v.houses.includes(m.name)), centre = (v.centre || []).filter((a) => M[a] || (missed.push({ asset: a, why: 'no such model' }), false)), mid = (v.fromM + v.toM) / 2, span = (v.toM - v.fromM) / 2;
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
  for (const F of cfg.fields || []) fields(F);      // (after the houses: fields fill round them)
  return { houses, things, plinths, cores, walks: [], strings: [], keep, missed, at: null };
}

export function makeHomes(parent, K, plan, { cfg = {}, low = false, sky = {} } = {}) {
  const S = homeSet(cfg), T = new OldTown(parent, K, plan, { cfg: { wear: S.wear ?? .12, trims: S.trims, under: S.under || { color: '#8f8a80', surface: 10 }, ...cfg }, low, sky }); T.group.name = 'Homes';
  for (const q of T.items) if (!q.paint) q.reach = HOME_MODELS[q.asset]?.cls === 'farm' ? (low ? 260 : 600) : ['fence', 'gate', 'wall', 'drive', 'boat'].includes(HOME_MODELS[q.asset]?.role) ? (low ? 130 : 260) : low ? 80 : 160;
  const m = T.material, own = m.onBeforeCompile;      // the iron's ribs run down a roof that falls to the side too (an old street's roofs all fall to the street)
  m.onBeforeCompile = (s, r) => { own(s, r); const a = 'uv = an.x > .8 ? vec2(vTp.z, -vTp.y)'; if (!s.fragmentShader.includes(a)) console.warn('homes: roof line not found'); s.fragmentShader = s.fragmentShader.replace(a, 'uv = an.y > .2 && an.x > an.z ? vec2(vTp.z, vTp.x * (vTn.x < 0. ? -1. : 1.) / max(.3, an.y)) : an.x > .8 ? vec2(vTp.z, -vTp.y)'); };
  m.customProgramCacheKey = () => 'bf-homes-1'; if (plan.plinths?.length) T.group.add(footings(plan.plinths)); if (plan.cores?.length) T.group.add(footings(plan.cores, true)); return T;
}
/** the stone feet of the houses that stand on a slope below the road: four walls each, one mesh */
function footings(list, core = false) {
  const pos = [], nor = []; for (const q of list) { const c = [[-.5, -.5], [.5, -.5], [.5, .5], [-.5, .5]].map(([a, b]) => [q.x + q.ux * q.w * a - q.uz * q.d * b, q.z + q.uz * q.w * a + q.ux * q.d * b]); for (let i = 0; i < 4; i++) { const [ax, az] = c[i], [bx, bz] = c[(i + 1) % 4], L = Math.hypot(bx - ax, bz - az) || 1; let nx = (bz - az) / L, nz = -(bx - ax) / L; if ((ax + bx - 2 * q.x) * nx + (az + bz - 2 * q.z) * nz < 0) { nx = -nx; nz = -nz; } for (const [x, z, y] of [[ax, az, q.y0], [bx, bz, q.y0], [bx, bz, q.y1 + .65], [ax, az, q.y0], [bx, bz, q.y1 + .65], [ax, az, q.y1 + .65]]) { pos.push(x, y, z); nor.push(nx, 0, nz); } } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); const m = core ? new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: '#0b0c10', side: THREE.DoubleSide })) : new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: '#8d877c', roughness: .95, side: THREE.DoubleSide })); m.name = core ? 'Home cores' : 'Home retaining walls'; m.castShadow = m.receiveShadow = !core; return m;
}
