// Road for the route compiler: an uploaded line cleaned (no times, no heart rate, no jumps), cut to length, set on the ground's own heights, bridges and tunnels carried level,
// and written down as the small record that is kept and shared (the recipe's line). ROAD_V changes only when the same upload would give other metres.
import { resample, cumulative, hv, hash } from './geo.js';

export const ROAD_V = 1;
export const LIMITS = { minM: 1000, maxM: 80000, jumpM: 400, gradeMax: .2 };

/** points [{ lat, lon }] or [[lat, lon]] → [[lat, lon]] every 10 m, lightly smoothed; throws with a plain reason. opts: trimStartM, trimEndM */
export function cleanLine(points, { trimStartM = 0, trimEndM = 0 } = {}) {
  let raw = points.map((p) => (Array.isArray(p) ? [p[0], p[1]] : [p.lat, p.lon])).filter((p) => Number.isFinite(p[0]) && Number.isFinite(p[1]) && Math.abs(p[0]) <= 85);
  raw = raw.filter((p, i) => !i || hv(raw[i - 1], p) > .5);
  if (raw.length < 2) throw new Error('This file has no line to ride.');
  for (let i = 1; i < raw.length; i++) if (hv(raw[i - 1], raw[i]) > LIMITS.jumpM) throw new Error(`The line jumps ${Math.round(hv(raw[i - 1], raw[i]))} m at one place (a recording that lost its signal?). Cut it there and upload the parts.`);
  let line = resample(raw, 10);
  // a recorded ride wobbles by a metre or two: one pass of ¼ ½ ¼ takes that out and leaves a bend's shape
  line = line.map((p, i) => (i && i < line.length - 1 ? [(line[i - 1][0] + 2 * p[0] + line[i + 1][0]) / 4, (line[i - 1][1] + 2 * p[1] + line[i + 1][1]) / 4] : p));
  const c = cumulative(line), total = c[c.length - 1], from = Math.max(0, trimStartM), to = total - Math.max(0, trimEndM);
  if (from > 0 || to < total) line = line.filter((_, i) => c[i] >= from && c[i] <= to);
  line = resample(line, 10).map((p) => [+p[0].toFixed(6), +p[1].toFixed(6)]);
  const m = (line.length - 1) * 10;
  if (m < LIMITS.minM) throw new Error('The line is shorter than 1 km.');
  if (m > LIMITS.maxM) throw new Error(`The line is ${Math.round(m / 1000)} km long; the first version builds routes up to ${LIMITS.maxM / 1000} km. Cut it into stages.`);
  return line;
}

/**
 * Heights for the line: the ground's own under each sample (raw), carried level over bridges and through tunnels (tags: matchRoad's), smoothed over ±30 m,
 * and no steeper than 20 %. → Float32Array
 */
export function roadHeights(raw, tags = []) {
  const n = raw.length, h = Float32Array.from(raw);
  for (let i = 0; i < n; i++) {   // a bridge or tunnel: a straight line between its ends
    const on = (k) => { const t = tags[k]; return !!t && ((t.bridge && t.bridge !== 'no') || (t.tunnel && t.tunnel !== 'no')); };
    if (!on(i)) continue; let j = i; while (j + 1 < n && on(j + 1)) j++;
    const a = Math.max(0, i - 1), b = Math.min(n - 1, j + 1); for (let k = a; k <= b; k++) h[k] = raw[a] + (raw[b] - raw[a]) * (k - a) / Math.max(1, b - a);
    i = j;
  }
  const s = new Float32Array(n); for (let i = 0; i < n; i++) { let sum = 0, c = 0; for (let k = Math.max(0, i - 3); k <= Math.min(n - 1, i + 3); k++) { sum += h[k]; c++; } s[i] = sum / c; }
  const cap = LIMITS.gradeMax * 10;
  for (let pass = 0; pass < 4; pass++) { for (let i = 1; i < n; i++) s[i] = Math.max(s[i - 1] - cap, Math.min(s[i - 1] + cap, s[i])); for (let i = n - 2; i >= 0; i--) s[i] = Math.max(s[i + 1] - cap, Math.min(s[i + 1] + cap, s[i])); }
  return s;
}

// the line as text: deltas of lat, lon (1e-6°) and height (0.1 m), each a signed varint in base 64 (URL-safe): about 4 characters a sample
const ABC = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_';
export function packLine(line, ele) {
  let out = '', pa = 0, po = 0, pe = 0; const put = (v) => { let u = v < 0 ? (-v << 1) - 1 : v << 1; do { const d = u & 31; u = Math.floor(u / 32); out += ABC[d | (u ? 32 : 0)]; } while (u); };
  line.forEach((p, i) => { const a = Math.round(p[0] * 1e6), o = Math.round(p[1] * 1e6), e = Math.round((ele?.[i] ?? 0) * 10); put(a - pa); put(o - po); put(e - pe); pa = a; po = o; pe = e; });
  return out;
}
export function unpackLine(text) {
  const line = [], ele = []; let i = 0, v = [0, 0, 0];
  const get = () => { let u = 0, m = 1, d; do { d = ABC.indexOf(text[i++]); u += (d & 31) * m; m *= 32; } while (d & 32); return u % 2 ? -(u + 1) / 2 : u / 2; };
  while (i < text.length) { v = [v[0] + get(), v[1] + get(), v[2] + get()]; line.push([v[0] / 1e6, v[1] / 1e6]); ele.push(v[2] / 10); }
  return { line, ele };
}
/** The room's "route revision": two riders with the same number ride the same metres. */
export const roadRevision = (packed) => `r${ROAD_V}-${hash(packed)}`;

/** The compiled road as GPX text, for the app's own route builder. */
export function toGpx(name, line, ele) {
  const esc = (s) => String(s).replace(/[<>&"]/g, (c) => ({ '<': '&lt;', '>': '&gt;', '&': '&amp;', '"': '&quot;' }[c]));
  return `<?xml version="1.0" encoding="UTF-8"?>\n<gpx version="1.1" creator="bikefree route compiler"><trk><name>${esc(name)}</name><trkseg>\n${line.map((p, i) => `<trkpt lat="${p[0].toFixed(6)}" lon="${p[1].toFixed(6)}"><ele>${ele[i].toFixed(1)}</ele></trkpt>`).join('\n')}\n</trkseg></trk></gpx>\n`;
}
