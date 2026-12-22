// The showcase route: a loop round an invented volcanic island. Pure numbers, no three.js, so the terrain builder
// (tools/showcase), the menu and the world (js/showcase/world.js) all read the same road.
//
//   LINE            the closed centre line: { n, step, total, x, y, z (Float64Array) } in island metres (x east, z south, y up)
//   roadAt(s, out)  → { x, y, z, hx, hz, grade, curve } at s metres (wrapped); curve = 1 / radius, + right
//   makeShowcaseRoute()   the ride's route (a closed lap loop with the island's own climb)
//
// This file owns the road. The land is cut to it afterwards, never the other way round.

export const ISLAND = { name: 'Isla Ceniza', anchor: [28.35, -20.9], field: 4096 };   // (the anchor: open Atlantic, for the minimap and .fit only)

// x, z of the road's control points, riding order. The sea is on the right along the south coast.
const PTS = [
  [-1180, 1400], [-960, 1505], [-700, 1500], [-470, 1418], [-230, 1440], [0, 1540], [260, 1560], [500, 1470], [760, 1462], [990, 1390],
  [1200, 1225], [1390, 1000], [1500, 730], [1490, 450], [1370, 215],                       // down under the reef and out again
  [1180, 60], [960, 70], [800, -70], [850, -290], [1010, -470], [990, -700], [800, -820],  // the gorge
  [600, -745], [520, -560], [600, -380], [530, -190], [390, -60],                          // the lava tube, up to the rim
  [240, 70], [40, 165], [-190, 180], [-400, 85], [-540, -90], [-610, -300],                // the crater's low south rim
  [-760, -450], [-980, -420], [-1080, -240], [-980, -60], [-820, 60], [-830, 250], [-1010, 330], [-1230, 290], [-1420, 400],
  [-1430, 600], [-1280, 720], [-1220, 880], [-1360, 1010], [-1470, 1170], [-1370, 1330],
];
// the road's height by its share of the lap
const ELEV = [
  [0, 11], [.025, 13], [.055, 8], [.085, 15], [.115, 19], [.145, 12], [.175, 9], [.20, 12], [.215, 10], [.245, -7.5], [.275, -9.5], [.30, -8], [.33, 6],
  [.37, 26], [.42, 62], [.47, 104], [.52, 146], [.565, 190], [.61, 234], [.64, 251], [.665, 258], [.69, 255], [.715, 250],
  [.75, 222], [.80, 168], [.85, 112], [.90, 62], [.94, 31], [.97, 16], [1, 11],
];
/** The ride's chapters, by share of the lap (names for the segments, the readme and the tools). */
export const CHAPTERS = [
  { id: 'coast', name: 'Costa Negra', from: 0, to: .215 }, { id: 'reef', name: 'The reef tunnel', from: .215, to: .325 },
  { id: 'gorge', name: 'The gorge', from: .325, to: .5 }, { id: 'tube', name: 'The lava tube', from: .5, to: .565 },
  { id: 'rim', name: 'The rim', from: .565, to: .725 }, { id: 'descent', name: 'The long way down', from: .725, to: 1 },
];
export const ROAD_W = 6.6;

function build() {
  const K = 1.08, C = PTS.map((p) => [p[0] * K, p[1] * K]), N = C.length, raw = [];
  for (let i = 0; i < N; i++) {                                         // a centripetal Catmull-Rom round the closed loop
    const p = [-1, 0, 1, 2].map((k) => C[(i + k + N) % N]), t = [0];
    for (let k = 1; k < 4; k++) t[k] = t[k - 1] + Math.sqrt(Math.hypot(p[k][0] - p[k - 1][0], p[k][1] - p[k - 1][1]));
    for (let j = 0; j < 60; j++) {
      const u = t[1] + ((t[2] - t[1]) * j) / 60, mix = (a, b, ta, tb) => [0, 1].map((c) => (a[c] * (tb - u) + b[c] * (u - ta)) / (tb - ta));
      const a1 = mix(p[0], p[1], t[0], t[1]), a2 = mix(p[1], p[2], t[1], t[2]), a3 = mix(p[2], p[3], t[2], t[3]);
      raw.push(mix(mix(a1, a2, t[0], t[2]), mix(a2, a3, t[1], t[3]), t[1], t[2]));
    }
  }
  let P = resample(raw, 2);
  for (let k = 0; k < 220; k++) P = P.map((p, i) => { const a = P[(i + P.length - 1) % P.length], b = P[(i + 1) % P.length]; return [p[0] * .5 + (a[0] + b[0]) * .25, p[1] * .5 + (a[1] + b[1]) * .25]; });
  P = resample(P, 2);
  const n = P.length, step = P.step, x = new Float64Array(n), z = new Float64Array(n), y = new Float64Array(n);
  P.forEach((p, i) => { x[i] = p[0]; z[i] = p[1]; });
  for (let i = 0; i < n; i++) {
    const f = i / n; let k = 0; while (ELEV[k + 1][0] <= f) k++;
    y[i] = ELEV[k][1] + ((ELEV[k + 1][1] - ELEV[k][1]) * (f - ELEV[k][0])) / (ELEV[k + 1][0] - ELEV[k][0]);
  }
  let Y = y;
  for (const w of [45, 45, 30]) Y = Y.map((_, i) => { let s = 0; for (let k = -w; k <= w; k++) s += Y[(i + k + n) % n]; return s / (2 * w + 1); });
  return { n, step, total: n * step, x, y: Y, z };
}
function resample(pts, want) {
  const d = [0], N = pts.length;
  for (let i = 0; i < N; i++) d.push(d[i] + Math.hypot(pts[(i + 1) % N][0] - pts[i][0], pts[(i + 1) % N][1] - pts[i][1]));
  const n = Math.round(d[N] / want), out = []; let k = 0;
  for (let i = 0; i < n; i++) { const s = (d[N] * i) / n; while (d[k + 1] < s) k++; const f = (s - d[k]) / (d[k + 1] - d[k]), a = pts[k], b = pts[(k + 1) % N]; out.push([a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]); }
  out.step = d[N] / n;
  return out;
}
export const LINE = build();

/** The road at s metres round the lap (a cubic through the 2 m points: no facets for the camera to feel). */
export function roadAt(s, out = {}) {
  const { n, step, total, x, y, z } = LINE, u = ((((s % total) + total) % total) / step), i = Math.floor(u) % n, f = u - Math.floor(u);
  const a = (i + n - 1) % n, b = i, c = (i + 1) % n, d = (i + 2) % n;
  const w0 = -.5 * f + f * f - .5 * f * f * f, w1 = 1 - 2.5 * f * f + 1.5 * f * f * f, w2 = .5 * f + 2 * f * f - 1.5 * f * f * f, w3 = -.5 * f * f + .5 * f * f * f;
  const e0 = -.5 + 2 * f - 1.5 * f * f, e1 = -5 * f + 4.5 * f * f, e2 = .5 + 4 * f - 4.5 * f * f, e3 = -f + 1.5 * f * f;
  const g0 = 2 - 3 * f, g1 = -5 + 9 * f, g2 = 4 - 9 * f, g3 = -1 + 3 * f;
  out.x = x[a] * w0 + x[b] * w1 + x[c] * w2 + x[d] * w3; out.y = y[a] * w0 + y[b] * w1 + y[c] * w2 + y[d] * w3; out.z = z[a] * w0 + z[b] * w1 + z[c] * w2 + z[d] * w3;
  const dx = x[a] * e0 + x[b] * e1 + x[c] * e2 + x[d] * e3, dz = z[a] * e0 + z[b] * e1 + z[c] * e2 + z[d] * e3, dy = y[a] * e0 + y[b] * e1 + y[c] * e2 + y[d] * e3;
  const ax = x[a] * g0 + x[b] * g1 + x[c] * g2 + x[d] * g3, az = z[a] * g0 + z[b] * g1 + z[c] * g2 + z[d] * g3;
  const h = Math.hypot(dx, dz) || 1;
  out.hx = dx / h; out.hz = dz / h; out.grade = dy / h; out.curve = (dx * az - dz * ax) / (h * h * h);
  return out;
}

const toLatLon = (x, z) => { const [a, o] = ISLAND.anchor; return [a - z / 111320, o + x / (111320 * Math.cos((a * Math.PI) / 180))]; };
/** [[lat, lon]…] every so many metres (the menu's card). */
export function showcaseOutline(m = 60) { const out = [], n = Math.round(LINE.total / m); for (let i = 0; i <= n; i++) { const r = roadAt(((i % n) * LINE.total) / n); out.push(toLatLon(r.x, r.z)); } return out; }

/** The ride's route. Its heights are lifted 30 m so the reef tunnel, under the sea, still reads as a height above zero. */
export async function makeShowcaseRoute({ id = 'showcase', name = ISLAND.name } = {}) {
  const { buildRoute } = await import('../gpx.js');
  const { n, x, y, z } = LINE, points = [];
  for (let i = 0; i <= n; i += 2) { const k = i % n, [lat, lon] = toLatLon(x[k], z[k]); points.push({ lat, lon, ele: y[k] + 30 }); }
  if (n % 2) points.push({ ...points[0] });
  const route = buildRoute({ name, points });
  const at = (f) => f * route.total;
  Object.assign(route, { id, park: SHOWCASE_PARK, showcase: true, lapLoop: true, scene: null, sceneUrl: null,
    stops: CHAPTERS.slice(1).map((c) => ({ name: c.name, atM: at(c.from) })) });
  route.trackScale = LINE.total / route.total;
  return route;
}
export const SHOWCASE_PARK = 'Volcanic island · invented';
