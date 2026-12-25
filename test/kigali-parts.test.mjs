// Kigali's own parts (25 Dec 2026): the houses and boards, the lights on the hills, the dome's rings, the moto-taxi company, and what the route promises.
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync, readdirSync } from 'node:fs';
import { RWANDA, RWANDA_SHOPS, wideKgl, uprightKgl } from '../js/world/toolbox/city/kinds-rwanda.js';
import { share } from '../js/world/toolbox/effects/hill-homes.js';
import { onProfile } from '../js/world/toolbox/effects/ring-lights.js';
import { escortAim, latAt } from '../js/world/toolbox/city/street-movers.js';
const read = (f) => JSON.parse(readFileSync(new URL(`../${f}`, import.meta.url), 'utf8')), scene = (id) => read(`routes/scenes/${id}.json`), S = scene('kigali');

test('every kind is whole and sells something; no board is empty', () => { for (const [k, q] of Object.entries(RWANDA)) { assert.ok(k.startsWith('kg-') && q.minM < q.maxM && q.walls.length > 3 && RWANDA_SHOPS[k].length, k); assert.ok(Math.abs(q.mix.reduce((a, [, w]) => a + w, 0) - 1) < 1e-9, k); if (q.back) assert.ok(RWANDA[q.back[0]], k); } for (let i = 0; i < 104; i++) assert.match(wideKgl(i), /^\S+.* \S/); for (let i = 0; i < 96; i++) assert.ok(uprightKgl(i).length > 2); });
test('the lights on the hills come on as the cobbles are climbed, and are all lit at the finish', () => { const K = S.hillHomes.keys; assert.equal(share(K, 0), share(K, 11000)); assert.ok(share(K, 12700) > share(K, 11300) && share(K, 13960) > share(K, 12700)); assert.equal(share(K, 15600), 1); const H = read(S.hillHomes.file); assert.equal(H.homes.length % 9, 0); assert.ok(H.homes.length / 9 > 5000); });
test('the rings follow the dome', () => { const P = S.ringLights[0].profile, a = onProfile(P, 1), b = onProfile(P, 60); assert.ok(a.r > b.r && a.r < 66 && b.dr < 0); assert.ok(Math.abs(Math.hypot(b.dr, b.dh) - 1) < 1e-9); });
test('the company keeps near the rider, stays in its lane and pulls away at the end', () => {
  const m = S.street.movers.find((q) => q.kind === 'escort'); assert.ok(m && m.off.length > 15); for (let t = 0; t < 200; t += 7) for (const [i, [off]] of m.off.entries()) { const d = escortAim(m, off, 9000, t, i) - 9000 - off; assert.ok(Math.abs(d) < 5); } assert.ok(escortAim(m, 0, m.toM + 60, 0, 0) - m.toM > 300); assert.ok(escortAim(m, 0, m.fromM - 10, 0, 1) < m.fromM - 80);
  for (let s = m.fromM; s < m.toM; s += 50) for (const [, , out] of m.off) assert.ok(latAt(m.lats, s) + out < -4.9 && latAt(m.lats, s) + out > -8.3); });
test('the ride: two climbs, setts all the way up Kimihurura, the dome, no memorial', () => {
  const z = S.road.zones.find((q) => q.surface === 'cobble'); assert.ok(z.toM - z.fromM > 1200); const seg = read('routes/cities/kigali-segments.json').segments; assert.deepEqual(seg.map((q) => q.name), ['Kigali Golf', 'Kimihurura']); assert.ok(seg[1].avgGradePct > 5.2); assert.equal(S.street.items.filter((q) => q.asset === 'kg_dome').length, 1); assert.ok(!/memorial|genocide/i.test(JSON.stringify(S))); });
test('no other route asks for them', () => { for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url))) if (/^[a-z]+\.json$/.test(f) && f !== 'kigali.json') { const q = scene(f.slice(0, -5)); assert.ok(!q.hillHomes && !q.ringLights && !q.road?.settRough && q.cityBlocks?.boards !== 'kgl' && !(q.street?.movers || []).some((m) => m.kind === 'escort'), f); } });
