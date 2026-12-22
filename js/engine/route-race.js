// A route's race day in the engine's kit: the crowds, barriers, start, summits and finish stand where the route's own
// raceDay has them, in its country's colours and cheers.
import { makeRace } from './race.js';
import { bank } from './shoulder.js';
import { COUNTRIES, countryOf, BLUE } from '../world/toolbox/life/race-boards.js';
import { dressFor } from '../world/toolbox/life/regional-dress.js';
import { flagAtlas } from '../world/toolbox/life/race-day.js';

// [new regions, 22 Dec 2026] whose spectators look like the country's own people (regional-dress.js); the routes finished before keep the mix they were judged with
const OWN_LOOK = new Set(['Vietnam', 'Iceland', 'Kenya', 'Rwanda', 'Brazil', 'Britain', 'Canary Islands']), HAIR = ['#1c1613', '#3a2417', '#6b4526', '#c39a55', '#a89a80'];
const lookOf = (c) => { const d = OWN_LOOK.has(c) && dressFor(c); return d ? { id: c, skin: d.skin, hair: (d.hairs || [0]).map((i) => HAIR[Math.min(i, 4)]) } : null; };

const lum = (h) => { const n = parseInt(h.slice(1), 16); return (.2126 * (n >> 16) + .7152 * (n >> 8 & 255) + .0722 * (n & 255)) / 255; };

export function routeRace(world, scene) {
  const C = scene.raceDay; if (!C) return null; const route = world.route, total = route.turnS || (route.total ?? route.dist.at(-1)), T = world.terrain, index = world.index, country = countryOf(scene.region), N = COUNTRIES[country], pal = [BLUE, ...(N?.colors || ['#e8622c', '#18a36a', '#1d2430'])].slice(0, 5);
  const place = (s, d) => { const p = world.at(Math.max(0, Math.min(total, s)), 0), q = world.at(Math.max(0, Math.min(total, s + 4)), 0); return { x: p.x - p.f.z * d, z: p.z + p.f.x * d, y: p.y, a: p.a, grade: (q.y - p.y) / 4, curve: 0 }; };
  // houses keep their ground; so do the bridges' and tunnels' sides
  const snow = (scene.place || []).filter((q) => /_nevec?$/.test(q.asset || '') && q.atM != null).map((q) => ({ ...place(q.atM, (q.side === 'left' ? -1 : 1) * (Math.abs(q.lateralM || 4.6) + 2.5)), r: 6 }));   // (nor in the walls of ploughed snow)
  const G = 24, grid = new Map(); for (const b of [...(T.footprintPlan?.buildings || []), ...snow]) { const r = b.r || 8; for (let i = Math.floor((b.x - r) / G); i <= Math.floor((b.x + r) / G); i++) for (let j = Math.floor((b.z - r) / G); j <= Math.floor((b.z + r) / G); j++) { const k = `${i},${j}`; (grid.get(k) || grid.set(k, []).get(k)).push(b); } }
  const inPoly = (b, x, z) => { const P = b.pts || b.points || b.poly || b.ring; if (!P?.length) return Math.hypot(b.x - x, b.z - z) < (b.r || 8) * .7; let o = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) { const [xi, zi] = Array.isArray(P[i]) ? P[i] : [P[i].x, P[i].z], [xj, zj] = Array.isArray(P[j]) ? P[j] : [P[j].x, P[j].z]; if ((zi > z) !== (zj > z) && x < ((xj - xi) * (z - zi)) / (zj - zi) + xi) o = !o; } return o; };
  const housed = (x, z) => (grid.get(`${Math.floor(x / G)},${Math.floor(z / G)}`) || []).some((b) => inPoly(b, x, z));
  // people stand on what is laid beside the road (a city's pavement, a park drive's bank), else on the land
  const roadY = (x, z) => { const h = index.nearest(x, z, 14); return h && h.d < 10.5 ? { y: route.ele[h.i] + .12, d: h.d } : null; }, land = { heightAt: (x, z) => { const laid = T.avenue?.groundAt(x, z); if (laid != null) return laid; const r = roadY(x, z), g = T.heightAt(x, z); if (!r) return g; const town = world.land.kerb(x, z); if (town && r.d > 3.9) return Math.max(r.y + .05, Math.min(g, r.y + .5)); const y = r.y - bank(r.d); return g > y - 1.1 ? Math.max(y, Math.min(g, r.y + 1)) : r.d < 5.5 ? y : g; } };
  const off = (s) => (C.noCrowd || []).some((q) => s >= q.fromM && s <= q.toM) || (scene.mountainRoad?.tunnels || []).some((q) => s >= q.fromM - 8 && s <= q.toM + 8) || (scene.bridges || []).some((q) => s >= q.fromM - 4 && s <= q.toM + 4);
  const old = [...(scene.oldTown?.stretches || []), ...(scene.andenes?.zones || [])], zones = [], add = (a, b1, fenced, per, rows, sides, lat) => { const b = Math.min(b1, total - 1); let s0 = null; for (let s = a; s < b + 6; s += 6) { const ok = s <= b && !off(s); if (ok && s0 == null) s0 = s; if (!ok && s0 != null) { for (const side of [-1, 1]) if (!sides || (side < 0 ? 'left' : 'right') === sides) zones.push([s0, Math.min(s, b), side, fenced, per, rows, lat && lat[side < 0 ? 0 : 1]]); s0 = null; } } };
  const fences = [...(C.barriers || [])], big = (c) => c.barrier === true || (c.perM ?? 0) >= .7 || (c.rows ?? 0) >= 3 || (C.kom || []).some((k) => k.atM >= c.fromM - 60 && k.atM <= c.toM + 60) || old.some((o) => o.fromM < c.toM && o.toM > c.fromM); for (const c of C.crowd || []) if (c.barrier !== false && c.toM - c.fromM < 3000 && big(c) && !fences.some((f) => c.fromM < f.toM && c.toM > f.fromM)) fences.push(c);
  for (const f of fences) add(f.fromM, f.toM, true, .0001, 0, f.sides); const fencedAt = (s) => fences.some((f) => s >= f.fromM && s <= f.toM);
  for (const c of C.crowd || []) { let a = c.fromM; for (let s = c.fromM; s <= c.toM; s += 20) if (s + 20 > c.toM || fencedAt(s + 20) !== fencedAt(s)) { const e = Math.min(c.toM, s + 20); if (e > a) { zones.push(...[]); const n = zones.length; add(a, e, fencedAt(s), (c.perM ?? .3) * 1.15, c.rows || 1, c.sides, c.lat); for (let i = n; i < zones.length; i++) zones[i].people = true; } a = e; } }
  const L = C.labels || {}, gantries = [], up = (t) => String(t || '').toUpperCase(); const start = C.startM ?? null; if (start != null) gantries.push({ s: Math.max(8, start), l: '', m: up(L.start || 'START'), r: up((scene.title || '').split(',')[0]).slice(0, 22), col: '#2563eb', pillar: 'blue' });
  if (C.finishM) gantries.push({ s: Math.min(C.finishM, total - 12), l: '', m: up(L.finish || 'FINISH'), r: up((scene.title || '').split(',')[0]).slice(0, 22), col: '#d21f2b', pillar: 'red' });
  const kom = (C.kom || []).filter((k) => !gantries.some((g) => Math.abs(g.s - k.atM) < 260) && !off(k.atM)).map((k) => ({ s: k.atM, l: '', m: up(k.title), r: 'KOM', col: '#12806f', pillar: 'teal' }));
  const km = C.flammeRouge && C.finishM > 2500 && !off(C.finishM - 1000) ? { s: C.finishM - 1000, text: up(L.flamme || '1 KM') } : null;
  const msg = [up(scene.title), up((scene.region || '').split(',')[0]), ...(N?.cheers || ['ALLEZ ALLEZ', 'GO GO GO'])].filter((t, i, a) => t && a.indexOf(t) === i), board = (col, o = {}) => ({ col, ink: lum(col) > .62 ? '#1d2430' : '#ffffff', free: lum(col) > .62 ? '#2563eb' : '#dfe9ff', ...o });
  const boards = [board(pal[0]), ...msg.slice(0, 3).map((t, i) => board(pal[(i + 1) % pal.length], { text: t })), board(pal[2 % pal.length]), ...(N?.flag ? [board('#f2efe6', { text: N.name, flag: true })] : []), ...msg.slice(3, 6).map((t, i) => board(pal[(i + 3) % pal.length], { text: t })), board(pal[0]), board(pal[3 % pal.length])].slice(0, 12);
  const fc = N?.flag ? flagAtlas([N.flag]).image : null, flag = (x, X, Y, W, H) => { if (fc) x.drawImage(fc, X, Y, W, H); else { x.fillStyle = BLUE; x.fillRect(X, Y, W, H); } };
  const poles = [], feathers = [], tents = []; let k = 0; for (const c of C.crowd || []) if (c.toM - c.fromM < 3000) for (let s = c.fromM + 14; s < c.toM; s += 38) { if (off(s)) continue; const side = k++ % 2 ? 1 : -1; if (!c.sides || (side < 0 ? 'left' : 'right') === c.sides) poles.push([s, side * (6.4 + (k % 3) * .5), 5 + (k % 3) * .7]); }
  const clear = (s, d, r) => { const p = place(s, d); if (Math.abs(land.heightAt(p.x, p.z) - p.y) > 1.3) return false; for (let a = 0; a < 6; a++) if (housed(p.x + Math.cos(a) * r, p.z + Math.sin(a) * r)) return false; return !(index.nearest(p.x, p.z, 7)?.d < Math.abs(d) - 1.5); };
  for (const g of [gantries[0], gantries[1], ...kom]) if (g) for (const [ds, d] of [[14, 9.5], [-16, 9.2], [22, -9.5]]) if (clear(g.s + ds, d, 3)) tents.push([g.s + ds, d, ['blue', 'white', 'teal'][tents.length % 3]]);
  const ends = (g, a, b) => { if (g) for (const side of [-1, 1]) feathers.push([g.s + a, g.s + b, side, 7.4]); }; ends(gantries[0], 10, 70); ends(gantries[1], -90, -12); for (const q of kom) ends(q, -60, -10);
  const words = (C.paintWords || msg).slice(0, 4), paint = []; let h = 7; const rnd = () => ((h = (h * 16807) % 2147483647) / 2147483647); for (const p of C.paint || []) { const n = Math.min(60, ((p.toM - p.fromM) / 1000) * (p.perKm || 8) * .6); for (let i = 0; i < n; i++) { const s = p.fromM + rnd() * (p.toM - p.fromM); if (!off(s)) paint.push([s, (rnd() - .5) * 2.4, paint.length % 4]); } }
  const near = (x, z) => { const q = index.nearest(x, z, 12); return q && q.d < 3.7; };
  return makeRace(land, { total, place, free: (x, z) => !housed(x, z) && !near(x, z) }, { zones, gantries, kom, km, boards, flag, words, paint, poles: poles.filter(([s, d]) => clear(s, d, .6)), feathers, tents, shirts: C.fanShirts, look: lookOf(country) });
}
