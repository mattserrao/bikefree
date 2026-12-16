// [1.1.0, 14 Dec 2026] (owner: the US, Europe and Colombia places "match Côte des Brumes" — a terrain-coloured map) A
// scenic route's place map: soft terrain colours (greens up to tan and rock, the route's own heights tinting the land
// round it, a seeded relief so each place differs) under the route drawn as Côte des Brumes draws its routes — a white
// casing, a red-orange line, the start and the finish marked. No photo, no tiles: drawn from the route's own line.
// (Part of the app: js/app.js imports every module in js/app/.)

/** A small seeded value noise (0–1) over a grid. */
function noiseGrid(nx, ny, seed) {
  let s = seed >>> 0 || 1;
  const rnd = () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const octave = (cells) => {
    const cx = cells + 1, cy = Math.ceil((cells * ny) / nx) + 1, v = Array.from({ length: cx * cy }, rnd);
    return (x, y) => {
      const fx = (x / nx) * cells, fy = (y / nx) * cells, ix = Math.floor(fx), iy = Math.floor(fy), tx = fx - ix, ty = fy - iy;
      const at = (a, b) => v[Math.min(cy - 1, b) * cx + Math.min(cx - 1, a)];
      const sx = tx * tx * (3 - 2 * tx), sy = ty * ty * (3 - 2 * ty);
      return (at(ix, iy) * (1 - sx) + at(ix + 1, iy) * sx) * (1 - sy) + (at(ix, iy + 1) * (1 - sx) + at(ix + 1, iy + 1) * sx) * sy;
    };
  };
  const o = [octave(3), octave(7), octave(16)];
  const g = new Float32Array(nx * ny);
  for (let y = 0; y < ny; y++) for (let x = 0; x < nx; x++) g[y * nx + x] = o[0](x, y) * 0.55 + o[1](x, y) * 0.3 + o[2](x, y) * 0.15;
  return g;
}
const hash = (str) => { let h = 2166136261; for (const c of String(str)) h = Math.imul(h ^ c.charCodeAt(0), 16777619); return h >>> 0; };
// the land's colours, low to high (a meadow green, a deeper green, olive, tan, rock, snow)
const RAMP = [[0, [178, 212, 140]], [0.3, [150, 194, 116]], [0.5, [131, 172, 100]], [0.66, [190, 182, 130]], [0.82, [204, 190, 160]], [0.94, [222, 218, 208]], [1, [246, 246, 244]]];
function ramp(t) {
  t = Math.max(0, Math.min(1, t));
  for (let i = 1; i < RAMP.length; i++) {
    if (t <= RAMP[i][0]) { const [a, ca] = RAMP[i - 1], [b, cb] = RAMP[i], k = (t - a) / (b - a); return ca.map((c, j) => c + (cb[j] - c) * k); }
  }
  return RAMP[RAMP.length - 1][1];
}

/**
 * Draw `route` ({ lat, lon, ele? } arrays, 10 m apart — a route or its outline) on a terrain-coloured map into `canvas`.
 * `id`: the relief's seed; `stops`: [{ name, i }] (points along the line) to label.
 */
export function drawTerrainMap(canvas, route, { id = '', stops = [], indoor = false } = {}) {
  const dpr = Math.min(2, globalThis.devicePixelRatio || 1), w = canvas.clientWidth || 600, h = canvas.clientHeight || 360;
  canvas.width = Math.round(w * dpr); canvas.height = Math.round(h * dpr);
  const ctx = canvas.getContext('2d');
  if (!ctx || !route?.lat?.length) return;
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  const n = route.lat.length, lat0 = (Math.min(...route.lat) + Math.max(...route.lat)) / 2, kx = Math.cos((lat0 * Math.PI) / 180);
  let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
  for (let i = 0; i < n; i++) { const x = route.lon[i] * kx, y = route.lat[i]; minX = Math.min(minX, x); maxX = Math.max(maxX, x); minY = Math.min(minY, y); maxY = Math.max(maxY, y); }
  const pad = 36, s = Math.min((w - pad * 2) / (maxX - minX || 1e-9), (h - pad * 2) / (maxY - minY || 1e-9));
  const ox = (w - (maxX - minX) * s) / 2, oy = (h - (maxY - minY) * s) / 2;
  const P = (i) => [ox + (route.lon[i] * kx - minX) * s, h - (oy + (route.lat[i] - minY) * s)];
  if (indoor) return drawArena(ctx, w, h, n, P);   // ([1.4.0] the velodrome: its hall, not the land)
  // ---- the land: seeded relief, raised where the route is high
  const gx = 160, gy = Math.max(40, Math.round((gx * h) / w)), relief = noiseGrid(gx, gy, hash(id) || 7);
  const ele = route.ele?.length === n ? route.ele : null;
  const eLo = ele ? Math.min(...ele) : 0, eHi = ele ? Math.max(eLo + 50, ...ele) : 1;
  const step = Math.max(1, Math.floor(n / 220)), pts = [];
  for (let i = 0; i < n; i += step) { const [x, y] = P(i); pts.push([(x / w) * gx, (y / h) * gy, ele ? (ele[i] - eLo) / (eHi - eLo) : 0.35]); }
  const img = new ImageData(gx, gy), hgt = new Float32Array(gx * gy);
  for (let y = 0; y < gy; y++) for (let x = 0; x < gx; x++) {
    let best = 1e9, be = 0.35;
    for (const p of pts) { const d = (p[0] - x) ** 2 + (p[1] - y) ** 2; if (d < best) { best = d; be = p[2]; } }
    const near = Math.exp(-Math.sqrt(best) / 9);
    hgt[y * gx + x] = 0.08 + relief[y * gx + x] * 0.72 * (1 - near * 0.45) + be * 0.6 * near;
  }
  for (let y = 0; y < gy; y++) for (let x = 0; x < gx; x++) {
    const k = y * gx + x, t = hgt[k];
    // relief shading: lit from the north-west
    const dx = hgt[Math.min(gx * gy - 1, k + 1)] - hgt[Math.max(0, k - 1)], dy = hgt[Math.min(gx * gy - 1, k + gx)] - hgt[Math.max(0, k - gx)];
    const shade = 1 + (-dx - dy) * 3;
    const c = ramp(t);
    img.data[k * 4] = c[0] * shade; img.data[k * 4 + 1] = c[1] * shade; img.data[k * 4 + 2] = c[2] * shade; img.data[k * 4 + 3] = 255;
  }
  const off = typeof OffscreenCanvas !== 'undefined' ? new OffscreenCanvas(gx, gy) : Object.assign(document.createElement('canvas'), { width: gx, height: gy });
  off.getContext('2d')?.putImageData(img, 0, 0);
  ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = 'high';
  ctx.drawImage(off, -w * 0.03, -h * 0.03, w * 1.06, h * 1.06);   // (a little past the edges: no bright rim from the smoothing)
  // ---- the route: a white casing, a red-orange line (as Côte des Brumes draws its routes)
  const line = (color, width) => {
    ctx.strokeStyle = color; ctx.lineWidth = width; ctx.lineJoin = 'round'; ctx.lineCap = 'round'; ctx.beginPath();
    for (let i = 0; i < n; i += 2) { const [x, y] = P(i); i ? ctx.lineTo(x, y) : ctx.moveTo(x, y); }
    const [x, y] = P(n - 1); ctx.lineTo(x, y); ctx.stroke();
  };
  line('rgba(0,0,0,.18)', 9); line('#fff', 7); line('#e8542a', 3.5);
  const dot = (i, fill) => { const [x, y] = P(i); ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(x, y, 7, 0, Math.PI * 2); ctx.fill(); ctx.fillStyle = fill; ctx.beginPath(); ctx.arc(x, y, 4.5, 0, Math.PI * 2); ctx.fill(); };
  dot(n - 1, '#1d1d1c'); dot(0, '#2fa84f');
  // the stops' names, haloed
  ctx.font = '600 12px system-ui, -apple-system, sans-serif'; ctx.textBaseline = 'middle';
  for (const st of stops.slice(0, 6)) {
    const [x, y] = P(Math.max(0, Math.min(n - 1, st.i))), tx = x + 9;
    ctx.lineWidth = 3.5; ctx.strokeStyle = 'rgba(255,255,255,.9)'; ctx.strokeText(st.name, tx, y);
    ctx.fillStyle = '#2b2b29'; ctx.fillText(st.name, tx, y);
  }
}

/** [1.4.0] (owner: the velodrome's map on green land looked odd) An indoor track's map: the hall's dark surround, the
 *  infield's wooden floor in planks, the stands along the sides, and the track as a band of boards with its blue edges. */
function drawArena(ctx, w, h, n, P) {
  ctx.fillStyle = '#23272f'; ctx.fillRect(0, 0, w, h);
  let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity;
  for (let i = 0; i < n; i++) { const [x, y] = P(i); x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
  const fx = x0 - 18, fy = y0 - 18, fw = x1 - x0 + 36, fh = y1 - y0 + 36;
  // the stands: rows of colour above and below the floor
  const seats = ['#c8202a', '#1f3b73', '#e9e4d8'];
  for (let r = 0; r < 5; r++) for (const top of [true, false]) {
    ctx.fillStyle = seats[r % 3]; ctx.globalAlpha = .55 - r * .07;
    ctx.fillRect(fx, top ? fy - 6 - r * 5 : fy + fh + 2 + r * 5, fw, 3);
  }
  ctx.globalAlpha = 1;
  // the floor: light planks
  ctx.fillStyle = '#e4bf8a'; ctx.beginPath(); ctx.roundRect ? ctx.roundRect(fx, fy, fw, fh, 10) : ctx.rect(fx, fy, fw, fh); ctx.fill();
  ctx.save(); ctx.clip();
  for (let y = fy; y < fy + fh; y += 7) { ctx.fillStyle = (Math.round(y / 7) % 2) ? 'rgba(120,80,30,.07)' : 'rgba(255,255,255,.06)'; ctx.fillRect(fx, y, fw, 7); }
  ctx.strokeStyle = 'rgba(110,70,30,.12)'; ctx.lineWidth = 1;
  for (let y = fy; y < fy + fh; y += 7) for (let x = fx + ((y / 7) % 3) * 23; x < fx + fw; x += 70) { ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x, y + 7); ctx.stroke(); }
  ctx.restore();
  // the track: a band of boards, its blue edges, the red line down the middle
  const line = (color, width) => {
    ctx.strokeStyle = color; ctx.lineWidth = width; ctx.lineJoin = 'round'; ctx.lineCap = 'round'; ctx.beginPath();
    for (let i = 0; i < n; i += 2) { const [x, y] = P(i); i ? ctx.lineTo(x, y) : ctx.moveTo(x, y); }
    ctx.closePath(); ctx.stroke();
  };
  line('rgba(0,0,0,.25)', 19); line('#60a0d6', 16); line('#b9783f', 12); line('#c8202a', 1.4);
  const [sx, sy] = P(0);
  ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(sx, sy, 7, 0, Math.PI * 2); ctx.fill(); ctx.fillStyle = '#2fa84f'; ctx.beginPath(); ctx.arc(sx, sy, 4.5, 0, Math.PI * 2); ctx.fill();
}
