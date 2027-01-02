// Small raster tools for the route compiler (what the bake takes from scipy and Pillow): fill a polygon, label parts, distance to a mask, blur. Plain typed arrays.

/** Fill a polygon ([[x, y], …] in cells; holes: more rings) into grid (nx × ny) with value: even-odd, at cell centres. */
export function fillPolygon(grid, nx, ny, ring, value, holes = []) {
  const all = [ring, ...holes]; let y0 = Infinity, y1 = -Infinity;
  for (const p of ring) { if (p[1] < y0) y0 = p[1]; if (p[1] > y1) y1 = p[1]; }
  const xs = [];
  for (let y = Math.max(0, Math.ceil(y0 - .5)); y <= Math.min(ny - 1, Math.floor(y1 - .5)); y++) {
    const cy = y + .5; xs.length = 0;
    for (const r of all) for (let i = 0, j = r.length - 1; i < r.length; j = i++) {
      const a = r[i], b = r[j];
      if ((a[1] > cy) !== (b[1] > cy)) xs.push(a[0] + (cy - a[1]) * (b[0] - a[0]) / (b[1] - a[1]));
    }
    xs.sort((p, q) => p - q);
    for (let k = 0; k + 1 < xs.length; k += 2) { const from = Math.max(0, Math.ceil(xs[k] - .5)), to = Math.min(nx - 1, Math.floor(xs[k + 1] - .5)); if (to >= from) grid.fill(value, y * nx + from, y * nx + to + 1); }
  }
}

/** Draw a line of cells (for coast lines and the road's own cells). */
export function drawLine(grid, nx, ny, pts, value, width = 1) {
  for (let i = 0; i + 1 < pts.length; i++) {
    const [ax, ay] = pts[i], [bx, by] = pts[i + 1], n = Math.max(1, Math.ceil(Math.hypot(bx - ax, by - ay) * 2));
    for (let s = 0; s <= n; s++) { const x = Math.floor(ax + (bx - ax) * s / n), y = Math.floor(ay + (by - ay) * s / n); for (let dy = 0; dy < width; dy++) for (let dx = 0; dx < width; dx++) if (x + dx >= 0 && y + dy >= 0 && x + dx < nx && y + dy < ny) grid[(y + dy) * nx + x + dx] = value; }
  }
}

/** Exact distance, in cells, from every cell to the nearest cell where mask is set (Felzenszwalb and Huttenlocher). */
export function distanceTo(mask, nx, ny) {
  const INF = 1e20, d = new Float32Array(nx * ny), n = Math.max(nx, ny), f = new Float64Array(n), v = new Int32Array(n), z = new Float64Array(n + 1), out = new Float64Array(n);
  const pass = (len) => {
    let k = 0; v[0] = 0; z[0] = -INF; z[1] = INF;
    for (let q = 1; q < len; q++) {
      let s; do { const p = v[k]; s = ((f[q] + q * q) - (f[p] + p * p)) / (2 * q - 2 * p); } while (s <= z[k] && --k >= 0);
      k++; v[k] = q; z[k] = s; z[k + 1] = INF;
    }
    k = 0; for (let q = 0; q < len; q++) { while (z[k + 1] < q) k++; const p = v[k]; out[q] = (q - p) * (q - p) + f[p]; }
  };
  for (let x = 0; x < nx; x++) { for (let y = 0; y < ny; y++) f[y] = mask[y * nx + x] ? 0 : INF; pass(ny); for (let y = 0; y < ny; y++) d[y * nx + x] = out[y]; }
  for (let y = 0; y < ny; y++) { for (let x = 0; x < nx; x++) f[x] = d[y * nx + x]; pass(nx); for (let x = 0; x < nx; x++) d[y * nx + x] = Math.sqrt(out[x]); }
  return d;
}

/** Connected parts of a mask (sides touching, as scipy's label): → { lab: Int32Array (0: none), n } */
export function label(mask, nx, ny) {
  const lab = new Int32Array(nx * ny), stack = []; let n = 0;
  for (let s = 0; s < lab.length; s++) {
    if (!mask[s] || lab[s]) continue;
    n++; lab[s] = n; stack.push(s);
    while (stack.length) {
      const k = stack.pop(), x = k % nx;
      if (x > 0 && mask[k - 1] && !lab[k - 1]) { lab[k - 1] = n; stack.push(k - 1); }
      if (x < nx - 1 && mask[k + 1] && !lab[k + 1]) { lab[k + 1] = n; stack.push(k + 1); }
      if (k >= nx && mask[k - nx] && !lab[k - nx]) { lab[k - nx] = n; stack.push(k - nx); }
      if (k + nx < lab.length && mask[k + nx] && !lab[k + nx]) { lab[k + nx] = n; stack.push(k + nx); }
    }
  }
  return { lab, n };
}

/** A soft blur (three box passes of radius r cells: close to a Gaussian of sigma ≈ r). In place; returns the array. */
export function blur(a, nx, ny, r) {
  r = Math.max(1, Math.round(r)); const t = new Float32Array(Math.max(nx, ny));
  const line = (start, step, len) => {
    for (let p = 0; p < 3; p++) {
      let sum = 0; for (let i = -r; i <= r; i++) sum += a[start + Math.min(len - 1, Math.max(0, i)) * step];
      for (let i = 0; i < len; i++) { t[i] = sum / (2 * r + 1); sum += a[start + Math.min(len - 1, i + r + 1) * step] - a[start + Math.max(0, i - r) * step]; }
      for (let i = 0; i < len; i++) a[start + i * step] = t[i];
    }
  };
  for (let y = 0; y < ny; y++) line(y * nx, 1, nx);
  for (let x = 0; x < nx; x++) line(x, nx, ny);
  return a;
}

/** Repeatable noise in −1…1 for a cell (no table, no state). */
export const cellNoise = (x, y, seed = 0) => { let h = Math.imul(x | 0, 374761393) ^ Math.imul(y | 0, 668265263) ^ Math.imul(seed | 0, 2147483647); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 2147483648 - 1; };
