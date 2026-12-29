// Real coastal landform for the stylized renderer (the Big Sur hero map): the ground is the real
// elevation around the route (tools/build_terrain_grid.py → "bikefree-terrain-grid-1"), with the GPX road
// pressed into it, bridges over the real gorges, creeks traced down the real valley floors, and the
// shoreline (a signed distance to the sea) for surf, cliffs and planting.
// Pure functions — no three.js — so the QC sweep and tests can use it in Node.
import { sunkLanes } from './sunk-lane.js';
import { smoothstep } from '../core/random.js';
import { bedDrop } from '../core/road-bank.js';   // [monza]
import { makeGlasshousePads } from '../structures/glasshouse-pads.js';

const ROAD_HALF = 3.5;   // half the road width (pose.js ROAD_WIDTH / 2): overlooks start at the road edge

// rows of little-endian uint16 deltas: raw bytes (the binary grid, js/terrain-grid.js) or a base64 string
const decodeRows = (rows, rowLength) => {
  let bytes = rows;
  if (typeof rows === 'string') {
    const bin = typeof atob === 'function' ? atob(rows) : Buffer.from(rows, 'base64').toString('binary');
    bytes = new Uint8Array(bin.length);
    for (let k = 0; k < bin.length; k++) bytes[k] = bin.charCodeAt(k);
  }
  const out = new Uint16Array(bytes.length / 2);
  for (let k = 0, acc = 0; k < out.length; k++) {
    if (k % rowLength === 0) acc = 0;
    acc = (acc + (bytes[2 * k] | (bytes[2 * k + 1] << 8))) & 0xffff;
    out[k] = acc;
  }
  return out;
};

/** Decode once per data object (shared by the landscape, the renderer and the QC sweep). */
export function decodeTerrain(data, proj) {
  if (data._decoded?.proj === proj) return data._decoded;
  if (data.format !== 'bikefree-terrain-grid-1') throw new Error('Unsupported terrain data');
  const nw = proj.toLocal(data.north, data.west), se = proj.toLocal(data.south, data.east);
  const { base, scale } = data, C = data.coarse, F = data.fine, B = F.block, R = B + 1;
  const coarse = decodeRows(C.h, C.nx);
  const fine = decodeRows(F.h, R);
  const slot = new Int32Array(F.bnx * F.bny).fill(-1);
  F.blocks.forEach((b, k) => { slot[b] = k; });
  const sx = (F.nx - 1) / (se.x - nw.x), sz = (F.ny - 1) / (se.z - nw.z);   // fine cells per metre
  const coarseAt = (x, z) => {
    let u = (x - nw.x) * sx / C.step, v = (z - nw.z) * sz / C.step;
    u = Math.max(0, Math.min(C.nx - 1.001, u)); v = Math.max(0, Math.min(C.ny - 1.001, v));
    const i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j, n = C.nx, k = j * n + i;
    return base + scale * ((coarse[k] * (1 - a) + coarse[k + 1] * a) * (1 - b) + (coarse[k + n] * (1 - a) + coarse[k + n + 1] * a) * b);
  };
  const at = (x, z) => {
    const u = (x - nw.x) * sx, v = (z - nw.z) * sz;
    if (u >= 0 && v >= 0) {
      const bi = Math.floor(u / B), bj = Math.floor(v / B);
      if (bi < F.bnx && bj < F.bny) {
        const s = slot[bj * F.bnx + bi];
        if (s >= 0) {
          const lu = u - bi * B, lv = v - bj * B, i = Math.min(B - 1, Math.floor(lu)), j = Math.min(B - 1, Math.floor(lv));
          const a = lu - i, b = lv - j, k = s * R * R + j * R + i;
          return base + scale * ((fine[k] * (1 - a) + fine[k + 1] * a) * (1 - b) + (fine[k + R] * (1 - a) + fine[k + R + 1] * a) * b);
        }
      }
    }
    return coarseAt(x, z);
  };
  const decoded = { proj, at, coarseAt, x0: nw.x, z0: nw.z, x1: se.x, z1: se.z };
  Object.defineProperty(data, '_decoded', { value: decoded, enumerable: false, configurable: true });
  return decoded;
}

/** Signed distance to the shoreline (land +, sea −) on a raster, by a two-pass chamfer transform. */
function makeShoreField(at, x0, z0, x1, z1, cell) {
  const nx = Math.ceil((x1 - x0) / cell) + 1, nz = Math.ceil((z1 - z0) / cell) + 1;
  const land = new Uint8Array(nx * nz);
  for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) land[j * nx + i] = at(x0 + i * cell, z0 + j * cell) >= 0 ? 1 : 0;
  const BIG = 1e9;
  const pass = (inside) => {
    const d = new Float32Array(nx * nz);
    for (let k = 0; k < d.length; k++) d[k] = land[k] === inside ? BIG : 0;
    const a = cell, b = cell * Math.SQRT2;
    for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) {
      const k = j * nx + i; let v = d[k]; if (!v) continue;
      if (i > 0) v = Math.min(v, d[k - 1] + a);
      if (j > 0) { v = Math.min(v, d[k - nx] + a); if (i > 0) v = Math.min(v, d[k - nx - 1] + b); if (i < nx - 1) v = Math.min(v, d[k - nx + 1] + b); }
      d[k] = v;
    }
    for (let j = nz - 1; j >= 0; j--) for (let i = nx - 1; i >= 0; i--) {
      const k = j * nx + i; let v = d[k]; if (!v) continue;
      if (i < nx - 1) v = Math.min(v, d[k + 1] + a);
      if (j < nz - 1) { v = Math.min(v, d[k + nx] + a); if (i < nx - 1) v = Math.min(v, d[k + nx + 1] + b); if (i > 0) v = Math.min(v, d[k + nx - 1] + b); }
      d[k] = v;
    }
    return d;
  };
  const toSea = pass(1), toLand = pass(0);
  const field = new Float32Array(nx * nz);
  // half a cell either side of the boundary between a land and a sea sample
  for (let k = 0; k < field.length; k++) field[k] = land[k] ? toSea[k] - cell / 2 : -(toLand[k] - cell / 2);
  const sample = (x, z) => {
    let u = (x - x0) / cell, v = (z - z0) / cell;
    if (u < 0 || v < 0 || u > nx - 1 || v > nz - 1) return null;
    u = Math.min(nx - 1.001, u); v = Math.min(nz - 1.001, v);
    const i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j, k = j * nx + i;
    return (field[k] * (1 - a) + field[k + 1] * a) * (1 - b) + (field[k + nx] * (1 - a) + field[k + nx + 1] * a) * b;
  };
  return { nx, nz, x0, z0, cell, field, sample };
}

/** Nearest point on a polyline (with cumulative distance `s` on each point). */
function nearestOnLine(points, x, z) {
  let best = null, bd = Infinity;
  for (let i = 0; i < points.length - 1; i++) {
    const a = points[i], b = points[i + 1], dx = b.x - a.x, dz = b.z - a.z;
    const f = Math.max(0, Math.min(1, ((x - a.x) * dx + (z - a.z) * dz) / (dx * dx + dz * dz || 1)));
    const px = a.x + dx * f, pz = a.z + dz * f, d = Math.hypot(x - px, z - pz);
    if (d < bd) { bd = d; best = { d, i, f, s: a.s + (b.s - a.s) * f }; }
  }
  return best;
}

/** Lakes baked by tools/build_terrain_grid.py in "lakes" mode: a 20 m raster of lake ids, each lake at its own level. */
function decodeLakes(data, T) {
  const L = data.lakes;
  if (!L) return null;
  const ids = new Uint8Array(L.nx * L.ny);
  for (let r = 0, k = 0; r < L.rle.length; r += 2) { ids.fill(L.rle[r], k, k + L.rle[r + 1]); k += L.rle[r + 1]; }
  const dx = (T.x1 - T.x0) / (L.nx - 1), dz = (T.z1 - T.z0) / (L.ny - 1);
  const list = L.list.map((l) => ({ ...l }));
  const byId = new Map(list.map((l) => [l.id, l]));
  const idAt = (x, z) => {
    const i = Math.round((x - T.x0) / dx), j = Math.round((z - T.z0) / dz);
    return i < 0 || j < 0 || i >= L.nx || j >= L.ny ? 0 : ids[j * L.nx + i];
  };
  return { ids, nx: L.nx, ny: L.ny, dx, dz, x0: T.x0, z0: T.z0, list, byId, idAt, lakeAt: (x, z) => byId.get(idAt(x, z)) || null };
}

export function makeRealCoastLandscape(config, proj, index, route) {
  const T = decodeTerrain(config.terrainGrid, proj);
  // Inland mountains (Going-to-the-Sun): no sea; hydro-flattened lakes at their own levels instead
  const mountain = config.terrain === 'real-mountain';
  const lakes = mountain ? decodeLakes(config.terrainGrid, T) : null;
  // [italy, 15 Dec] config.sea: hills that run down to the sea (Liguria) — the mountain rules on land, the ground below 0 the sea
  const sea = mountain && !!config.sea;
  const end = route.turnIdx || route.dist.length - 1;
  const outbound = (i) => (i > end ? Math.max(0, 2 * end - i) : i);
  // Road height at (x, z) projected onto the route segment next to sample i (not a 10 m staircase).
  const BANKED = !!config.bankedTrack;
  const roadEle = (i, x, z) => {
    i = outbound(i);
    const j = i < end && (i === 0 || (x - index.xs[i]) * (index.xs[i + 1] - index.xs[i]) + (z - index.zs[i]) * (index.zs[i + 1] - index.zs[i]) > 0) ? i + 1 : i - 1;
    const dx = index.xs[j] - index.xs[i], dz = index.zs[j] - index.zs[i], l2 = dx * dx + dz * dz || 1;
    const t = Math.max(0, Math.min(1, ((x - index.xs[i]) * dx + (z - index.zs[i]) * dz) / l2));
    return route.ele[i] + (route.ele[j] - route.ele[i]) * t - (BANKED ? bedDrop(config, route.dist[i] + (route.dist[j] - route.dist[i]) * t) : 0);   // ([monza] under a banked track the land lies below the slab)
  };

  // ---- Bridges: spans of the road over real gorges ----
  const frameAt = (s) => {
    const i = Math.min(end - 1, Math.max(0, Math.floor(s / 10))), j = i + 1;
    const f = Math.max(0, Math.min(1, (s - route.dist[i]) / (route.dist[j] - route.dist[i] || 1)));
    const dx = index.xs[j] - index.xs[i], dz = index.zs[j] - index.zs[i], l = Math.hypot(dx, dz) || 1;
    return { x: index.xs[i] + dx * f, z: index.zs[i] + dz * f, y: route.ele[i] + (route.ele[j] - route.ele[i]) * f, fx: dx / l, fz: dz / l };
  };
  const bridges = (config.bridges || []).map((b) => {
    const mid = frameAt((b.fromM + b.toM) / 2);
    let floorY = Infinity;
    for (let s = b.fromM; s <= b.toM; s += 4) { const p = frameAt(s); floorY = Math.min(floorY, T.at(p.x, p.z)); }
    return { ...b, ...mid, s: (b.fromM + b.toM) / 2, span: b.toM - b.fromM, depth: mid.y - floorY, floorY,
      asset: 'arch-bridge', slope: 0 };
  });
  const spanWeight = (s) => {
    let w = 0;
    // the carve-out fades over the last 12 m of deck, so the abutments meet the ground
    for (const b of bridges) w = Math.max(w, smoothstep(b.fromM - 2, b.fromM + 12, s) * (1 - smoothstep(b.toM - 12, b.toM + 2, s)));
    return w;
  };
  const bridgeOfS = (s, margin = 0) => bridges.find((b) => s > b.fromM - margin && s < b.toM + margin);
  // a structure that only stands on one side (the Triple Arches carry the valley half of the road): carve that side only
  const sideOf = (i, x, z) => { i = outbound(i); const j = Math.min(end, i + 1), k = Math.max(0, j - 1); const fx = index.xs[j] - index.xs[k], fz = index.zs[j] - index.zs[k]; return Math.sign((x - index.xs[i]) * -fz + (z - index.zs[i]) * fx) || 1; };
  const bridgeAt = (x, z, margin = 0) => {
    const hit = index.nearest(x, z, 30);
    return hit ? bridgeOfS(route.dist[outbound(hit.i)], margin) || null : null;
  };

  // ---- Creeks: traced down (and up) the real valley floor from the deepest point under each bridge ----
  const trace = (x, z, dir, length, downhill) => {
    const pts = [{ x, z }];
    let px = x, pz = z, ax = dir.x, az = dir.z;
    for (let walked = 0; walked < length; walked += 12) {
      let best = null;
      for (let k = -6; k <= 6; k++) {
        const a = Math.atan2(az, ax) + k * Math.PI / 18, cx = px + Math.cos(a) * 12, cz = pz + Math.sin(a) * 12;
        const h = T.at(cx, cz) + Math.abs(k) * .05;
        if (!best || h < best.h) best = { x: cx, z: cz, h };
      }
      ax = best.x - px; az = best.z - pz; const l = Math.hypot(ax, az); ax /= l; az /= l;
      px = best.x; pz = best.z; pts.push({ x: px, z: pz });
      if (downhill && (mountain ? !!lakes?.idAt(best.x, best.z) : best.h < -.5)) break;
    }
    return pts;
  };
  const creeks = [];
  for (const b of bridges) {
    if (!b.creek) continue;
    let low = null;
    for (let s = b.fromM; s <= b.toM; s += 3) { const p = frameAt(s); const h = T.at(p.x, p.z); if (!low || h < low.h) low = { ...p, h }; }
    // downstream: whichever side of the road the ground falls away to
    const rx = -low.fz, rz = low.fx, side = T.at(low.x + rx * 40, low.z + rz * 40) < T.at(low.x - rx * 40, low.z - rz * 40) ? 1 : -1;
    const down = trace(low.x, low.z, { x: rx * side, z: rz * side }, 1600, true);
    const up = trace(low.x, low.z, { x: -rx * side, z: -rz * side }, b.creek.upstreamM || 450, false);
    let pts = [...up.reverse(), ...down.slice(1)];
    // cut out loops (the up- and down-stream traces can double back over each other): overlapping
    // water ribbons flicker
    for (let i = 0; i < pts.length; i++) {
      for (let j = pts.length - 1; j > i + 2; j--) {
        if (Math.hypot(pts[j].x - pts[i].x, pts[j].z - pts[i].z) < 14) { pts = [...pts.slice(0, i + 1), ...pts.slice(j + 1)]; break; }
      }
    }
    // ([pico, 13 Dec] the Río Pance's traces ran back to the bridge in its valley and the loop cut left one point: drawing
    //  that creek threw, which stopped the rest of the scene's build. A creek that collapses like that is drawn straight
    //  across the road at the bridge's low point instead, 12 m steps from 80 m upstream to 160 m downstream)
    if (pts.length < 4) { pts = []; for (let d = -80; d <= 160; d += 12) pts.push({ x: low.x + rx * side * d, z: low.z + rz * side * d }); }
    const underIdx = pts.reduce((best, p, k) => (Math.hypot(p.x - low.x, p.z - low.z) < Math.hypot(pts[best].x - low.x, pts[best].z - low.z) ? k : best), 0);
    // smooth the path, measure it, and give it a water level that only ever falls downstream
    for (let pass = 0; pass < 3; pass++) for (let k = 1; k < pts.length - 1; k++) {
      pts[k] = { x: (pts[k - 1].x + pts[k].x * 2 + pts[k + 1].x) / 4, z: (pts[k - 1].z + pts[k].z * 2 + pts[k + 1].z) / 4 };
    }
    let s = 0;
    pts.forEach((p, k) => { if (k) s += Math.hypot(p.x - pts[k - 1].x, p.z - pts[k - 1].z); p.s = s; });
    const levels = pts.map((p) => T.at(p.x, p.z));
    for (let k = 1; k < levels.length; k++) levels[k] = Math.min(levels[k], levels[k - 1] - .02);
    const mouthIdx = mountain ? pts.findIndex((p) => lakes?.idAt(p.x, p.z)) : levels.findIndex((h) => h < .4);
    const last = mouthIdx > 0 ? mouthIdx : pts.length - 1;
    for (let k = 0; k <= last; k++) pts[k].y = Math.max(.13, levels[k] + .25);
    const ptsCut = pts.slice(0, last + 1);
    const bridgeS = ptsCut[Math.min(underIdx, ptsCut.length - 1)].s;
    for (const p of ptsCut) p.s -= bridgeS;   // t = 0 under the bridge, upstream negative
    const at = (t) => {
      let k = 0; while (k < ptsCut.length - 2 && ptsCut[k + 1].s < t) k++;
      const a = ptsCut[k], c = ptsCut[k + 1], f = Math.max(0, Math.min(1, (t - a.s) / (c.s - a.s || 1)));
      return { x: a.x + (c.x - a.x) * f, z: a.z + (c.z - a.z) * f, y: a.y + (c.y - a.y) * f };
    };
    const xs = ptsCut.map((p) => p.x), zs = ptsCut.map((p) => p.z), width = b.creek.widthM || 4;
    creeks.push({ name: b.creek.name, bridge: b, width, points: ptsCut, start: ptsCut[0].s, mouth: ptsCut.at(-1).s,
      positionAt: (t) => at(t), waterAt: (t) => at(t).y,
      box: [Math.min(...xs) - 20, Math.min(...zs) - 20, Math.max(...xs) + 20, Math.max(...zs) + 20] });
  }
  // ---- Streams: a creek that runs beside the road along a valley floor (McDonald Creek), found by
  //      walking the road and taking the lowest ground to one side; registered as a creek ----
  for (const st of config.streams || []) {
    const raw = [];
    let side = 0;
    // ([peru-bolivia] path: [[lat, lon], …] downstream — a river as mapped, beside the road or under its bridge)
    if (st.path) { const L = st.path.map(([a, o]) => proj.toLocal(a, o)); L.forEach((p, k) => { if (!k) return raw.push({ x: p.x, z: p.z }); const q = L[k - 1], n = Math.max(1, Math.round(Math.hypot(p.x - q.x, p.z - q.z) / 14)); for (let j = 1; j <= n; j++) raw.push({ x: q.x + (p.x - q.x) * j / n, z: q.z + (p.z - q.z) * j / n }); }); }
    else for (let s = st.toM; s >= st.fromM; s -= 25) {   // downstream: the road climbs, the water falls
      const p = frameAt(s);
      let best = null;
      for (const sd of side ? [side] : [-1, 1]) for (let o = st.minRoadM ?? 18; o <= (st.searchM ?? 160); o += 6) {
        const x = p.x - p.fz * sd * o, z = p.z + p.fx * sd * o, h = T.at(x, z) + o * .004;
        if (!best || h < best.h) best = { x, z, h, sd };
      }
      side ||= best.sd;
      raw.push({ x: best.x, z: best.z });
    }
    let pts = raw;
    for (let pass = 0; pass < 4; pass++) for (let k = 1; k < pts.length - 1; k++) {
      pts[k] = { x: (pts[k - 1].x + pts[k].x * 2 + pts[k + 1].x) / 4, z: (pts[k - 1].z + pts[k].z * 2 + pts[k + 1].z) / 4 };
    }
    // keep clear of the road
    for (const p of pts) { const hit = index.nearest(p.x, p.z, (st.minRoadM ?? 18)); if (hit && !(st.path && (!st.minRoadM || bridgeOfS(route.dist[outbound(hit.i)], 30)))) { const dx = p.x - index.xs[hit.i], dz = p.z - index.zs[hit.i], d = Math.hypot(dx, dz) || 1, k = (st.minRoadM ?? 18) / d; p.x = index.xs[hit.i] + dx * k; p.z = index.zs[hit.i] + dz * k; } }
    let sAcc = 0;
    pts.forEach((p, k) => { if (k) sAcc += Math.hypot(p.x - pts[k - 1].x, p.z - pts[k - 1].z); p.s = sAcc; });
    const levels = pts.map((p) => T.at(p.x, p.z));
    if (st.path) for (let k = 0; k < pts.length; k++) { const hit = index.nearest(pts[k].x, pts[k].z, 90); if (hit) levels[k] = Math.min(levels[k], roadEle(hit.i, pts[k].x, pts[k].z) - (st.belowRoadM ?? 3)); }
    if (st.cutM) for (let k = 0; k < levels.length; k++) { const a = pts[Math.max(0, k - 1)], b = pts[Math.min(pts.length - 1, k + 1)], l = Math.hypot(b.x - a.x, b.z - a.z) || 1, o = (st.widthM || 10) / 2 + 2.5, nx = -(b.z - a.z) / l * o, nz = (b.x - a.x) / l * o; levels[k] = Math.min(levels[k], ...[-1, 0, 1].map((q) => T.at(pts[k].x + nx * q, pts[k].z + nz * q))) - st.cutM; }      // [hardknott, second round] a beck lies in a bed of its own, so deep under the grass on both sides
    for (let k = 1; k < levels.length; k++) levels[k] = Math.min(levels[k], levels[k - 1] - .02);
    if (st.levelM != null) levels.fill(st.levelM - .25);      // [Erie Canal, 24 Dec 2026] a canal: its water lies at one height from end to end, between banks where the land is lower
    pts.forEach((p, k) => { p.y = levels[k] + .25; });
    const at = (t) => {
      let k = 0; while (k < pts.length - 2 && pts[k + 1].s < t) k++;
      const a = pts[k], c = pts[k + 1], f = Math.max(0, Math.min(1, (t - a.s) / (c.s - a.s || 1)));
      return { x: a.x + (c.x - a.x) * f, z: a.z + (c.z - a.z) * f, y: a.y + (c.y - a.y) * f };
    };
    const xs = pts.map((p) => p.x), zs = pts.map((p) => p.z), width = st.widthM || 10;
    creeks.push({ name: st.name, stream: st, bedM: st.path ? st.bedM ?? 2 : undefined, color: st.color, width, points: pts, start: 0, mouth: pts.at(-1).s,
      positionAt: (t) => at(t), waterAt: (t) => at(t).y,
      box: [Math.min(...xs) - 20, Math.min(...zs) - 20, Math.max(...xs) + 20, Math.max(...zs) + 20] });
  }
  // a coarse grid of each creek's segments, so a lookup tests a few segments instead of the whole creek
  const CG = 48;
  for (const c of creeks) {
    c.grid = new Map();
    const pad = c.width / 2 + 14;
    for (let i = 0; i < c.points.length - 1; i++) {
      const a = c.points[i], b = c.points[i + 1];
      for (let gx = Math.floor((Math.min(a.x, b.x) - pad) / CG); gx <= Math.floor((Math.max(a.x, b.x) + pad) / CG); gx++)
        for (let gz = Math.floor((Math.min(a.z, b.z) - pad) / CG); gz <= Math.floor((Math.max(a.z, b.z) + pad) / CG); gz++) {
          const k = gx * 100003 + gz; (c.grid.get(k) || c.grid.set(k, []).get(k)).push(i);
        }
    }
  }
  const nearestInGrid = (c, x, z) => {
    const list = c.grid.get(Math.floor(x / CG) * 100003 + Math.floor(z / CG));
    if (!list) return null;
    let best = null, bd = Infinity;
    for (const i of list) {
      const a = c.points[i], b = c.points[i + 1], dx = b.x - a.x, dz = b.z - a.z;
      const f = Math.max(0, Math.min(1, ((x - a.x) * dx + (z - a.z) * dz) / (dx * dx + dz * dz || 1)));
      const d = Math.hypot(x - a.x - dx * f, z - a.z - dz * f);
      if (d < bd) { bd = d; best = { d, i, f, s: a.s + (b.s - a.s) * f }; }
    }
    return best;
  };
  const creekHit = (x, z, pad) => {
    for (const c of creeks) {
      if (x < c.box[0] || z < c.box[1] || x > c.box[2] || z > c.box[3]) continue;
      const hit = nearestInGrid(c, x, z);
      if (hit && hit.d < c.width / 2 + pad) return { creek: c, hit };
    }
    return null;
  };
  const creekAt = (x, z) => creekHit(x, z, 1)?.creek || null;

  // ---- Shoreline field around the route ----
  let minX = Infinity, minZ = Infinity, maxX = -Infinity, maxZ = -Infinity;
  for (let i = 0; i <= end; i++) { minX = Math.min(minX, index.xs[i]); maxX = Math.max(maxX, index.xs[i]); minZ = Math.min(minZ, index.zs[i]); maxZ = Math.max(maxZ, index.zs[i]); }
  const pad = config.shorePadM ?? 3500;
  // (mountain: the shore of the lakes — positive on land, negative on the water)
  // ([hh dam] a lake cell under the road where the road runs well above that lake — on fill, off a bridge: the ground is
  //  pressed up to the road there (heightAt), so it's land. A road at the water's level stays in the lake, for QC.)
  const causeway = (x, z, level) => {
    const hit = index.nearest(x, z, 12);
    return !!hit && !bridgeOfS(route.dist[outbound(hit.i)], 2) && roadEle(hit.i, x, z) - level > 3;
  };
  const landAt = mountain ? (x, z) => { if (sea && T.at(x, z) < 0) return -1; const lk = lakes?.lakeAt(x, z); return !lk || causeway(x, z, lk.level) ? 1 : -1; } : T.at;
  const shore = makeShoreField(landAt, Math.max(T.x0, minX - pad), Math.max(T.z0, minZ - pad), Math.min(T.x1, maxX + pad), Math.min(T.z1, maxZ + pad), config.shoreCellM ?? 16);
  const inlandAt = (x, z) => shore.sample(x, z) ?? (landAt(x, z) >= 0 ? 4000 : -4000);

  // ---- Overlooks: the ground is levelled under each gravel pad (filled or cut), easing out over 12 m ----
  const pads = (config.lookouts || []).map((l) => {
    const side = l.side === 'inland' ? -1 : 1, w = l.widthM || 10, len = l.lengthM || 32, f = frameAt(l.atM);
    const rx = -f.fz * side, rz = f.fx * side, off = ROAD_HALF + w / 2;
    return { x: f.x + rx * off, z: f.z + rz * off, fx: f.fx, fz: f.fz, hw: w / 2, hl: len / 2, s: l.atM };
  });
  const glass = config.glasshouses?.length ? makeGlasshousePads(config, proj, route, index) : null;      // [pittsburgh showcase, 22 Dec 2026] level ground under a conservatory
  const padAt = (x, z, h) => {
    for (const p of pads) {
      const u = (x - p.x) * p.fx + (z - p.z) * p.fz, v = (x - p.x) * -p.fz + (z - p.z) * p.fx;
      const d = Math.hypot(Math.max(Math.abs(u) - p.hl, 0), Math.max(Math.abs(v) - p.hw, 0));
      // level with the road beside it (the pad follows the road's grade)
      if (d < 12) h += (frameAt(p.s + Math.max(-p.hl, Math.min(p.hl, u))).y - .6 - h) * (1 - smoothstep(0, 12, d));
    }
    return h;
  };

  // ([route polish, 18 Dec] the top of a lookout's pad at a place, or null off them: the ground under it lies 60 cm lower, and people and
  //  sheep stood in the asphalt to their knees)
  const padTopAt = (x, z) => {
    for (const p of pads) {
      const u = (x - p.x) * p.fx + (z - p.z) * p.fz, v = (x - p.x) * -p.fz + (z - p.z) * p.fx;
      if (Math.abs(u) < p.hl && Math.abs(v) < p.hw + .1) return frameAt(p.s + u).y + .1;
    }
    return null;
  };

  // ---- Built sites (lodges, visitor centres, parking): level pads easing out over 14 m ----
  const sites = (config.sites || []).map((t) => {
    const p = proj.toLocal(t.lat, t.lon), a = (t.angle ?? 0) * Math.PI / 180;
    const hit = index.nearest(p.x, p.z, 600);
    return { ...t, ...p, ca: Math.cos(a), sa: Math.sin(a), hw: t.widthM / 2, hl: t.lengthM / 2,
      level: t.levelM ?? (t.atRoad && hit ? route.ele[outbound(hit.i)] - .25 : T.at(p.x, p.z)) };
  });
  const siteAt = (x, z, h) => {
    for (const t of sites) {
      const u = (x - t.x) * t.ca + (z - t.z) * t.sa, v = -(x - t.x) * t.sa + (z - t.z) * t.ca;
      const d = Math.hypot(Math.max(Math.abs(u) - t.hl, 0), Math.max(Math.abs(v) - t.hw, 0));
      if (d < 14) h += (t.level - h) * (1 - smoothstep(0, 14, d));
    }
    return h;
  };
  // ---- Islands in the lakes (Wild Goose Island): a low rocky mound ----
  const islands = (config.lakeIslands || []).map((l) => ({ ...l, ...proj.toLocal(l.lat, l.lon), a: (l.angle || 0) * Math.PI / 180 }));
  const islandAt = (x, z, h) => {
    for (const l of islands) {
      const dx = x - l.x, dz = z - l.z, u = dx * Math.cos(l.a) + dz * Math.sin(l.a), v = -dx * Math.sin(l.a) + dz * Math.cos(l.a);
      const r = Math.hypot(u / (l.lengthM / 2), v / (l.widthM / 2));
      if (r < 1.6) h = Math.max(h, (lakes?.lakeAt(l.x, l.z)?.level ?? h) - 3 + (l.heightM + 3) * Math.pow(Math.max(0, 1 - (r / 1.6) ** 2), .55));
    }
    return h;
  };
  const islandHit = (x, z) => islands.some((l) => { const dx = x - l.x, dz = z - l.z; const u = dx * Math.cos(l.a) + dz * Math.sin(l.a), v = -dx * Math.sin(l.a) + dz * Math.cos(l.a); return Math.hypot(u / (l.lengthM / 2), v / (l.widthM / 2)) < 1.25; });
  // ---- Glaciers: ice in the cirques, ragged at the edges and only above its terminus ----
  const glaciers = (config.glaciers || []).map((g) => { const p = proj.toLocal(g.lat, g.lon); return { ...g, ...p, base: T.at(p.x, p.z) - (g.dropM ?? 120), a: (g.angle || 0) * Math.PI / 180 }; });
  const glacierAt = (x, z) => {
    let k = 0;
    for (const g of glaciers) {
      const dx = x - g.x, dz = z - g.z;
      if (Math.abs(dx) > g.radiusM * 2 || Math.abs(dz) > g.radiusM * 2) continue;
      const u = dx * Math.cos(g.a) + dz * Math.sin(g.a), v = -dx * Math.sin(g.a) + dz * Math.cos(g.a);
      const n = Math.sin(x / 53 + Math.sin(z / 71) * 2) * .12 + Math.sin(z / 37 - x / 91) * .08;
      const r = Math.hypot(u / g.radiusM, v / (g.radiusM * (g.aspect || .6))) + n;
      const h = T.at(x, z);
      k = Math.max(k, (1 - smoothstep(.75, 1, r)) * smoothstep(g.base - 20, g.base + 40, h));
    }
    return k;
  };

  // ---- Burns: old fire scars (silver snags, fireweed), ragged-edged ellipses ----
  const burns = (config.burns || []).map((b) => { const p = proj.toLocal(b.lat, b.lon); return { ...b, ...p, a: (b.angle || 0) * Math.PI / 180 }; });
  const burnAt = (x, z) => {
    let k = 0;
    for (const b of burns) {
      const dx = x - b.x, dz = z - b.z, L2 = b.lengthM / 2, W2 = b.widthM / 2;
      if (Math.abs(dx) > L2 * 1.3 + W2 && Math.abs(dz) > L2 * 1.3 + W2) continue;
      const u = dx * Math.cos(b.a) + dz * Math.sin(b.a), v = -dx * Math.sin(b.a) + dz * Math.cos(b.a);
      const n = Math.sin(x / 71 + Math.sin(z / 97) * 2) * .14 + Math.sin(z / 43 - x / 59) * .08;
      k = Math.max(k, 1 - smoothstep(.8, 1, Math.hypot(u / L2, v / W2) + n));
    }
    return k;
  };

  // ---- Height ----
  const baseHeight = (x, z) => T.at(x, z);
  // lake beds: shallows near the shore deepening to 14 m; a low lip just above the water on land
  const lakeBed = (x, z, h) => {
    const d = shore.sample(x, z);
    if (d == null || d > (config.lipReachM ?? 40)) return h;
    if (sea && T.at(x, z) < 1) return h;
    const lake = lakes.lakeAt(x, z) || (d > 0 ? nearLake(x, z) : null);
    if (!lake) return h;
    // (the bank is lifted clear of the water — but ground far below the lake's level is a gorge beyond a dam, not a
    //  bank: [hh dam] the river's gorge under O'Shaughnessy Dam had been lifted to a shelf at the reservoir's level)
    return d < 0 ? Math.min(h, lake.level - Math.min(14, .6 - d * .12)) : h < lake.level - 8 ? h : Math.max(h, lake.level + .35 + d * (config.lipSlope ?? .04));
  };
  const nearLake = (x, z) => {
    for (const r of [14, 26, 40]) for (let k = 0; k < 8; k++) { const l = lakes.lakeAt(x + Math.cos(k * .785) * r, z + Math.sin(k * .785) * r); if (l) return l; }
    return null;
  };
  // Hairpins (Alpe d'Huez, Col du Noyer): where another leg of the road passes within reach, the ground between
  // the two legs is a straight bank from one road's edge to the other's, not two carves fighting over the slope.
  // partners[i]: samples of the other legs (more than 80 m further along the road) within 40 m of sample i.
  // Opt-in by the scene field "switchbacks" (routes built before it keep their ground exactly).
  const partners = mountain && config.switchbacks ? (() => {
    const CELL = 40, grid = new Map(), out = new Array(end + 1);
    for (let i = 0; i <= end; i++) { const k = `${Math.floor(index.xs[i] / CELL)},${Math.floor(index.zs[i] / CELL)}`; (grid.get(k) || grid.set(k, []).get(k)).push(i); }
    let any = false;
    for (let i = 0; i <= end; i++) {
      const cx = Math.floor(index.xs[i] / CELL), cz = Math.floor(index.zs[i] / CELL);
      let list = null;
      for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) for (const j of grid.get(`${cx + dx},${cz + dz}`) || []) {
        if (Math.abs(route.dist[j] - route.dist[i]) < 80) continue;
        if (Math.hypot(index.xs[j] - index.xs[i], index.zs[j] - index.zs[i]) < 40) (list ||= []).push(j);
      }
      if (list) { out[i] = list; any = true; }
    }
    return any ? out : null;
  })() : null;
  // On a tight bend the inside of the turn is near both sides of it, one higher than the other: the ground
  // there sits at the lower side's level (a 6 m ground mesh would otherwise lift through the lower road's edge).
  const sampleGrid = partners ? (() => {
    const g = new Map();
    for (let i = 0; i <= end; i++) { const k = `${Math.floor(index.xs[i] / 20)},${Math.floor(index.zs[i] / 20)}`; (g.get(k) || g.set(k, []).get(k)).push(i); }
    return g;
  })() : null;
  // where it matters: samples on a tight turn (the road reverses within ±40 m) or with another leg near
  const bendy = partners ? (() => {
    const out = new Uint8Array(end + 1), dir = (a, b) => Math.atan2(index.zs[b] - index.zs[a], index.xs[b] - index.xs[a]);
    for (let i = 4; i <= end - 4; i++) {
      let t = Math.abs(dir(i - 4, i - 2) - dir(i + 2, i + 4)); if (t > Math.PI) t = 2 * Math.PI - t;
      if (t > 1.6 || partners[i]) for (let k = Math.max(0, i - 3); k <= Math.min(end, i + 3); k++) out[k] = 1;
    }
    return out;
  })() : null;
  // ground patches that hold such a stretch are drawn finer (stylized-terrain.js, groundMesh.fineCells)
  // [peru-bolivia, 15 Dec] a road cut into a cliff (scene "ledge": [{ fromM, toM, benchM, wall, wallM, drop, dropM }], the Yungas
  // road): its bench ends at the road's edge: above it the cut rises `wall` m per m (to wallM), below it the ground falls `drop` m per
  // m (to dropM) before both meet the mountain again. Which side is which is read off the mountain, eased along the road; where
  // neither side stands clear of the other the ordinary shoulder stays.
  const ledges = mountain && config.ledge?.length ? config.ledge : null;
  const ledgeSide = ledges ? (() => {
    const raw = new Float32Array(end + 1), out = new Float32Array(end + 1);
    for (let i = 0; i <= end; i++) {
      const a = Math.max(0, i - 2), b = Math.min(end, i + 2), fx = index.xs[b] - index.xs[a], fz = index.zs[b] - index.zs[a], l = Math.hypot(fx, fz) || 1, rx = -fz / l, rz = fx / l;
      let d = 0; for (const r of [16, 26, 38]) d += T.at(index.xs[i] + rx * r, index.zs[i] + rz * r) - T.at(index.xs[i] - rx * r, index.zs[i] - rz * r);
      raw[i] = Math.max(-1, Math.min(1, d / 3 / 14));
    }
    for (let i = 0; i <= end; i++) { let t = 0, n = 0; for (let k = Math.max(0, i - 4); k <= Math.min(end, i + 4); k++) { t += raw[k]; n++; } out[i] = t / n; }
    return out;   // (+: the hill is on (-fz, fx)'s side)
  })() : null;
  const ledgeAt = (x, z, i, s, d, road, natural, pressed) => {
    const g = ledges.find((q) => s >= q.fromM && s <= q.toM); if (!g) return pressed;
    const a = Math.max(0, i - 1), b = Math.min(end, i + 1), fx = index.xs[b] - index.xs[a], fz = index.zs[b] - index.zs[a], l = Math.hypot(fx, fz) || 1;
    const lat = (-(x - index.xs[i]) * fz + (z - index.zs[i]) * fx) / l, e = ledgeSide[i] * (lat < 0 ? -1 : 1);
    let k = smoothstep(.14, .4, Math.abs(ledgeSide[i])) * smoothstep(0, 30, s - g.fromM) * smoothstep(0, 30, g.toM - s); const bench = e > 0 ? g.benchM ?? 5 : g.outM ?? g.benchM ?? 5, off = Math.max(0, d - bench);   // ([deathroad treatment] outM: how far the bench reaches on the falling side; backM: where the mountain takes over again; even: no ribs in it; soft: [[fromM, toM], …] the falling side left as the mountain has it)
    if (g.off) for (const [a, b] of g.off) k *= 1 - Math.min(smoothstep(a - 25, a, s), 1 - smoothstep(b, b + 25, s));      // (off: [[fromM, toM], …] both sides so)
    if (g.soft && e <= 0) for (const [a, b] of g.soft) k *= 1 - Math.min(smoothstep(a - 25, a, s), 1 - smoothstep(b, b + 25, s));
    if (k <= 0) return pressed;
    const back = smoothstep(g.backM?.[0] ?? 20, g.backM?.[1] ?? 34, d);
    // (buttresses, gullies and broken ledges: the cut's slope and the drop's vary along the road)
    const n = g.even ? .5 : .5 + .3 * Math.sin(s / 7.3 + Math.sin(s / 23) * 2.1) + .2 * Math.sin(s / 2.9 + x * .05), bump = g.even ? 0 : Math.sin(x * .41 + Math.sin(z * .23) * 1.7) * Math.sin(z * .37) * Math.min(1.3, off * .35);
    const want = e > 0 ? Math.max(natural, road + Math.min(g.wallM ?? 12, off * (g.wall ?? 1.9) * (.62 + .7 * n)) + bump) : Math.min(natural, road - Math.min(g.dropM ?? 16, off * (g.drop ?? 1.6) * (.75 + .5 * n)) + bump * .6);
    const y = d < bench ? road : Math.max(road - off * 2.8, Math.min(road + off * 2.3, want + (natural - want) * back));   // (never sheerer than the ground mesh can stand: a 60 m face at the road's edge closed over it)
    return pressed + (y - pressed) * k;
  };
  // [amalfi treatment, 24 Dec 2026] a house let into a cliff beside the road (scene "niches": [{ atM, side, halfM, deepM }]): the ground is level with the road from its edge to deepM, halfM each way along it, and the rock stands up straight behind and beside it
  const niches = mountain && config.niches?.length ? config.niches.map((q) => ({ halfM: 13, deepM: 21, ...q, sg: q.side === 'left' ? -1 : 1 })) : null;
  const nicheAt = (x, z, i, s, d, road, h) => {
    for (const q of niches) {
      if (d < 4.5 || d > q.deepM + 3 || Math.abs(s - q.atM) > q.halfM + 14) continue; const f = frameAt(q.atM), u = (x - f.x) * f.fx + (z - f.z) * f.fz, v = ((z - f.z) * f.fx - (x - f.x) * f.fz) * q.sg; if (v < 3) continue;
      const k = (1 - smoothstep(q.halfM, q.halfM + 2.2, Math.abs(u))) * (1 - smoothstep(q.deepM, q.deepM + 2.5, v)); if (k > 0) h += (Math.min(h, road + .35) - h) * k;
    }
    return h;
  };
  const fineRoad = mountain && config.groundMesh?.fineRoad;   // [peru-bolivia] the ground beside the whole road drawn finer
  const worn = mountain && config.sunkLanes?.length ? config.sunkLanes : null;   // [flanders treatment] (the banks of a sunken lane too)
  const fineCells = bendy || ledges || fineRoad || worn ? (() => {
    const set = new Set();
    if (worn) for (let i = 0; i <= end; i++) if (worn.some((q) => route.dist[i] >= q.fromM - 20 && route.dist[i] <= q.toM + 20)) for (const dx of [-14, 14]) for (const dz of [-14, 14]) set.add(`${Math.floor((index.xs[i] + dx) / 96)},${Math.floor((index.zs[i] + dz) / 96)}`);
    if (ledges || fineRoad) for (let i = 0; i <= end; i++) if (fineRoad || ledges.some((q) => route.dist[i] >= q.fromM && route.dist[i] <= q.toM)) for (const dx of [-14, 14]) for (const dz of [-14, 14]) set.add(`${Math.floor((index.xs[i] + dx) / 96)},${Math.floor((index.zs[i] + dz) / 96)}`);
    if (!bendy) return set;
    for (let i = 0; i <= end; i++) if (bendy[i]) for (const dx of [-30, 0, 30]) for (const dz of [-30, 0, 30]) set.add(`${Math.floor((index.xs[i] + dx) / 96)},${Math.floor((index.zs[i] + dz) / 96)}`);
    return set;
  })() : null;
  const lowestRoad = (x, z, hit) => {
    let low = roadEle(hit.i, x, z);
    // on this road's own surface, only another road surface under the same point lowers it (a hairpin wall,
    // hairpin-walls.js, stands at the edge); off it, the lower road's level holds a mesh cell out from that edge
    const reach = segDist(outbound(hit.i), x, z) <= ROAD_SURF ? ROAD_SURF : LOW_REACH;
    const cx = Math.floor(x / 20), cz = Math.floor(z / 20);
    for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) for (const j of sampleGrid.get(`${cx + dx},${cz + dz}`) || []) {
      if (Math.abs(index.xs[j] - x) > LOW_REACH + 6 || Math.abs(index.zs[j] - z) > LOW_REACH + 6) continue;
      // only where (x, z) lies square beside one of j's segments: a point a few metres past the end of a
      // segment is the same leg carrying on (on a 10 % climb that end sits ~1 m lower), not another leg below
      for (const k of [j - 1, j]) {
        if (k < 0 || k >= end) continue;
        const ax = index.xs[k], az = index.zs[k], dx = index.xs[k + 1] - ax, dz = index.zs[k + 1] - az, l2 = dx * dx + dz * dz || 1;
        const t = ((x - ax) * dx + (z - az) * dz) / l2;
        if (t < 0 || t > 1 || Math.hypot(ax + dx * t - x, az + dz * t - z) >= reach) continue;
        low = Math.min(low, route.ele[k] + (route.ele[k + 1] - route.ele[k]) * t);
      }
    }
    return low;
  };
  // distance from (x, z) to the drawn road beside sample j (its two segments), not to the 10 m sample itself
  const segDist = (j, x, z) => {
    let best = Infinity;
    for (const k of [j - 1, j]) {
      if (k < 0 || k >= end) continue;
      const ax = index.xs[k], az = index.zs[k], dx = index.xs[k + 1] - ax, dz = index.zs[k + 1] - az, l2 = dx * dx + dz * dz || 1;
      const t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / l2));
      best = Math.min(best, Math.hypot(ax + dx * t - x, az + dz * t - z));
    }
    return best;
  };
  const HAIRPIN_CORE = config.groundMesh?.coreM ?? 9.5, LOW_REACH = 8, ROAD_SURF = 3.6;   // LOW_REACH: road edge (3.5 m) + a 3 m mesh cell's diagonal   // a 6 m ground mesh needs the road's level held this far out (a cell's diagonal past the edge)
  // [stelvio treatment, 25 Dec 2026] groundMesh.terraces: [[fromM, toM], …]: here a wall holds the road up on its falling side (roadside/terrace-walls.js): the land drops right behind it, and the upper of two legs keeps no more ground than its wall holds
  const TERR = config.groundMesh?.terraces || null, CORE = .6, walled = TERR ? (s) => TERR.some(([a, b]) => s > a && s < b) : null;
  // between two walled legs one even bank rises from the lower road to the foot of the upper one's wall; outside them the land is as it was
  const footOf = (j, x, z) => { let best = null; for (const k of [j - 1, j]) { if (k < 0 || k >= end) continue; const ax = index.xs[k], az = index.zs[k], dx = index.xs[k + 1] - ax, dz = index.zs[k + 1] - az, l2 = dx * dx + dz * dz || 1, t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / l2)), vx = ax + dx * t - x, vz = az + dz * t - z, d = Math.hypot(vx, vz); if (!best || d < best.d) best = { d, vx, vz, y: route.ele[k] + (route.ele[k + 1] - route.ele[k]) * t - .65 }; } return best; };
  // [furka treatment, 26 Dec 2026] groundMesh.abreast: only a leg that lies beside this one counts as another leg. Without it the same leg 30 m further up does too, and on a steep one the land came up through the wall at the road's own height every 10 m or so; and the lower of two legs keeps its level bench on the side towards the upper one alone (its own wall stands on the other)
  const ABREAST = !!config.groundMesh?.abreast, abreast = (i, j) => { const a = Math.max(0, i - 1), b = Math.min(end, i + 1), tx = index.xs[b] - index.xs[a], tz = index.zs[b] - index.zs[a], dx = index.xs[j] - index.xs[i], dz = index.zs[j] - index.zs[i]; return Math.abs(tx * dx + tz * dz) < .78 * Math.hypot(tx, tz) * Math.hypot(dx, dz); };
  const others = new Map(), otherLegs = (i) => { let P = others.get(i); if (P) return P; P = [...(partners[i] || [])]; const s = route.dist[i]; for (const d of [-1, 1]) for (let j = i; j >= 0 && j < end && Math.abs(route.dist[j] - s) < 230; j += d) if (Math.abs(route.dist[j] - s) > 26 && (!ABREAST || abreast(i, j))) P.push(j); others.set(i, P); return P; };      // (close to a bend the two legs are only some 40 m of road apart)
  const walledBank = (x, z, hit, h) => {
    const i = outbound(hit.i); let bj = -1, bd = 40 * 40; for (const j of otherLegs(i)) { const dx = index.xs[j] - x, dz = index.zs[j] - z, d2 = dx * dx + dz * dz; if (d2 < bd) { bd = d2; bj = j; } } if (bj < 0) return h;
    const A = footOf(i, x, z), B = footOf(bj, x, z), U = A.y > B.y ? A : B, L = U === A ? B : A, rise = U.y - L.y; if (rise < 1.2) return h;
    if (L.d < 6.4) return ABREAST && L.d > CORE && A.vx * B.vx + A.vz * B.vz > 0 ? h : L.y; if (U.d < CORE) return U.y;
    const between = smoothstep(.35, -.35, (A.vx * B.vx + A.vz * B.vz) / (A.d * B.d || 1)) * (1 - smoothstep(24, 34, Math.max(A.d, B.d))); if (between <= 0) return h;
    const run = Math.max(.1, L.d + U.d - 7 - CORE), top = Math.min(rise - 1, run * .62), u = Math.max(0, Math.min(1, (L.d - 7) / run));
    return h + (L.y + Math.max(0, top) * u - h) * between;
  };
  const hairpinBank = (x, z, hit, h, roadA, wall = false) => {
    if (wall) return walledBank(x, z, hit, h);
    const P = partners[outbound(hit.i)];
    if (!P) return h;
    let bj = -1, bd = 34 * 34;
    for (const j of P) { const dx = index.xs[j] - x, dz = index.zs[j] - z, d2 = dx * dx + dz * dz; if (d2 < bd) { bd = d2; bj = j; } }
    if (bj < 0) return h;
    const dA = segDist(outbound(hit.i), x, z), dB = segDist(bj, x, z);
    const rA = roadA, rB = roadEle(bj, x, z) - .65;
    const a = Math.max(0, dA - HAIRPIN_CORE), b = Math.max(0, dB - HAIRPIN_CORE);
    // legs closer than two cores: the lower road's level wins within a mesh triangle of its edge (the upper road
    // stands on a retaining wall there), the nearer road's beyond
    const bank = a + b > 0 ? rA + (rB - rA) * a / (a + b)
      : (rA < rB ? (dA <= LOW_REACH ? rA : rB) : (dB <= LOW_REACH ? rB : rA));
    return h + (bank - h) * (1 - smoothstep(26, 34, Math.max(dA, dB)));
  };
  const RISE = config.groundMesh?.riseM || null;   // [central park, 19 Dec 2026] [from, to] m off the centre: past a wide drive's kerb the lawn comes up level with it (else the ground stays .65 m under the road)
  const sunk = sunkLanes(config.sunkLanes);
  const EASE = config.groundMesh?.easeM || [11, 24];   // ([peru-bolivia] how far out the mountain comes back to itself beside the road)
  const heightAt = (x, z) => {
    let h = T.at(x, z);
    if (lakes) h = lakeBed(x, z, h);
    if (islands.length) h = islandAt(x, z, h);
    if (sites.length) h = siteAt(x, z, h);
    if (glass) { const g = glass.at(x, z); if (g) h += (g.y - h) * g.w; }
    if (pads.length) h = padAt(x, z, h);   // before the road is pressed in, so the road always wins beside it
    const hit = index.nearest(x, z, 34);
    if (hit) {
      const s = route.dist[outbound(hit.i)], road = (sampleGrid && hit.d < 16 && bendy[outbound(hit.i)] ? lowestRoad(x, z, hit) : roadEle(hit.i, x, z)) - .65 + (RISE ? .8 * smoothstep(RISE[0], RISE[1], hit.d) : 0);
      // a cliff road (Glacier) is cut into the slope in a narrow, steep cut: Big Sur's wide easing reads as a ramp
      const wall = !!walled && walled(s);
      let pressed = h + (road - h) * (1 - (mountain ? wall && h < road ? smoothstep(CORE, CORE + 2.6, hit.d) : smoothstep(EASE[0], EASE[1], hit.d) : smoothstep(8, 32, hit.d)));
      if (ledges) { const i = outbound(hit.i); pressed = ledgeAt(x, z, i, s, segDist(i, x, z), road, h, pressed); }
      if (niches) pressed = nicheAt(x, z, hit.i, s, segDist(outbound(hit.i), x, z), road, pressed);   // [amalfi treatment] level ground let into the bank for a house
      if (sunk) pressed = sunk(s, sideOf(hit.i, x, z), segDist(outbound(hit.i), x, z), road, pressed);   // [flanders treatment] a lane between banks
      const b1 = bridges.length ? bridgeOfS(s, 14) : null;
      const sided = b1?.side && sideOf(hit.i, x, z) !== b1.side && hit.d > 4.5;
      const w = sided ? 0 : spanWeight(s) * (1 - smoothstep(14, 34, hit.d));
      h = pressed + (Math.min(h, road - 1.5) - pressed) * w;
      if (partners && w < .5) h = hairpinBank(x, z, hit, h, road, wall);
    }
    const c = creekHit(x, z, 9);
    if (c) {
      const water = c.creek.positionAt(c.hit.s).y;
      const cut = c.creek.stream?.cutM ? 1 : 0, k = 1 - smoothstep(c.creek.width / 2 - 1.8 * cut, c.creek.width / 2 + (cut ? 2.4 : c.creek.stream?.levelM != null ? 4.5 : 8), c.hit.d);      // (cutM: the banks come in over the water's edge, so that no gap shows under it)
      const keep = c.creek.stream?.roadKeepM ?? 12, canal = c.creek.stream?.levelM != null;
      if (canal && c.creek.stream.raise !== false && !(hit && hit.d < keep) && c.hit.d > c.creek.width / 2 && c.hit.s > .1 && c.hit.s < c.creek.mouth - .1 ) h = Math.max(h, water + .45 - Math.max(0, c.hit.d - c.creek.width / 2 - 3) * .7);
      if (!(hit && hit.d < keep && spanWeight(route.dist[outbound(hit.i)]) < .5)) h += (Math.min(h, water - (c.creek.bedM ?? .5)) - h) * k;
    }
    return h;
  };
  // ---- Vegetation: golden grass on ridges and south faces, coastal scrub on north faces,
  //      redwood and oak in the canyons (from the shape of the real ground) ----
  const STEEP = config.vegetation?.zones?.steep || [1.05, 1.5];   // ([deathroad treatment] zones.steep: the slopes between which a mapped wood gives up)
  const vegetationAt = (x, z) => {
    const h0 = T.at(x, z);
    let ring = 0;
    for (let k = 0; k < 8; k++) ring += T.at(x + Math.cos(k * .785) * 70, z + Math.sin(k * .785) * 70);
    ring /= 8;
    const gx = (T.at(x + 15, z) - T.at(x - 15, z)) / 30, gz = (T.at(x, z + 15) - T.at(x, z - 15)) / 30;
    const valley = Math.max(0, Math.min(1, (ring - h0) / 10)), ridge = Math.max(0, Math.min(1, (h0 - ring) / 10));
    const north = Math.max(0, Math.min(1, gz / .45));      // ground rising to the south faces north (shade, fog drip)
    const spray = smoothstep(40, 260, shore.sample(x, z) ?? 4000);
    const n = Math.sin(x / 97 + Math.sin(z / 131) * 2) * Math.sin(z / 83) * .15;
    const forest = Math.max(0, Math.min(1, valley * 1.5 + north * .45 - ridge * .9 - .3 + n)) * spray;
    const patchy = Math.sin(x / 61 + Math.sin(z / 47)) * Math.sin(z / 53 + x / 140) * .35;
    const scrub = Math.max(0, Math.min(1, .12 + north * .8 + valley * .5 - ridge * .4 + n * 2 + patchy - Math.abs(gx) * 0));
    return { forest, scrub, valley, ridge, north, spray };
  };
  // ---- Mountains (Glacier): forest below the treeline, thinning with height; avalanche chutes and cliffs
  //      stay open; the east side (past the divide) is drier: aspen groves and grassland ----
  // mapped land cover (tools/build_places.py): woods, meadows, farmland, rock — where the map has it, it decides
  //   0 unknown · 1 broadleaf · 2 conifer · 3 mixed · 4 meadow · 5 farmland · 6 scrub · 7 rock · 8 scree · 9 glacier
  //   10 built-up · 11 water · 12 orchard · 13 pasture
  const LC = config.places?.landcover?.h ? config.places.landcover : null;
  const landcoverAt = LC ? (x, z) => {
    const { lat, lon } = proj.toLatLon(x, z);
    const i = Math.floor((lon - LC.west) * LC.mlon / LC.cellM), j = Math.floor((LC.north - lat) * LC.mlat / LC.cellM);
    return i < 0 || j < 0 || i >= LC.nx || j >= LC.ny ? LC.beyond || 0 : LC.h[j * LC.nx + i];   // ([lemmon treatment] landcover.beyond in the places file: what lies outside its box, 4 an open plain; else unknown, which grows woods)
  } : null;
  // [italy, 15 Dec] config.paving [{ fromM, toM, reachM, color }]: a town's ground paved beside the road (Siena inside its walls,
  // the Riviera's promenades) — the ground takes the paving's colour, no trees, grass or flowers grow on it. → the entry, or null
  const paving = config.paving?.length ? config.paving : null, paveMax = paving ? Math.max(...paving.map((p) => p.reachM || 30)) : 0;
  const pavedAt = paving ? (x, z) => {
    const hit = index.nearest(x, z, paveMax);
    if (!hit) return null;
    const s = route.dist[outbound(hit.i)];
    return paving.find((p) => s >= p.fromM && s <= p.toM && hit.d <= (p.reachM || 30)) || null;
  } : null;
  const treeline = config.treelineM ?? 1950, divideX = config.divide ? proj.toLocal(config.divide[0], config.divide[1]).x : Infinity;
  const mountainVegetation = (x, z) => {
    const h0 = T.at(x, z);
    let ring = 0;
    for (let k = 0; k < 8; k++) ring += T.at(x + Math.cos(k * .785) * 80, z + Math.sin(k * .785) * 80);
    ring /= 8;
    const gx = (T.at(x + 15, z) - T.at(x - 15, z)) / 30, gz = (T.at(x, z + 15) - T.at(x, z - 15)) / 30, slope = Math.hypot(gx, gz);
    const valley = Math.max(0, Math.min(1, (ring - h0) / 12)), ridge = Math.max(0, Math.min(1, (h0 - ring) / 12));
    const north = Math.max(0, Math.min(1, gz / .45));
    const east = smoothstep(-2500, 2500, x - divideX);
    const n = Math.sin(x / 97 + Math.sin(z / 131) * 2) * Math.sin(z / 83) * .15;
    const tl = treeline - east * 120 + n * 150;
    const alpine = smoothstep(tl - 250, tl + 60, h0);
    // avalanche paths: long steep slopes below cliffs, bands of shrubs through the forest
    const chute = smoothstep(.55, .85, slope) * (.5 + .5 * Math.sin(x / 61 + z / 47 + Math.sin(z / 230) * 3));
    const dry = east * (1 - valley * .6) * (.6 + .4 * Math.sin(x / 210 + Math.sin(z / 170)));
    if (sea && h0 < 0) return { forest: 0, scrub: 0, valley, ridge, north, south: 0, spray: 0, alpine: 0, east, moist: 0, slope, ice: 0, leaf: 0, lc: 11 };
    let forest = (1 - smoothstep(tl - 120, tl + 80, h0)) * (.88 + valley * .3 - ridge * .35 + north * .15 + n) * (1 - smoothstep(.9, 1.4, slope)) * (1 - chute * .85) * (1 - dry * .75);
    forest = Math.max(0, Math.min(1, forest)) + (1 - smoothstep(tl - 40, tl + 160, h0)) * alpine * .18 * (.5 + n * 3);   // krummholz islands at the treeline
    const scrub = Math.max(0, Math.min(1, .15 + chute * .9 + valley * .3 + alpine * .25 + dry * .2 + n));
    const moist = Math.max(0, Math.min(1, .55 + valley * .4 + north * .3 - ridge * .3 - dry * .6 - alpine * .2));
    let ice = glaciers.length ? glacierAt(x, z) : 0;
    const south = Math.max(0, Math.min(1, -gz / .45));
    let leaf = 0, lc = 0, sc = scrub;
    if (pavedAt?.(x, z) || glass?.sheltered(x, z, 3)) return { forest: 0, scrub: 0, valley, ridge, north, south, spray: 1, alpine: 0, east, moist, slope, ice: 0, leaf: 0, lc: 10 };
    if (landcoverAt) {
      lc = landcoverAt(x, z);
      if (lc >= 1 && lc <= 3) { forest = Math.max(forest, .92 * (1 - smoothstep(STEEP[0], STEEP[1], slope))); leaf = lc === 3 ? 0 : lc; }
      else if (lc === 4 || lc === 5 || lc === 13) { forest *= config.vegetation?.loneTrees ?? .05; sc *= .25; }   // ([roubaix treatment] loneTrees: 0 for an open plain)
      else if (lc === 12) { forest = .22; leaf = 1; }
      else if (lc === 6) { forest *= .3; sc = Math.max(sc, .8); }
      else if (lc === 7 || lc === 8 || lc === 11) { forest = 0; sc *= .15; }
      else if (lc === 9) { forest = 0; ice = 1; }
      else if (lc === 10) { forest *= (config.vegetation?.loneTrees ?? .05) * 2.4; sc *= .3; }
    }
    return { forest: Math.max(0, Math.min(1, forest)) * (1 - ice), scrub: sc * (1 - ice), valley, ridge, north, south, spray: 1, alpine, east, moist, slope, ice, leaf, lc };
  };
  const waterLevelAt = (x, z) => {
    const c = creekHit(x, z, 0);
    if (c) return c.creek.positionAt(c.hit.s).y;
    if (mountain) return islands.length && islandHit(x, z) ? -Infinity : lakes?.lakeAt(x, z)?.level ?? (sea && T.at(x, z) < 0 ? .05 : -Infinity);
    return .05;
  };

  return {
    kind: mountain ? 'real-mountain' : 'real-coast', real: true, mountain, hasOcean: !mountain || sea, coastSide: 1, gridLakes: lakes,
    landcoverAt, pavedAt, padTopAt, sites, islands, glacierAt: glaciers.length ? glacierAt : null, burnAt: burns.length ? burnAt : null, sideOf, bridgeColors: config.bridgeColors,
    // the weather's fog bank lies on the lowest big lake (Lake McDonald), in the valleys around it
    fogBase: mountain ? Math.min(...(lakes?.list || []).filter((l) => l.areaHa > 200).map((l) => l.level), Infinity) : 0,
    // legacy fields (the authored-coast code paths are skipped when `real` is set)
    coast: [{ x: minX - pad, z: minZ - pad }, { x: minX - pad, z: maxZ + pad }], coastX: () => -1e6,
    inlandAt, shore, shoreAt: mountain ? (x, z) => shore.sample(x, z) ?? Infinity : undefined, terrain: T, landmarks: bridges, bridges, creeks, creekAt, heightAt, baseHeight, bridgeAt, bridgeOfS,
    sheltered: glass?.sheltered, waterLevelAt, frameAt, roadEle, onRoadAt: partners || config.vegetation?.offRoad ? (x, z) => { const hit = index.nearest(x, z, 12); return !!hit && segDist(outbound(hit.i), x, z) < 3.9; } : null, fineGroundAt: fineCells ? (x, z) => fineCells.has(`${Math.floor(x / 96)},${Math.floor(z / 96)}`) : null, otherLegNear: (x, z) => { if (!partners) return false; const hit = index.nearest(x, z, 24); return !!(hit && (partners[outbound(hit.i)] || bendy[outbound(hit.i)])); }, vegetationAt: mountain ? mountainVegetation : vegetationAt, nearCreek: (x, z, pad = 0) => !!creekHit(x, z, pad), lakes: [], waterIslands: [],
    isWater: mountain ? (x, z, height) => height < waterLevelAt(x, z) + .3 || !!creekHit(x, z, 0) : (x, z, height) => height < .3 || !!creekHit(x, z, 0),
  };
}
