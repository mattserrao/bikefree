// Checks on a compiled route before it may replace the plain world: the rules of qc_course, lane_check and ride_check that can be reckoned without drawing a frame.
// A fail keeps the plain world and says why in plain words; a warning is shown with the built route.
import { hv } from './geo.js';

export const BUDGET = { buildingsPerKm: 900, buildingsTotal: 9000, placedPerKm: 160, gridMB: 6 };
/** check(world) → { ok, fails: [text], warnings: [text], numbers } */
export function checkWorld({ line, ele, scene, places, grid, heightAt, lakeAt }) {
  const fails = [], warn = [], n = line.length, END = (n - 1) * 10, num = {};
  // the road: kinks, jumps, grade
  let kinks = 0, steep = 0, maxGrade = 0;
  for (let i = 2; i < n - 2; i++) {
    const a = line[i - 2], b = line[i], c = line[i + 2], h1 = Math.atan2((b[1] - a[1]) * Math.cos(b[0] * Math.PI / 180), b[0] - a[0]), h2 = Math.atan2((c[1] - b[1]) * Math.cos(b[0] * Math.PI / 180), c[0] - b[0]);
    let d = Math.abs(h2 - h1); if (d > Math.PI) d = 2 * Math.PI - d; if (d > 2.6) kinks++;
    const g = Math.abs(ele[i + 1] - ele[i]) / 10; if (g > maxGrade) maxGrade = g; if (g > .2 + 1e-3) steep++;
    if (Math.abs(hv(line[i], line[i + 1]) - 10) > 4) fails.push(`The line jumps at ${(i / 100).toFixed(1)} km.`);
  }
  num.kinks = kinks; num.maxGradePct = +(maxGrade * 100).toFixed(1);
  if (kinks > 3) warn.push(`${kinks} places where the line turns back on itself within 40 m (a recording with stops, or an out-and-back spur).`);
  if (steep) fails.push(`${steep} places steeper than 20 %.`);
  // the ground under the road: no lake, no cliff step
  let wet = 0, off = 0, worst = 0;
  for (let i = 0; i < n; i++) { if (lakeAt && lakeAt(line[i][0], line[i][1])) wet++; const d = Math.abs(heightAt(line[i][0], line[i][1]) - ele[i]); if (d > worst) worst = d; if (d > 12) off++; }
  num.roadInLakeM = wet * 10; num.roadOffGroundM = off * 10; num.worstGapM = +worst.toFixed(1);
  if (wet > 3) fails.push(`${wet * 10} m of the road would lie in a lake.`);
  if (off * 10 > END * .12) warn.push(`${(off / 100).toFixed(1)} km of road stand more than 12 m off the ground (long bridges or tunnels the map does not mark).`);
  // things in the lane: anything placed nearer than 4.6 m to the middle of the road
  const lane = (scene.place || []).filter((q) => q.lateralM != null && Math.abs(q.lateralM) < 4.6 && !q.overRoad).length + (scene.boards || []).filter((b) => b.atM < 0 || b.atM > END).length;
  if (lane) fails.push(`${lane} placed things stand in the lane or off the route.`);
  for (const k of ['boards', 'place']) for (const q of scene[k] || []) if (q.atM != null && (q.atM < 0 || q.atM > END)) fails.push(`A ${k} entry lies off the route (${q.atM} m).`);
  for (const k of ['crowd', 'barriers', 'paint']) for (const q of scene.raceDay?.[k] || []) if (q.fromM < 0 || q.toM > END + 1 || q.toM <= q.fromM) fails.push(`Race day: a ${k} stretch lies off the route.`);
  // weight: what has to be drawn and kept
  const perKm = new Map(); for (const b of places.buildings || []) { const k = Math.floor(b[7] / 1000); perKm.set(k, (perKm.get(k) || 0) + 1); }
  num.buildings = (places.buildings || []).length; num.buildingsWorstKm = Math.max(0, ...perKm.values()); num.placed = (scene.place || []).length;
  num.gridMB = +(((grid.coarse.h.length + grid.fine.h.length) + places.landcover.h.length) / 1e6).toFixed(2);
  if (num.buildingsWorstKm > BUDGET.buildingsPerKm) warn.push(`A kilometre with ${num.buildingsWorstKm} buildings: a city stretch, drawn as simple streets.`);
  if (num.gridMB > BUDGET.gridMB * 4) fails.push(`The ground takes ${num.gridMB} MB, over the limit.`);
  return { ok: !fails.length, fails: [...new Set(fails)].slice(0, 8), warnings: warn, numbers: num };
}
