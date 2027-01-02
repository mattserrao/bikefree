// Ground for the route compiler: the real heights round a line as the engine's own grid ("bikefree-terrain-grid-1": a coarse grid over the whole box, fine 10 m blocks near the road,
// lakes from the map laid flat), and the far land beyond it ("bikefree-far-terrain-1"). What tools/build_terrain_grid.py and tools/far_terrain_route.py bake, made in memory.
// Unlike the bake it never holds the whole box at 10 m: fine heights come from zoom-14 tiles near the road only, the coarse grid from zoom 12, and each fine block's outer
// edge is eased onto the coarse grid so no step shows where they meet.
import { MLAT, mlonAt } from './geo.js';
import { fillPolygon, distanceTo } from './raster.js';

const BASE = -100, SCALE = 0.1, B = 64;
const bytesOf = (a) => { let s = ''; const u = new Uint8Array(a.buffer, a.byteOffset, a.byteLength); for (let i = 0; i < u.length; i += 0x8000) s += String.fromCharCode.apply(null, u.subarray(i, i + 0x8000)); return btoa(s); };

/** Heights → the grid's bytes: 0.1 m steps above −100 m, each row stored as wrapping differences along it (uint16, little-endian). */
function pack(h, rowLength, floorM) {
  const out = new Uint8Array(h.length * 2);
  for (let k = 0, prev = 0; k < h.length; k++) {
    if (k % rowLength === 0) prev = 0;
    const q = Math.max(0, Math.min(65535, Math.round((Math.max(h[k], floorM) - BASE) / SCALE))), d = (q - prev) & 0xffff; prev = q;
    out[2 * k] = d & 255; out[2 * k + 1] = d >> 8;
  }
  return out;
}

/**
 * makeGround(line, dem, F, cfg) → { grid (scene.terrainGrid), heightAt(lat, lon), roadEle (Float32Array, raw heights under the line), stats }
 * line: [[lat, lon]] every 10 m · dem: makeDem(io) · F: parseOsm (for lakes; may be null)
 * cfg: padM 6000 · coarseM 40 · fineM 900 · coarseZ 12 · floorM −45 · minLakeHa 2 · lakeClearM 12 · fadeCells 16 · onStep(text) · onBridge: per sample, 1 where the map has our road on a bridge
 */
export async function makeGround(line, dem, F, cfg = {}) {
  const { padM = 6000, coarseM = 40, fineM = 900, fm = 10, coarseZ = 12, floorM = -45, minLakeHa = 2, lakeClearM = 12, fadeCells = 16, onStep = () => {}, onBridge = null } = cfg;
  const la = line.map((p) => p[0]), lo = line.map((p) => p[1]), lat0 = la.reduce((s, v) => s + v, 0) / la.length, mlat = MLAT, mlon = mlonAt(lat0);
  let north = Math.max(...la) + padM / mlat, south = Math.min(...la) - padM / mlat; const west = Math.min(...lo) - padM / mlon; let east = Math.max(...lo) + padM / mlon;
  const fnx = Math.floor((east - west) * mlon / fm) + 1, fny = Math.floor((north - south) * mlat / fm) + 1; east = west + (fnx - 1) * fm / mlon; south = north - (fny - 1) * fm / mlat;
  const latOf = (j) => north - j * fm / mlat, lonOf = (i) => west + i * fm / mlon, k = Math.max(1, Math.round(coarseM / fm)), cnx = Math.floor((fnx - 1) / k) + 1, cny = Math.floor((fny - 1) / k) + 1;

  // which fine blocks lie within fineM of the road
  const bnx = Math.floor((fnx - 2) / B) + 1, bny = Math.floor((fny - 2) / B) + 1, slot = new Int32Array(bnx * bny).fill(-1), blocks = [], half = B * fm / 2;
  const rx = [], rz = []; for (let i = 0; i < line.length; i += 3) { rx.push((line[i][1] - west) * mlon); rz.push((north - line[i][0]) * mlat); }
  for (let bj = 0; bj < bny; bj++) for (let bi = 0; bi < bnx; bi++) {
    const cx = (bi + .5) * B * fm, cz = (bj + .5) * B * fm; let best = Infinity;
    for (let q = 0; q < rx.length; q++) { const dx = Math.max(Math.abs(rx[q] - cx) - half, 0), dz = Math.max(Math.abs(rz[q] - cz) - half, 0), d = dx * dx + dz * dz; if (d < best) best = d; }
    if (Math.sqrt(best) <= fineM) { slot[bj * bnx + bi] = blocks.length; blocks.push(bj * bnx + bi); }
  }
  // the tiles: zoom 12 over the box, zoom 14 over the fine blocks and under the road
  const MC = dem.mosaic(coarseZ), MF = dem.mosaic(14); MC.needBox(north, west, south, east);
  for (const b of blocks) { const bi = b % bnx, bj = (b / bnx) | 0; MF.needBox(latOf(bj * B), lonOf(bi * B), latOf(Math.min(fny - 1, bj * B + B)), lonOf(Math.min(fnx - 1, bi * B + B))); }
  for (const p of line) MF.need(p[0], p[1]);
  onStep(`Fetching heights: ${MC.count()} coarse and ${MF.count()} fine tiles`);
  await Promise.all([MC.load(), MF.load()]);
  onStep('Shaping the ground');

  const coarse = new Float32Array(cnx * cny);
  for (let j = 0; j < cny; j++) { const lat = latOf(j * k); for (let i = 0; i < cnx; i++) coarse[j * cnx + i] = MC.at(lat, lonOf(i * k)); }
  const R = B + 1, fine = new Float32Array(blocks.length * R * R);
  blocks.forEach((b, s) => { const bi = b % bnx, bj = (b / bnx) | 0; for (let j = 0; j < R; j++) { const lat = latOf(Math.min(fny - 1, bj * B + j)); for (let i = 0; i < R; i++) fine[s * R * R + j * R + i] = MF.at(lat, lonOf(Math.min(fnx - 1, bi * B + i))); } });
  const roadEle = Float32Array.from(line, (p) => MF.at(p[0], p[1]));

  // lakes from the map, each laid flat at its own height (the tiles often hold a lake as a rough field)
  const ls = 2, lnx = Math.ceil(fnx / ls), lny = Math.ceil(fny / ls), ids = new Uint8Array(lnx * lny), list = [], cell = fm * ls; let seaId = 0, seaHa = 0, dyke = null, dykeCells = 0;
  const rawAt = (lat, lon) => { const u = (lon - west) * mlon / fm, v = (north - lat) * mlat / fm, s = u >= 0 && v >= 0 ? slot[Math.min(bny - 1, Math.floor(v / B)) * bnx + Math.min(bnx - 1, Math.floor(u / B))] : -1; return s >= 0 ? MF.at(lat, lon) : MC.at(lat, lon); };
  if (F) {
    const roadCells = new Uint8Array(lnx * lny); for (let i = 0; i < line.length; i++) { const p = line[i]; if (onBridge?.[i]) continue;   // (a bridge of ours: the water runs on under it)
      const x = Math.floor((p[1] - west) * mlon / cell + .5), y = Math.floor((north - p[0]) * mlat / cell + .5); if (x >= 0 && y >= 0 && x < lnx && y < lny) roadCells[y * lnx + x] = 1; }
    const offRoad = distanceTo(roadCells, lnx, lny), px = (p) => [(p[1] - west) * mlon / cell + .5, (north - p[0]) * mlat / cell + .5], tmp = new Uint8Array(lnx * lny);
    const RIVER = /^(river|canal|oxbow)$/, waters = F.areas.filter((a) => (a.tags.natural === 'water' || /^(lake|reservoir|pond|basin)$/.test(a.tags.water || '') || a.tags.waterway === 'riverbank') && !/^(stream|ditch|wastewater)$/.test(a.tags.water || ''));
    // Canals, drains and broad ditches the map draws as a line (a polder's whole look): each becomes a strip of flat water as wide as its tag says (canal 14 m,
    // drain 8 m, ditch 6 m unless `width` says more), in pieces of about 300 m so each lies level on its own ground. At most 160 pieces, the widest first.
    {
      const strips = [], W = { canal: 14, drain: 8, ditch: 6 };
      for (const l of F.lines || []) {
        const kind = l.tags.waterway; if (!W[kind] || (l.tags.tunnel && l.tags.tunnel !== 'no') || l.tags.intermittent === 'yes' || l.pts.length < 2) continue;
        const wide = Math.max(W[kind], Math.min(40, parseFloat(l.tags.width) || 0)), half = Math.max(wide / 2, cell * .75); let piece = [l.pts[0]], len = 0;
        const flush = () => { if (piece.length < 2) return; const L = [], R = []; for (let i = 0; i < piece.length; i++) { const p = piece[Math.max(0, i - 1)], q = piece[Math.min(piece.length - 1, i + 1)], dx = (q[1] - p[1]) * mlon, dy = (q[0] - p[0]) * mlat, n = Math.hypot(dx, dy) || 1, ox = -dy / n * half, oy = dx / n * half; L.push([piece[i][0] + oy / mlat, piece[i][1] + ox / mlon]); R.push([piece[i][0] - oy / mlat, piece[i][1] - ox / mlon]); } strips.push({ ring: [...L, ...R.reverse(), L[0]], inner: [], tags: { natural: 'water', water: 'canal', strip: kind }, wide }); };
        for (let i = 1; i < l.pts.length; i++) { const d = Math.hypot((l.pts[i][1] - l.pts[i - 1][1]) * mlon, (l.pts[i][0] - l.pts[i - 1][0]) * mlat); piece.push(l.pts[i]); len += d; if (len > 300) { flush(); piece = [l.pts[i]]; len = 0; } }
        flush();
      }
      strips.sort((x, y) => y.wide - x.wide); waters.push(...strips.slice(0, 160));
    }
    for (const a of waters) {
      if (list.length >= 250) break;
      const ring = a.ring.map(px); let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity; for (const p of ring) { x0 = Math.min(x0, p[0]); x1 = Math.max(x1, p[0]); y0 = Math.min(y0, p[1]); y1 = Math.max(y1, p[1]); }
      x0 = Math.max(0, Math.floor(x0)); y0 = Math.max(0, Math.floor(y0)); x1 = Math.min(lnx - 1, Math.ceil(x1)); y1 = Math.min(lny - 1, Math.ceil(y1)); if (x1 < x0 || y1 < y0) continue;
      fillPolygon(tmp, lnx, lny, ring, 1, (a.inner || []).map((r) => r.map(px)));
      const hs = [], cells = []; let sx = 0, sy = 0;
      for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) { const q = y * lnx + x; if (!tmp[q]) continue; tmp[q] = 0; if (ids[q] || offRoad[q] * cell < lakeClearM) continue; cells.push(q); sx += x; sy += y; }
      if (cells.length * cell * cell / 1e4 < (a.tags.strip ? .12 : minLakeHa)) continue;   // (a canal's piece is small by nature)
      const stepN = Math.max(1, (cells.length / 600) | 0); for (let c = 0; c < cells.length; c += stepN) { const q = cells[c]; hs.push(rawAt(north - ((q / lnx) | 0) * cell / mlat, west + (q % lnx) * cell / mlon)); }
      hs.sort((p, q) => p - q); let level = hs[Math.floor(hs.length * .3)];
      if ((RIVER.test(a.tags.water || '') || a.tags.waterway === 'riverbank') && hs[Math.floor(hs.length * .85)] - hs[Math.floor(hs.length * .1)] > 3.5) continue;   // (a river that falls along this reach is no flat water: left as ground)
      const id = list.length + 1; for (const q of cells) ids[q] = id;
      list.push({ id, level, ...(RIVER.test(a.tags.water || '') || a.tags.waterway === 'riverbank' ? { river: true } : {}), areaHa: +(cells.length * cell * cell / 1e4).toFixed(1), lat: +(north - (sy / cells.length) * cell / mlat).toFixed(5), lon: +(west + (sx / cells.length) * cell / mlon).toFixed(5), ...(a.tags.name ? { name: a.tags.name } : {}) });
    }
    // The sea, from the map's coastline (a way with the land on its left and the water on its right): the coastline is drawn on the grid as a wall, each piece seeds
    // the cell a cell and a half to its right, and the water spreads from the seeds over every cell it can reach without crossing the wall, as long as the ground there
    // is no higher than 1.5 m (the height tiles give a shore a metre or so of land that is not there; the limit also stops a leak round the end of a coastline the
    // map answer cut off). Those cells become one flat water at −1.2 m, under the engine's sea. Land behind the coastline, however low, is never sea.
    const coastWays = (F.lines || []).filter((l) => l.tags.natural === 'coastline' && l.pts.length > 1);
    if (coastWays.length && list.length < 254) {
      const wall = new Uint8Array(lnx * lny), seeds = [], at = (x, y) => (x < 0 || y < 0 || x >= lnx || y >= lny ? -1 : y * lnx + x);
      for (const l of coastWays) for (let i = 0; i + 1 < l.pts.length; i++) {
        const a = px(l.pts[i]), b = px(l.pts[i + 1]), n = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) * 3)), dx = (b[0] - a[0]) / n, dy = (b[1] - a[1]) / n, len = Math.hypot(dx, dy) || 1;
        for (let t = 0; t <= n; t++) { const x = a[0] + dx * t, y = a[1] + dy * t, q = at(Math.floor(x), Math.floor(y)); if (q >= 0) wall[q] = 1; if (t % 3 === 1) seeds.push([x - dy / len * 1.6, y + dx / len * 1.6]); }   // (right of the way we walk: the grid's y runs south)
      }
      // (what the map draws as land is land: every mapped area that is not open water, and every road, is wall too. A coastline the map answer cut off at the
      // corridor's edge would otherwise let the sea round its end and over any low land behind it: the Camargue, a polder.)
      for (const ar of F.areas || []) { const t = ar.tags; if (t.natural === 'water' || t.natural === 'bay' || t.natural === 'strait' || t.natural === 'beach' || t.natural === 'shoal' || t.natural === 'reef' || t.place === 'sea' || t.waterway || t.water) continue; fillPolygon(wall, lnx, lny, ar.ring.map(px), 1, (ar.inner || []).map((r) => r.map(px))); }
      for (const rd of F.roads || []) for (let i = 0; i + 1 < rd.pts.length; i++) { const p = px(rd.pts[i]), q = px(rd.pts[i + 1]), n = Math.max(1, Math.ceil(Math.hypot(q[0] - p[0], q[1] - p[1]) * 2)); for (let t = 0; t <= n; t++) { const c = at(Math.floor(p[0] + (q[0] - p[0]) * t / n), Math.floor(p[1] + (q[1] - p[1]) * t / n)); if (c >= 0) wall[c] = 1; } }
      const sea = new Uint8Array(lnx * lny), stack = [], low = (q) => rawAt(north - ((q / lnx) | 0) * cell / mlat, west + (q % lnx) * cell / mlon) <= 1.5;
      for (const [x, y] of seeds) { const q = at(Math.floor(x), Math.floor(y)); if (q >= 0 && !wall[q] && !sea[q] && !ids[q] && low(q)) { sea[q] = 1; stack.push(q); } }
      let count = 0; while (stack.length) { const q = stack.pop(), x = q % lnx, y = (q / lnx) | 0; count++; for (const [ex, ey] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const r = at(x + ex, y + ey); if (r < 0 || sea[r] || wall[r] || ids[r] || !low(r)) continue; sea[r] = 1; stack.push(r); } }
      if (count * cell * cell / 1e4 >= 4) { seaId = list.length + 1; for (let q = 0; q < sea.length; q++) if (sea[q] && offRoad[q] * cell >= lakeClearM) ids[q] = seaId; list.push({ id: seaId, level: -1.2, sea: true, areaHa: +(count * cell * cell / 1e4).toFixed(1), lat: +line[0][0].toFixed(5), lon: +line[0][1].toFixed(5) }); seaHa = count * cell * cell / 1e4; }
    }
    // Levees: a dyke or embankment the map draws as a line (a river's flood bank, a polder's ring) is raised on the ground where it runs: 2.4 m for a dyke, 1.6 m for
    // an embankment, a bank some 20 m across with eased flanks; not on water and not within 16 m of our own road (which may itself ride the dyke: then the road is the crest).
    for (const l of F.lines || []) {
      const rise = l.tags.man_made === 'dyke' ? 2.4 : l.tags.man_made === 'embankment' ? 1.6 : 0; if (!rise || l.pts.length < 2) continue;
      for (let i = 0; i + 1 < l.pts.length; i++) { const a = px(l.pts[i]), b = px(l.pts[i + 1]), n = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) * 2)); for (let t = 0; t <= n; t++) { const x = Math.floor(a[0] + (b[0] - a[0]) * t / n), y = Math.floor(a[1] + (b[1] - a[1]) * t / n); if (x < 0 || y < 0 || x >= lnx || y >= lny) continue; const q = y * lnx + x; if (ids[q] || offRoad[q] * cell < 16) continue; if (!dyke) dyke = new Float32Array(lnx * lny); if (dyke[q] < rise) { dyke[q] = rise; dykeCells++; } } }
    }
    // the water no higher than a road beside it: the lowest road sample within 120 m of each lake, less 1.5 m
    const low = new Float32Array(list.length + 1).fill(Infinity);
    line.forEach((p, i) => { const x = Math.floor((p[1] - west) * mlon / cell + .5), y = Math.floor((north - p[0]) * mlat / cell + .5); for (let dy = -6; dy <= 6; dy += 3) for (let dx = -6; dx <= 6; dx += 3) { const xx = x + dx, yy = y + dy; if (xx < 0 || yy < 0 || xx >= lnx || yy >= lny) continue; const id = ids[yy * lnx + xx]; if (id && roadEle[i] < low[id]) low[id] = roadEle[i]; } });
    for (const l of list) { if (l.sea) continue; if (low[l.id] - 1.5 < l.level) l.level = low[l.id] - 1.5; l.level = Math.round(l.level * 100) / 100; }
  }
  const seaAt = (lat, lon) => !!seaId && lakeAt(lat, lon) === seaId;
  const lakeAt = (lat, lon) => { const x = Math.round((lon - west) * mlon / cell), y = Math.round((north - lat) * mlat / cell); return x < 0 || y < 0 || x >= lnx || y >= lny ? 0 : ids[y * lnx + x]; };
  // (the levee's rise at a place: between the grid's cells, so its flanks slope)
  const dykeAt = (lat, lon) => { if (!dyke) return 0; const u = (lon - west) * mlon / cell, v = (north - lat) * mlat / cell, x = Math.floor(u), y = Math.floor(v); if (x < 0 || y < 0 || x + 1 >= lnx || y + 1 >= lny) return 0; const fx = u - x, fy = v - y, q = y * lnx + x; return (dyke[q] * (1 - fx) + dyke[q + 1] * fx) * (1 - fy) + (dyke[q + lnx] * (1 - fx) + dyke[q + lnx + 1] * fx) * fy; };
  const withLake = (h0, lat, lon) => {
    const h = h0 + dykeAt(lat, lon);
    if (!list.length) return h;
    const id = lakeAt(lat, lon); if (id) return list[id - 1].level;
    const dy = 2 * fm / mlat, dx = 2 * fm / mlon, near = lakeAt(lat + dy, lon) || lakeAt(lat - dy, lon) || lakeAt(lat, lon + dx) || lakeAt(lat, lon - dx);
    return near ? Math.max(h, list[near - 1].level + .4) : h;
  };
  for (let j = 0; j < cny; j++) { const lat = latOf(j * k); for (let i = 0; i < cnx; i++) coarse[j * cnx + i] = withLake(coarse[j * cnx + i], lat, lonOf(i * k)); }

  // the coarse grid as the engine reads it, and each fine block eased onto it where no fine block lies beside it
  const coarseAt = (u, v) => { u = Math.max(0, Math.min(cnx - 1.001, u / k)); v = Math.max(0, Math.min(cny - 1.001, v / k)); const i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j, q = j * cnx + i; return (coarse[q] * (1 - a) + coarse[q + 1] * a) * (1 - b) + (coarse[q + cnx] * (1 - a) + coarse[q + cnx + 1] * a) * b; };
  const open = (bi, bj) => bi < 0 || bj < 0 || bi >= bnx || bj >= bny || slot[bj * bnx + bi] < 0;
  blocks.forEach((b, s) => {
    const bi = b % bnx, bj = (b / bnx) | 0, W = open(bi - 1, bj), E = open(bi + 1, bj), N = open(bi, bj - 1), S = open(bi, bj + 1), NW = open(bi - 1, bj - 1), NE = open(bi + 1, bj - 1), SW = open(bi - 1, bj + 1), SE = open(bi + 1, bj + 1), any = W || E || N || S || NW || NE || SW || SE;
    for (let j = 0; j < R; j++) for (let i = 0; i < R; i++) {
      const q = s * R * R + j * R + i, gi = Math.min(fnx - 1, bi * B + i), gj = Math.min(fny - 1, bj * B + j); let h = withLake(fine[q], latOf(gj), lonOf(gi));
      if (any) {
        let d = Infinity; if (W) d = Math.min(d, i); if (E) d = Math.min(d, B - i); if (N) d = Math.min(d, j); if (S) d = Math.min(d, B - j);
        if (NW) d = Math.min(d, Math.hypot(i, j)); if (NE) d = Math.min(d, Math.hypot(B - i, j)); if (SW) d = Math.min(d, Math.hypot(i, B - j)); if (SE) d = Math.min(d, Math.hypot(B - i, B - j));
        if (d < fadeCells) { const w = d / fadeCells, t = w * w * (3 - 2 * w); h = coarseAt(gi, gj) * (1 - t) + h * t; }
      }
      fine[q] = h;
    }
  });
  const heightAt = (lat, lon) => {
    const u = (lon - west) * mlon / fm, v = (north - lat) * mlat / fm;
    if (u >= 0 && v >= 0) { const bi = Math.floor(u / B), bj = Math.floor(v / B); if (bi < bnx && bj < bny) { const s = slot[bj * bnx + bi]; if (s >= 0) { const lu = u - bi * B, lv = v - bj * B, i = Math.min(B - 1, Math.floor(lu)), j = Math.min(B - 1, Math.floor(lv)), a = lu - i, b = lv - j, q = s * R * R + j * R + i; return (fine[q] * (1 - a) + fine[q + 1] * a) * (1 - b) + (fine[q + R] * (1 - a) + fine[q + R + 1] * a) * b; } } }
    return coarseAt(u, v);
  };
  const grid = { format: 'bikefree-terrain-grid-1', rowDelta: true, attribution: 'Elevation: AWS Terrain Tiles (USGS 3DEP, NOAA and others)', north, west, south, east, base: BASE, scale: SCALE, floorM,
    coarse: { nx: cnx, ny: cny, step: k, h: pack(coarse, cnx, floorM) }, fine: { cellM: fm, block: B, bnx, bny, nx: fnx, ny: fny, blocks, h: pack(fine, R, floorM) } };
  { const rle = []; let v = ids[0], run = 0; for (let q = 0; q < ids.length; q++) { if (ids[q] === v) run++; else { rle.push(v, run); v = ids[q]; run = 1; } } rle.push(v, run); grid.lakes = { cellM: cell, nx: lnx, ny: lny, rle, list }; }
  return { grid, heightAt, lakeAt, seaAt, seaHa, roadEle, raw: { coarse, fine, cnx, cny, R }, stats: { box: [north, west, south, east], coarse: [cnx, cny], fineBlocks: blocks.length, coarseTiles: MC.count(), fineTiles: MF.count(), lakes: list.length, seaHa: Math.round(seaHa), leveeM: dykeCells * cell } };
}

/** The land beyond the ground: a 400 m grid out to radiusM round the line's middle, from zoom-10 tiles. → { format: 'bikefree-far-terrain-1', center, n, cellM, base, h } */
export async function makeFar(line, dem, { radiusM = 45000, cellM = 400, z = 10, needleM = 700 } = {}) {
  const la = line.map((p) => p[0]), lo = line.map((p) => p[1]), clat = (Math.min(...la) + Math.max(...la)) / 2, clon = (Math.min(...lo) + Math.max(...lo)) / 2, ky = 110540, kx = mlonAt(clat);
  const n = Math.round(2 * radiusM / cellM) + 1, M = dem.mosaic(z), r = (n - 1) / 2 * cellM; M.needBox(clat + r / ky, clon - r / kx, clat - r / ky, clon + r / kx); await M.load();
  const H = new Float32Array(n * n);
  for (let j = 0; j < n; j++) { const lat = clat + ((n - 1) / 2 - j) * cellM / ky; for (let i = 0; i < n; i++) H[j * n + i] = Math.max(0, M.at(lat, clon + (i - (n - 1) / 2) * cellM / kx)); }
  for (let j = 2; j < n - 2; j++) for (let i = 2; i < n - 2; i++) {   // a bad pixel stands as a needle on the horizon: take it to its neighbours' middle
    const q = j * n + i, nb = [H[q - 1], H[q + 1], H[q - n], H[q + n], H[q - n - 1], H[q + n + 1], H[q - n + 1], H[q + n - 1]].sort((a, b) => a - b), med = (nb[3] + nb[4]) / 2; if (Math.abs(H[q] - med) > needleM) H[q] = med;
  }
  let base = Infinity; for (const v of H) if (v < base) base = v; base = Math.floor(base);
  const q = new Int16Array(n * n); for (let i = 0; i < q.length; i++) q[i] = Math.max(0, Math.min(32767, Math.round(H[i] - base)));
  return { format: 'bikefree-far-terrain-1', note: 'Made by the route compiler (js/compiler/ground.js) from AWS Terrain Tiles', attribution: 'Elevation: AWS Terrain Tiles (SRTM, NASA and others)', center: [+clat.toFixed(6), +clon.toFixed(6)], n, cellM, base, h: bytesOf(q) };
}
