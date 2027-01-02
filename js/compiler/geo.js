// Map maths for the route compiler: metres per degree, tile addresses, a line resampled and simplified. Pure functions, no DOM.
export const DEG = Math.PI / 180;
export const MLAT = 111320;                                   // (the bake's own figure: tools/build_terrain_grid.py)
export const mlonAt = (lat) => 111320 * Math.cos(lat * DEG);
export const tileX = (lon, z) => ((lon + 180) / 360) * 2 ** z;
export const tileY = (lat, z) => { const r = lat * DEG; return ((1 - Math.log(Math.tan(r) + 1 / Math.cos(r)) / Math.PI) / 2) * 2 ** z; };
export const DEM_URL = (z, x, y) => `https://s3.amazonaws.com/elevation-tiles-prod/terrarium/${z}/${x}/${y}.png`;

/** Metres between two [lat, lon] points (flat earth, fine for neighbours). */
export const hv = (a, b) => Math.hypot((a[0] - b[0]) * MLAT, (a[1] - b[1]) * mlonAt((a[0] + b[0]) / 2));

/** Cumulative metres along a line of [lat, lon]. */
export function cumulative(line) { const c = new Float64Array(line.length); for (let i = 1; i < line.length; i++) c[i] = c[i - 1] + hv(line[i - 1], line[i]); return c; }

/** The line at every `step` metres (the last point kept). */
export function resample(line, step = 10) {
  const c = cumulative(line), total = c[c.length - 1], out = []; let j = 0;
  for (let d = 0; d <= total + 1e-6; d += step) {
    while (j < line.length - 2 && c[j + 1] < d) j++;
    const f = Math.min(1, Math.max(0, (d - c[j]) / (c[j + 1] - c[j] || 1)));
    out.push([line[j][0] + (line[j + 1][0] - line[j][0]) * f, line[j][1] + (line[j + 1][1] - line[j][1]) * f]);
  }
  return out;
}

/** Douglas–Peucker on [lat, lon] with a tolerance in metres (iterative: long lines don't overflow the stack). */
export function simplify(line, tolM) {
  if (line.length < 3) return line.slice();
  const ky = MLAT, kx = mlonAt(line[0][0]), keep = new Uint8Array(line.length); keep[0] = keep[line.length - 1] = 1;
  const stack = [[0, line.length - 1]];
  while (stack.length) {
    const [a, b] = stack.pop(); if (b - a < 2) continue;
    const ax = line[a][1] * kx, ay = line[a][0] * ky, bx = line[b][1] * kx, by = line[b][0] * ky, L = Math.hypot(bx - ax, by - ay) || 1e-9;
    let worst = -1, at = -1;
    for (let i = a + 1; i < b; i++) { const d = Math.abs((bx - ax) * (line[i][0] * ky - ay) - (by - ay) * (line[i][1] * kx - ax)) / L; if (d > worst) { worst = d; at = i; } }
    if (worst > tolM) { keep[at] = 1; stack.push([a, at], [at, b]); }
  }
  return line.filter((_, i) => keep[i]);
}

/** Nearest point of a line for any place, on a 200 m grid: near(lat, lon, reachCells) → { s: metres along, d: metres off, i } or null. */
export function lineIndex(line) {
  const ky = MLAT, kx = mlonAt(line[0][0]), cum = cumulative(line), grid = new Map(), key = (y, x) => y * 100003 + x;
  line.forEach((p, i) => { const k = key(Math.floor(p[0] * ky / 200), Math.floor(p[1] * kx / 200)); let g = grid.get(k); if (!g) grid.set(k, g = []); g.push(i); });
  return { cum, total: cum[cum.length - 1], kx, ky,
    near(lat, lon, reach = 2) {
      const cy = Math.floor(lat * ky / 200), cx = Math.floor(lon * kx / 200); let best = Infinity, at = -1;
      for (let dy = -reach; dy <= reach; dy++) for (let dx = -reach; dx <= reach; dx++) for (const i of grid.get(key(cy + dy, cx + dx)) || []) { const d = ((line[i][0] - lat) * ky) ** 2 + ((line[i][1] - lon) * kx) ** 2; if (d < best) { best = d; at = i; } }
      return at < 0 ? null : { s: cum[at], d: Math.sqrt(best), i: at };
    } };
}

/** Which side of the line a place lies on at sample i: +1 right, −1 left (looking along the ride). */
export function sideOf(line, i, lat, lon) {
  const a = line[Math.max(0, i - 1)], b = line[Math.min(line.length - 1, i + 1)], kx = mlonAt(lat);
  const fx = (b[1] - a[1]) * kx, fy = (b[0] - a[0]) * MLAT, px = (lon - line[i][1]) * kx, py = (lat - line[i][0]) * MLAT;
  return fx * py - fy * px > 0 ? -1 : 1;
}

/** A small repeatable random source (mulberry32). */
export function rng(seed) { let a = seed >>> 0; return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
/** A 32-bit hash of a string (FNV-1a), as hex. */
export function hash(text) { let h = 0x811c9dc5; for (let i = 0; i < text.length; i++) { h ^= text.charCodeAt(i); h = Math.imul(h, 0x01000193); } return (h >>> 0).toString(16).padStart(8, '0'); }
