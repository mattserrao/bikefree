// Checks on a compiled route before it may replace the plain world: the rules of qc_course, lane_check and ride_check that can be reckoned without drawing a frame.
// A fail keeps the plain world and says why in plain words; a warning is shown with the built route.
import { hv } from './geo.js';

export const BUDGET = { buildingsPerKm: 900, buildingsTotal: 9000, placedPerKm: 160, gridMB: 6 };
/** check(world) → { ok, fails: [text], warnings: [text], numbers } */
export function checkWorld({ line, ele, scene, places, grid, heightAt, lakeAt, onBridge = null }) {
  const fails = [], warn = [], n = line.length, END = (n - 1) * 10, num = {};
  // the road: kinks, jumps, grade
  let kinks = 0, steep = 0, maxGrade = 0;
  for (let i = 2; i < n - 2; i++) {
    const a = line[i - 2], b = line[i], c = line[i + 2], h1 = Math.atan2((b[1] - a[1]) * Math.cos(b[0] * Math.PI / 180), b[0] - a[0]), h2 = Math.atan2((c[1] - b[1]) * Math.cos(b[0] * Math.PI / 180), c[0] - b[0]);
    let d = Math.abs(h2 - h1); if (d > Math.PI) d = 2 * Math.PI - d; if (d > 2.6) kinks++;
    const g = Math.abs(ele[i + 1] - ele[i]) / 10; if (g > maxGrade) maxGrade = g; if (g > .2 + 1e-3) steep++;
    if (hv(line[i], line[i + 1]) > 16) fails.push(`The line jumps at ${(i / 100).toFixed(1)} km.`);
  }
  num.kinks = kinks; num.maxGradePct = +(maxGrade * 100).toFixed(1);
  if (kinks > 3) warn.push(`${kinks} places where the line turns back on itself within 40 m (a recording with stops, or an out-and-back spur).`);
  if (steep) fails.push(`${steep} places steeper than 20 %.`);
  // the ground under the road: no lake, no cliff step
  let wet = 0, off = 0, worst = 0;
  for (let i = 0; i < n; i++) { if (onBridge?.[i]) continue; if (lakeAt && lakeAt(line[i][0], line[i][1])) wet++; const d = Math.abs(heightAt(line[i][0], line[i][1]) - ele[i]); if (d > worst) worst = d; if (d > 12) off++; }
  num.roadInLakeM = wet * 10; num.roadOffGroundM = off * 10; num.worstGapM = +worst.toFixed(1);
  if (wet > 3) fails.push(`${wet * 10} m of the road would lie in a lake.`);
  if (off * 10 > END * .12) warn.push(`${(off / 100).toFixed(1)} km of road stand more than 12 m off the ground (long bridges or tunnels the map does not mark).`);
  // things in the lane: anything placed nearer than 4.6 m to the middle of the road
  const lane = (scene.place || []).filter((q) => q.lateralM != null && Math.abs(q.lateralM) < 4.6 && !q.overRoad).length + (scene.boards || []).filter((b) => b.atM < 0 || b.atM > END).length;
  if (lane) fails.push(`${lane} placed things stand in the lane or off the route.`);
  for (const k of ['boards', 'place']) for (const q of scene[k] || []) if (q.atM != null && (q.atM < 0 || q.atM > END)) fails.push(`A ${k} entry lies off the route (${q.atM} m).`);
  for (const k of ['crowd', 'barriers', 'paint']) for (const q of scene.raceDay?.[k] || []) if (q.fromM < 0 || q.toM > END + 1 || q.toM <= q.fromM) fails.push(`Race day: a ${k} stretch lies off the route.`);
  // the everyday parts: nothing of them in the rider's way
  const half = (s) => ((scene.road?.zones || []).find((z) => s >= z.fromM && s <= z.toM)?.pavedM ?? 6) / 2;
  for (const m of scene.median || []) { if (m.toM <= m.fromM || m.fromM < 0 || m.toM > END) fails.push('A median stretch lies off the route.'); if ((m.edgeM ?? 3.6) < half(m.fromM) - .05) fails.push(`A median at ${(m.fromM / 1000).toFixed(1)} km would stand on the ridden road.`); }
  for (const u of scene.underpasses || []) { if (u.atM < 0 || u.atM > END) fails.push('An underpass lies off the route.'); if ((u.clearM ?? 4.9) < 4.2) fails.push('An underpass is too low to ride under.'); if ((u.openM ?? 11) / 2 < half(u.atM) + .8) fails.push(`An underpass at ${(u.atM / 1000).toFixed(1)} km is narrower than the road.`); }
  for (const c of scene.levelCrossings || []) if (c.atM < 20 || c.atM > END - 20) fails.push('A level crossing lies off the route.');
  for (const c of scene.sideRoads || []) { if (c.atM < 20 || c.atM > END - 20) fails.push('A side road lies off the route.'); if (!(c.edgeM >= 1.4)) fails.push('A side road starts inside the ridden road.'); }
  if ((scene.sideRoads || []).length > 40) fails.push('More than 40 side roads.');
  { const st = scene.oldTown?.stretches || [], m = st.reduce((x, q) => x + q.toM - q.fromM, 0); if (st.length > 3 || m > 1200) fails.push('More old street than a built route may hold (3 streets, 1.2 km).'); for (const q of st) if (q.fromM < 150 || q.toM > END - 200 || q.toM - q.fromM < 100) fails.push('An old street lies at the start or finish, or is too short.'); }
  for (const p of scene.bikePath?.spans || []) if (p.toM <= p.fromM || p.fromM < 0 || p.toM > END) fails.push('A bike path stretch lies off the route.');
  for (const g of scene.bikePath?.gatesAt || []) if (g < 0 || g > END) fails.push('A bike path gate lies off the route.');
  for (const w of scene.wetland?.spans || []) { if (w.toM <= w.fromM || w.fromM < 0 || w.toM > END) fails.push('A wetland stretch lies off the route.'); if ((w.offM?.[0] ?? 9) < half(w.fromM) + 2) fails.push('A wetland would reach the road.'); }
  num.parts = { median: (scene.median || []).length, underpasses: (scene.underpasses || []).length, levelCrossings: (scene.levelCrossings || []).length, bikePathM: (scene.bikePath?.spans || []).reduce((s, p) => s + p.toM - p.fromM, 0), wetlandM: (scene.wetland?.spans || []).reduce((s, p) => s + p.toM - p.fromM, 0), bridges: (scene.bridges || []).length, tunnels: (scene.mountainRoad?.tunnels || []).length };
  // weight: what has to be drawn and kept
  const perKm = new Map(); for (const b of places.buildings || []) { const k = Math.floor(b[7] / 1000); perKm.set(k, (perKm.get(k) || 0) + 1); }
  num.buildings = (places.buildings || []).length; num.buildingsWorstKm = Math.max(0, ...perKm.values()); num.placed = (scene.place || []).length;
  num.gridMB = +(((grid.coarse.h.length + grid.fine.h.length) + places.landcover.h.length) / 1e6).toFixed(2);
  if (num.buildingsWorstKm > BUDGET.buildingsPerKm) warn.push(`A kilometre with ${num.buildingsWorstKm} buildings: a city stretch, drawn as simple streets.`);
  if (num.gridMB > BUDGET.gridMB * 4) fails.push(`The ground takes ${num.gridMB} MB, over the limit.`);
  return { ok: !fails.length, fails: [...new Set(fails)].slice(0, 8), warnings: warn, numbers: num };
}
