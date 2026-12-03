// Toolbox vegetation: route woods — the broadleaf woods along a route scene's park and forest paths, planted from the
// map's own land use (Osnabrück v2, work package A, 3 Dec 2026: the owner rode the Rubbenbruchsee loop and the ride
// out through Heger Holz — "the feel is missing": open mown lawn with small trees far off, where the real path runs
// between oak, beech and alder with the lake glinting through, and into a closed wood).
//
// A scene turns it on with "routeWoods" (no other route changes):
//   "routeWoods": {
//     "areasFile": "routes/scenes/<id>-woods.json",   // OSM polygons (tools/osnabrueck/lake_woods.py): wood, open, park, row
//     "stretches": [{ "fromM", "toM", "name", "tunnel"?: true, "vergeM"?: 1.7 }],   // where it plants (outbound metres)
//     "reachM": 48, "cellM": 6, "vergeM": 1.7,        // depth each side, the stand's grid, the clear strip past the path
//     "pathHalfM": 1.6,                               // half the paved path
//     "keep": { "wood": .9, "park": .42, "unmapped": .2, "shore": .8 },   // share of the grid planted, by land
//     "views": { "everyM": 120, "lengthM": 34, "keep": .05 },   // windows on the water side, every so often
//     "mix": { "woods": { "beech": 3, … }, "shore": { … }, "tunnel": { … }, "row": { … } },   // grown species (upstate-trees.js)
//     "turn": [.3, .42, .28],                         // the share of green / turning / turned crowns (mid-October)
//     "crowdVerge": [{ "fromM", "toM", "vergeM" }],    // a wider clear strip where the event day's crowd stands deep
//     "floor": "#6c5c3e", "nearM": 50                 // the woods' floor colour; the grown models' near band
//   }
//
// The rules (from the map, not invented):
//   - planted only inside OSM wood (dense), the lake park where nothing else is mapped (lighter) and along tree rows;
//     never on what the map calls open — meadow, grass, playground, minigolf, the grill meadow, fields, gardens — so
//     the lawns are where the map has them and nowhere else;
//   - nothing on the water, a building, a street, a hero, or within the path's verge; foot paths through the woods
//     stay open;
//   - the water's edge (within ~6 m of the lake) is alder and willow; on the water side of the path the stand is thinned
//     (the water seen between the trunks) and opened in a window every `views.everyM`, so the lake is seen;
//   - in a "tunnel" stretch the trees stand close to the path and lean in over it (the crowns meet), denser;
//   - each tree is final as planted (`ruled`: the world-wide thinning and growth of tree-rules.js are not applied
//     again: the stand here is the map's), and within ~22 m of the path flagged `near` — the tree engine draws only
//     these as grown models in its near band (the scene's other trees stay cards; tree-engine.js `nearMarked`).
// The trees go to the tree engine with the scatter tile they stand in (stylized-terrain.js), so they stream as the rest.
import * as THREE from '../../../../vendor/three.js';

const fr = (v) => v - Math.floor(v);
const h2 = (x, z, k = 0) => fr(Math.sin(x * 127.1 + z * 311.7 + k * 74.7) * 43758.5453);
const OPEN = 1, WOOD = 2, PARK = 3;
const GRID_M = 2;

/** A weighted pick from { name: weight }. */
function picker(mix) {
  const e = Object.entries(mix || {}), t = e.reduce((a, [, w]) => a + w, 0) || 1;
  let c = 0; const table = e.map(([n, w]) => [n, (c += w / t)]);
  return (r) => { for (const [n, cut] of table) if (r <= cut) return n; return table.at(-1)?.[0]; };
}

export class RouteWoods {
  /**
   * @param config the scene's routeWoods block (its areas loaded: js/routes.js)
   * @param ctx { route, index, proj, landscape, heightAt, city? () => CityScene }
   */
  constructor(config, { route, index, proj, landscape, heightAt, city = () => null }) {
    this.C = { reachM: 48, cellM: 6, vergeM: 1.7, pathHalfM: 1.6, ...config };
    this.keep = { wood: .9, park: .42, unmapped: .2, shore: .8, row: 1, ...config.keep };
    this.views = { everyM: 120, lengthM: 34, keep: .05, ...config.views };
    this.turn = config.turn || [.3, .42, .28];
    this.route = route; this.index = index; this.L = landscape; this.heightAt = heightAt; this.city = city;
    this.stretches = (config.stretches || []).slice().sort((a, b) => a.fromM - b.fromM);
    this.end = route.turnIdx || route.dist.length - 1;
    const mix = config.mix || {};
    this.pick = { woods: picker(mix.woods || { beech: 3, redoak: 3, whiteash: 2, hickory: 1 }), shore: picker(mix.shore || { blackcherry: 3, willow: 2 }),
      tunnel: picker(mix.tunnel || mix.woods || { beech: 3, redoak: 2 }), row: picker(mix.row || { redoak: 2, whiteash: 1 }) };
    /** The grown species it plants (the engine's kit grows these: `rw_<name>`). */
    this.species = [...new Set(Object.values(mix).flatMap((m) => Object.keys(m)).concat(mix.woods ? [] : ['beech', 'redoak', 'whiteash', 'hickory', 'blackcherry', 'willow']))];
    this.stages = {};   // (variants per species: set when the engine's kit is grown — stylized-terrain.js)
    this.floor = config.floor ? new THREE.Color(config.floor) : null;
    this._raster((config.areas || []).map((a) => ({ ...a, pts: ringLocal(a.r, proj) })));
    this._waterSides();
    // the planted stretches' box (their line padded by the reach): a scatter tile outside it plants nothing
    const pad = this.C.reachM + 40; let bx0 = Infinity, bz0 = Infinity, bx1 = -Infinity, bz1 = -Infinity;
    for (const q of this.stretches) for (let s = q.fromM; s <= q.toM; s += 8) {
      const f = this._at(Math.min(s, q.toM)); bx0 = Math.min(bx0, f.x); bx1 = Math.max(bx1, f.x); bz0 = Math.min(bz0, f.z); bz1 = Math.max(bz1, f.z);
    }
    this.box = bx0 <= bx1 ? [bx0 - pad, bz0 - pad, bx1 + pad, bz1 + pad] : null;
  }

  // ---------------------------------------------------------------- the land, from the map
  _raster(areas) {
    const polys = areas.filter((a) => a.k !== 'row' && a.pts.length > 2);
    let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
    for (const a of polys) for (const p of a.pts) { x0 = Math.min(x0, p.x); x1 = Math.max(x1, p.x); z0 = Math.min(z0, p.z); z1 = Math.max(z1, p.z); }
    if (!polys.length) { this.grid = null; this.rows = []; return; }
    const nx = Math.ceil((x1 - x0) / GRID_M) + 1, nz = Math.ceil((z1 - z0) / GRID_M) + 1, g = new Uint8Array(nx * nz);
    // the park first, then wood and open by size (largest first: a clearing in a wood, a copse in a meadow win)
    const area = (pts) => { let s = 0; for (let i = 0; i < pts.length; i++) { const a = pts[i], b = pts[(i + 1) % pts.length]; s += a.x * b.z - b.x * a.z; } return Math.abs(s) / 2; };
    const order = polys.map((a) => ({ a, size: area(a.pts) })).sort((p, q) => (p.a.k === 'park') !== (q.a.k === 'park') ? (p.a.k === 'park' ? -1 : 1) : q.size - p.size);
    for (const { a } of order) {
      const code = a.k === 'open' ? OPEN : a.k === 'wood' ? WOOD : PARK, P = a.pts;
      let za = Infinity, zb = -Infinity; for (const p of P) { za = Math.min(za, p.z); zb = Math.max(zb, p.z); }
      for (let j = Math.max(0, Math.floor((za - z0) / GRID_M)); j <= Math.min(nz - 1, Math.ceil((zb - z0) / GRID_M)); j++) {
        const z = z0 + j * GRID_M, xs = [];
        for (let i = 0; i < P.length; i++) { const p = P[i], q = P[(i + 1) % P.length]; if ((p.z > z) !== (q.z > z)) xs.push(p.x + (z - p.z) * (q.x - p.x) / (q.z - p.z)); }
        xs.sort((u, v) => u - v);
        for (let k = 0; k + 1 < xs.length; k += 2) {
          const ia = Math.max(0, Math.ceil((xs[k] - x0) / GRID_M)), ib = Math.min(nx - 1, Math.floor((xs[k + 1] - x0) / GRID_M));
          g.fill(code, j * nx + ia, j * nx + ib + 1);
        }
      }
    }
    this.grid = { x0, z0, nx, nz, g };
    // tree rows: a tree every ~8 m along each
    this.rows = [];
    for (const a of areas) if (a.k === 'row') for (let i = 1; i < a.pts.length; i++) {
      const p = a.pts[i - 1], q = a.pts[i], len = Math.hypot(q.x - p.x, q.z - p.z);
      for (let t = h2(p.x, p.z) * 8; t < len; t += 7 + h2(p.x + t, p.z) * 2.5) this.rows.push({ x: p.x + (q.x - p.x) * t / len, z: p.z + (q.z - p.z) * t / len });
    }
  }

  /** The map's land at (x, z): 0 none, 1 open, 2 wood, 3 park. */
  classAt(x, z) {
    const G = this.grid; if (!G) return 0;
    const i = Math.round((x - G.x0) / GRID_M), j = Math.round((z - G.z0) / GRID_M);
    return i < 0 || j < 0 || i >= G.nx || j >= G.nz ? 0 : G.g[j * G.nx + i];
  }

  // ---------------------------------------------------------------- the route
  stretchAt(s) { for (const q of this.stretches) if (s >= q.fromM && s < q.toM) return q; return null; }
  /** True lateral distance to the outbound line near index i: { d, s, side (+1 left, −1 right) }. */
  _frame(x, z, i) {
    const X = this.index.xs, Z = this.index.zs, R = this.route.dist;
    let best = null;
    for (let k = Math.max(0, i - 2); k < Math.min(this.end, i + 2); k++) {
      const ax = X[k], az = Z[k], dx = X[k + 1] - ax, dz = Z[k + 1] - az, L2 = dx * dx + dz * dz || 1;
      const t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / L2));
      const ex = x - (ax + dx * t), ez = z - (az + dz * t), d = Math.hypot(ex, ez);
      if (!best || d < best.d) best = { d, s: R[k] + (R[k + 1] - R[k]) * t, side: dx * ez - dz * ex > 0 ? 1 : -1 };
    }
    return best;
  }
  _at(s) {
    const R = this.route.dist; let lo = 0, hi = this.end - 1;
    while (lo < hi) { const m = (lo + hi + 1) >> 1; if (R[m] <= s) lo = m; else hi = m - 1; }
    const X = this.index.xs, Z = this.index.zs, j = Math.min(lo + 1, this.end), t = (s - R[lo]) / ((R[j] - R[lo]) || 1);
    const dx = X[j] - X[lo], dz = Z[j] - Z[lo], l = Math.hypot(dx, dz) || 1;
    return { x: X[lo] + dx * t, z: Z[lo] + dz * t, fx: dx / l, fz: dz / l };
  }
  /** Which side the water lies on, every 8 m of the planted stretches (+1 left, −1 right, 0 none within 60 m). */
  _waterSides() {
    this.ws = new Map();
    const wet = (x, z) => (this.L.waterAt?.(x, z) || 0) > .35;
    for (const q of this.stretches) for (let s = q.fromM; s < q.toM; s += 8) {
      const f = this._at(s); let side = 0;
      for (const o of [6, 12, 20, 30, 42, 60]) {
        const l = wet(f.x - f.fz * o, f.z + f.fx * o), r = wet(f.x + f.fz * o, f.z - f.fx * o);
        if (l || r) { side = l && !r ? 1 : r && !l ? -1 : 0; break; }
      }
      this.ws.set(Math.floor(s / 8), side);
    }
  }
  waterSide(s) { return this.ws.get(Math.floor(s / 8)) || 0; }
  inView(s) {
    const V = this.views, k = Math.floor(s / V.everyM), at = k * V.everyM + h2(k, 3.3) * (V.everyM - V.lengthM);
    return s >= at && s < at + V.lengthM;
  }

  /** Is (x, z) inside the planted woods (for the crowd: spectators stand in the gaps, never in the woods)? */
  woodsAt(x, z) {
    const r = this.index.nearest(x, z, this.C.reachM + 12); if (!r || r.i > this.end) return false;
    const f = this._frame(x, z, r.i); if (!f) return false;
    const st = this.stretchAt(f.s); if (!st) return false;
    if (f.d < this._clearM(st, f.s) || f.d > this.C.reachM) return false;
    const c = this.classAt(x, z);
    if (c === OPEN) return false;
    if (this.waterSide(f.s) === f.side && this.inView(f.s)) return false;
    return c === WOOD || c === PARK || !!st.tunnel;
  }
  _clearM(st, s) {
    let v = st.vergeM ?? this.C.vergeM;
    for (const q of this.C.crowdVerge || []) if (s >= q.fromM && s < q.toM) v = Math.max(v, q.vergeM);
    return this.C.pathHalfM + v;
  }

  /** The woods' floor colour at (x, z), or null (the ground's own). */
  floorAt(x, z) {
    if (!this.floor) return null;
    const c = this.classAt(x, z);
    if (c !== WOOD) return null;
    const r = this.index.nearest(x, z, this.C.reachM + 30); if (!r || r.i > this.end) return null;
    const f = this._frame(x, z, r.i); if (!f || !this.stretchAt(f.s)) return null;
    // (not in a window onto the water: the bank's grass stays)
    return this.waterSide(f.s) === f.side && this.inView(f.s) ? null : this.floor;
  }

  /** [osn-v3] Does the stand plant at (x, z) — within a stretch's reach of the path (the town trees keep out)? */
  plantsAt(x, z) {
    const B = this.box; if (!B || x < B[0] || x > B[2] || z < B[1] || z > B[3]) return false;
    const r = this.index.nearest(x, z, this.C.reachM + 12); if (!r || r.i > this.end) return false;
    const f = this._frame(x, z, r.i); if (!f || f.d > this.C.reachM) return false;
    return !!this.stretchAt(f.s) && this.classAt(x, z) !== OPEN;
  }

  // ---------------------------------------------------------------- planting
  /** The trees for the scatter tile (cx, cz) of `size` m: tree-engine records. */
  tile(cx, cz, size) {
    const out = [], C = this.C, L = this.L, city = this.city?.();
    const x0 = cx * size, z0 = cz * size, n = Math.ceil(size / C.cellM);
    const B = this.box; if (!B || x0 > B[2] || x0 + size < B[0] || z0 > B[3] || z0 + size < B[1]) return out;   // (far from the woods' stretches)
    const ok = (x, z) => {
      if ((L.waterAt?.(x, z) || 0) > .25 || L.pondAt?.(x, z, 1.5)) return false;
      const lc = L.landAt?.(x, z); if (lc === 3 || lc === 4 || lc === 6 || lc === 9) return false;   // water, building, plaza, pond (0, the grid's unmapped ground, is not refused)
      if (L.onStreet?.(x, z, 1.2)) return false;
      if (city && (city.buildingNear?.(x, z, 2.5) || city.heroes?.covers?.(x, z, 3))) return false;
      return true;
    };
    for (let gj = 0; gj < n; gj++) for (let gi = 0; gi < n; gi++) {
      const bx = x0 + gi * C.cellM, bz = z0 + gj * C.cellM;
      const x = bx + h2(bx, bz, 1) * C.cellM, z = bz + h2(bx, bz, 2) * C.cellM;
      const r = this.index.nearest(x, z, C.reachM + 12); if (!r || r.i > this.end) continue;
      const f = this._frame(x, z, r.i); if (!f || f.d > C.reachM) continue;
      const st = this.stretchAt(f.s); if (!st) continue;
      const clear = this._clearM(st, f.s); if (f.d < clear) continue;
      const cls = this.classAt(x, z); if (cls === OPEN) continue;
      if (!ok(x, z)) continue;
      // the water's edge: the lake within ~6 m
      const shore = [[5, 0], [-5, 0], [0, 5], [0, -5]].some(([a, b]) => (L.waterAt?.(x + a, z + b) || 0) > .4);
      let p = cls === WOOD ? this.keep.wood : cls === PARK ? this.keep.park : st.tunnel ? this.keep.wood * .8 : this.keep.unmapped;
      if (st.tunnel && f.d < clear + 6) p = Math.max(p, .95);   // (the trees close by the path: the tunnel's walls)
      if (shore) p = Math.max(p, this.keep.shore);
      const ws = this.waterSide(f.s), wet = ws !== 0 && ws === f.side;
      if (wet && this.inView(f.s)) p *= this.views.keep;
      else if (wet && !shore) p *= .55;
      const k = h2(x, z, 5); if (k > p) continue;
      const sp = (shore ? this.pick.shore : st.tunnel ? this.pick.tunnel : this.pick.woods)(h2(x, z, 6));
      out.push(this._tree(x, z, sp, f, st, clear, shore));
    }
    for (const t of this.rows) {
      if (t.x < x0 || t.x >= x0 + size || t.z < z0 || t.z >= z0 + size) continue;
      const r = this.index.nearest(t.x, t.z, C.reachM + 40); if (!r || r.i > this.end) continue;
      const f = this._frame(t.x, t.z, r.i); if (!f) continue;
      const st = this.stretchAt(f.s); if (!st || f.d < this._clearM(st, f.s) || !ok(t.x, t.z)) continue;
      out.push(this._tree(t.x, t.z, this.pick.row(h2(t.x, t.z, 6)), f, st, 0, false));
    }
    return out;
  }

  _tree(x, z, sp, f, st, clear, shore) {
    const h = h2(x, z, 7), T = this.turn, u = h2(x, z, 8);
    // (green / turning / turned; the alders and willows by the water stay greener)
    const stage = shore ? (u < .6 ? 0 : 1) : u < T[0] ? 0 : u < T[0] + T[1] ? 1 : 2;
    let s = .78 + h * .28;   // (17–24 m: the grown models are 18–24 m at 1; old park beech and oak, not giants)
    const t = { x, y: this.heightAt(x, z) - .15, z, sp: `rw_${sp}`, v: Math.min(stage, (this.stages[sp] ?? 1) - 1), s, sy: s * (.94 + h2(x, z, 9) * .14), rot: h2(x, z, 10) * 6.283, ruled: true };
    if (f.d < 22) t.near = true;
    if (f.d > 30) t.deep = true;
    if (st.tunnel && f.d < clear + 7) {
      // leaning in over the path, a little bigger: the crowns meet over it
      const a = this._at(f.s), lean = .08 + h2(x, z, 11) * .07;
      t.lean = [a.fz * f.side * lean, -a.fx * f.side * lean];
      t.s *= 1.08; t.sy *= 1.06;
    }
    return t;
  }
}

function ringLocal(flat, proj) {
  const out = [];
  for (let i = 0; i + 1 < flat.length; i += 2) { const p = proj.toLocal(flat[i], flat[i + 1]); out.push({ x: p.x, z: p.z }); }
  return out;
}
