// Where along a ride a famous sight can be seen, and the slow camera turns ("glances", js/world/world.js _glance) that show it. [sights, 23 Dec 2026]
//   node tools/sights/find.mjs <route> [--all]        the wishes are tools/sights/wishes.json: { route: [{ name, lat, lon, topM (its top over the sea) | upM (over its ground), wideM, wants: 1–3, maxDeg, from, to, minLenM }] }
//   node tools/sights/find.mjs <route> --json         only the glances, as the scene holds them
// A stretch counts where the land and the map's houses leave the top clear (≥ .8° or a third of its height), it stands ≤ maxDeg off the road and it is not in a tunnel; the largest, steadiest and least turned win.
import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
if (!process.argv[1]) process.argv[1] = '';
globalThis.document ||= { createElement: () => ({ getContext: () => null }) }; process.chdir(fileURLToPath(new URL('../../', import.meta.url)));
const R = new URL('../../', import.meta.url).href, { loadSceneSync } = await import(R + 'tools/qc_course.mjs'), { buildCatalogRoute } = await import(R + 'js/routes.js'), { makeProjection, makeRouteIndex } = await import(R + 'js/world/geo.js'), { landscapeBuilder } = await import(R + 'js/world/toolbox/landscape/index.js'), { planFootprints } = await import(R + 'js/world/toolbox/structures/footprints.js');
const DEG = 180 / Math.PI, wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));

export function world(id) {
  const item = JSON.parse(fs.readFileSync('routes/parks/index.json')).find((r) => r.id === id), scene = loadSceneSync(`routes/scenes/${id}.json`), route = buildCatalogRoute(fs.readFileSync(item.file, 'utf8'), item); route.scene = scene;
  const mid = (a) => { let l = 1e9, h = -1e9; for (const v of a) { l = Math.min(l, v); h = Math.max(h, v); } return (l + h) / 2; }, proj = makeProjection(mid(route.lat), mid(route.lon)), index = makeRouteIndex(route, proj), L = landscapeBuilder(scene)(scene, proj, index, route), F = scene.buildings || scene.placesFile ? planFootprints(scene, proj, index) : null, G = 80, houses = new Map();
  for (const b of F?.buildings || []) { const k = `${Math.floor(b.x / G)},${Math.floor(b.z / G)}`; (houses.get(k) || houses.set(k, []).get(k)).push({ x: b.x, z: b.z, r: (b.r || 8) * .8, top: L.heightAt(b.x, b.z) + (b.h ?? b.height ?? 7) }); }
  const T = (scene.mountainRoad?.tunnels || []).concat(scene.tunnels || []);
  // (a street of town houses hides all but what stands at its end; the camera swings out behind the rider, away from the sight: not into a crowd, a house or a bank)
  const span = (l) => (l || []).map((q) => [q.fromM ?? 0, q.toM ?? 0]), town = span(scene.oldTown?.stretches), crowd = span([].concat(scene.raceDay || []).flatMap((r) => r.crowd || [])), hit = (l, m, e) => l.some(([a, b]) => m > a - e && m < b + e);
  const shut = (m, yaw, f, fx, fz) => { if (hit(town, m, 30) && Math.abs(yaw) > 9) return true; if (Math.abs(yaw) < 10) return false; if (hit(crowd, m, 15)) return true; const a = Math.atan2(fz, fx) + Math.max(-55, Math.min(55, yaw)) / DEG, x = f.x - Math.cos(a) * 11, z = f.z - Math.sin(a) * 11; return (L.heightAt(x, z) ?? 0) > f.y + 1.6 || houseAt(x, z) > f.y; };
  const houseAt = (x, z) => { const i = Math.floor(x / G), j = Math.floor(z / G); let t = -1e9; for (let a = -1; a < 2; a++) for (let c = -1; c < 2; c++) for (const b of houses.get(`${i + a},${j + c}`) || []) if (Math.hypot(b.x - x, b.z - z) < b.r) t = Math.max(t, b.top); return t; };
  return { id, scene, route, proj, index, L, shut, end: route.turnS || route.total, houseAt, dark: (m) => T.some((t) => m > (t.fromM ?? 0) - 40 && m < (t.toM ?? 0) + 40) };
}
export function look(W, w) {
  const o = W.proj.toLocal(w.lat, w.lon), foot = W.L.heightAt(o.x, o.z), top = Math.max(w.topM ?? foot + (w.upM ?? 30), w.topM ? foot + 2 : -1e9), S = [], step = 20;
  for (let m = Math.max(80, w.from ?? 0); m < Math.min(W.end - 40, w.to ?? 1e9); m += step) {
    const f = W.L.frameAt(m), g = W.L.frameAt(m + 25), fx = g.x - f.x, fz = g.z - f.z, dx = o.x - f.x, dz = o.z - f.z, D = Math.hypot(dx, dz), yaw = wrap(Math.atan2(dz, dx) - Math.atan2(fz, fx)) * DEG, eye = f.y + 3.2; let hid = -90, by = '';
    for (let t = 14; t < D - (w.wideM || 40) * .5; t += Math.max(8, t * .015)) { const x = f.x + dx * t / D, z = f.z + dz * t / D, h = Math.max(W.L.heightAt(x, z) ?? -1e9, t < 700 ? W.houseAt(x, z) : -1e9), a = Math.atan2(h - eye, t) * DEG; if (a > hid) { hid = a; by = t; } }
    const up = Math.atan2(top - eye, D) * DEG, low = top - foot < 25 ? -90 : Math.atan2(foot - eye, D) * DEG, seen = up - Math.max(hid, low), wide = 2 * Math.atan2((w.wideM || 40) / 2, D) * DEG, big = Math.sqrt(Math.max(0, seen) * Math.min(wide, 40));
    S.push({ m, yaw, D, seen, tall: Math.min(up - low, up - Math.max(low, -2)), big: seen > Math.min(.8, .34 * (up - low)) && !W.dark(m) && !W.shut(m, yaw, f, fx, fz) ? big : 0, hid, by });
  } return { S, foot, top };
}
export function solve(W, w) {
  const { S, foot, top } = look(W, w), max = w.maxDeg ?? 55, out = [], used = []; const val = (s) => (Math.abs(s.yaw) > max + 8 ? 0 : s.big * (1 - .55 * Math.abs(s.yaw) / max));
  for (let n = 0; n < (w.wants ?? 1); n++) {
    let best = null; for (const len of [420, 320, 240, 180, w.minLenM ?? 140]) { const k = Math.round(len / 20); for (let i = 0; i + k < S.length; i++) { const a = S[i].m, b = S[i + k].m; if (used.some(([c, d]) => a < d + 900 && b > c - 900)) continue; let sum = 0, bad = 0, turn = 0; for (let j = i; j <= i + k; j++) { const v = val(S[j]); sum += v; bad += v === 0; if (j > i) turn += Math.abs(wrap((S[j].yaw - S[j - 1].yaw) / DEG)) * DEG; } if (bad > k * .18) continue; const q = sum / (k + 1) * Math.sqrt(len / 240) * (1 - Math.min(.6, turn / 260)); if (!best || q > best.q) best = { q, i, k }; } }
    if (!best || best.q < (w.least ?? .5)) break; const P = S.slice(best.i, best.i + best.k + 1), a = P[0].m, b = P.at(-1).m; used.push([a, b]); const ys = P.map((p) => Math.abs(p.yaw)), mx = Math.max(...ys);
    out.push({ g: { fromM: a, toM: b, lat: w.lat, lon: w.lon, topM: Math.round(top - foot), maxDeg: Math.min(max, Math.max(14, Math.ceil(mx))), backM: w.backM ?? 5, clearM: w.clearM ?? 110, wideDeg: w.wideDeg ?? 5, easeM: Math.min(90, Math.round((b - a) * .3)) }, q: best.q, info: `km ${(a / 1000).toFixed(2)}–${(b / 1000).toFixed(2)}  yaw ${P[0].yaw.toFixed(0)}…${P.at(-1).yaw.toFixed(0)}°  ${(P[P.length >> 1].D / 1000).toFixed(2)} km off  shows ${P[P.length >> 1].seen.toFixed(1)}° of ${P[P.length >> 1].tall.toFixed(1)}°` });
  } return { out, S };
}
if (process.argv[1]?.endsWith('find.mjs')) {
  const id = process.argv[2], wish = JSON.parse(fs.readFileSync('tools/sights/wishes.json'))[id] || [], W = world(id), J = [];
  for (const w of wish) { const { out, S } = solve(W, w); if (process.argv.includes('--json')) { J.push(...out.map((o) => o.g)); continue; } const ok = S.filter((s) => s.big > 0); console.log(`${id} · ${w.name}: clear on ${(ok.length / S.length * 100).toFixed(0)} % of the ride${out.length ? '' : '   NO GOOD STRETCH'}`); for (const o of out) console.log('   ', o.info, ' score', o.q.toFixed(2)); if (!out.length) { const T = S.slice().sort((a, b) => (b.seen - Math.abs(b.yaw) / 40) - (a.seen - Math.abs(a.yaw) / 40)).slice(0, 3); for (const s of T) console.log(`      nearest: km ${(s.m / 1000).toFixed(2)} yaw ${s.yaw.toFixed(0)}° ${(s.D / 1000).toFixed(2)} km, ${s.seen.toFixed(1)}° shows; hidden by land ${s.by ? s.by.toFixed(0) + ' m off' : '-'}`); } }
  if (process.argv.includes('--json')) console.log(JSON.stringify(J.sort((a, b) => a.fromM - b.fromM)));
}
