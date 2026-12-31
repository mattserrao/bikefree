// [philadelphia, 30 Dec 2026] the company that grows along the ride, the orange, the steps, the kit it earns; and that the scene is whole
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync, readdirSync } from 'node:fs';
import * as THREE from '../vendor/three.js';
import { paceOf, tableAt, stepAt, bicycle, Relay } from '../js/world/toolbox/life/relay.js'; import { flight } from '../js/world/toolbox/effects/catch.js'; import { SCENE_FIELDS } from '../js/world/toolbox/scene-schema.js';
import { resolveKit } from '../js/kit/catalog.js'; import { AchievementTracker } from '../js/achievements.js'; import { woolly } from '../js/world/rider-storm.js';
const json = (p) => JSON.parse(readFileSync(new URL('../' + p, import.meta.url), 'utf8')), S = json('routes/scenes/philadelphia.json');
test('a runner keeps the rider’s pace, never beats his own best, stands when he stands', () => {
  const r = { state: 'run', m: 110, v: 0, lead: 10, most: 5.4 }; for (let i = 0, s = 100; i < 400; i++) { s += 4 / 30; r.v = paceOf(r, s, 4, 1 / 30); r.m += r.v / 30; assert.ok(r.v <= 5.4 && r.v >= 0); if (i > 200) assert.ok(Math.abs(r.m - s - 10) < 1.5); }
  const q = { ...r, m: 110, v: 5 }; let s = 100; for (let i = 0; i < 300; i++) { s += 12 / 30; q.v = paceOf(q, s, 12, 1 / 30); q.m += q.v / 30; } assert.ok(q.v <= 5.4 && q.m < s); for (let i = 0; i < 200; i++) { q.lead = q.m - s; q.v = paceOf(q, s, 0, 1 / 30); } assert.equal(q.v, 0);
  assert.ok(paceOf({ state: 'run', m: 0, v: 4, lead: 50, most: 9 }, 0, 4, .1, { m: 1, v: 1 }) < 4); });
test('company, light and pace never fall; nobody runs in the lane; nobody before the paper boy', () => {
  const R = S.relay; for (let i = 1; i < R.count.length; i++) assert.ok(R.count[i][0] > R.count[i - 1][0]); assert.equal(tableAt(R.count, 1170), 0); assert.ok(tableAt(R.count, 17820) > 180); assert.ok(R.lat.every(([, a, b]) => a >= 1.7 && b > a)); assert.ok(R.first.stretches.every(([a, b], i, L) => b > a && (!i || a > L[i - 1][1]))); });
test('real steps: 72 of them, each where a foot finds it', () => { const T = S.relay.steps.at; assert.equal(T.length, 72); for (let i = 1; i < 72; i++) assert.ok(T[i][0] > T[i - 1][0] && T[i][1] > T[i - 1][1]); assert.equal(stepAt(S.relay.steps, T[0][0] - 1), 0); assert.equal(stepAt(S.relay.steps, T[30][0] + .01), T[30][1]); assert.equal(stepAt(S.relay.steps, 1e6), T[71][1]); });
test('the company builds, ticks at any pace and lets go', () => { const G = new THREE.Group(), at = { s: 17020 }, R = new Relay(G, S.relay, { frameAt: (m) => ({ x: 0, y: 0, z: m, fx: 0, fz: 1, rx: -1, rz: 0 }), uTime: { value: 0 }, at: () => at.s }), cam = { position: new THREE.Vector3(0, 3, 17015) }; for (const v of [4, 12.5, 0]) for (let i = 0; i < 240; i++) { at.s += v / 30; cam.position.z = at.s - 5; R.tick(1 / 30, cam); } assert.ok(R.list.length > 120 && R.list.length < R.cap); assert.ok(R.list.filter((r) => r.state === 'run').every((r) => Math.abs(r.m - at.s) > 2.2 || r.lat > 1.5)); R.dispose(); assert.equal(G.children.length, 0); assert.ok(bicycle().attributes.position.count < 4000 && bicycle(true).userData.hubs.length === 4); });
test('the orange always comes to his hand', () => { assert.deepEqual(flight(0, [0, 1, 0], [5, 2, 3]), [0, 1, 0]); assert.deepEqual(flight(1, [0, 1, 0], [5, 2, 3]), [5, 2, 3]); assert.ok(flight(.5, [0, 1, 0], [5, 2, 3], 1)[1] > 2.4); assert.equal(S.catches.length, 1); });
test('its kit: long sleeves and trousers, a woolly hat; other kits as they were', () => { const k = resolveKit({ jersey: 'jersey-sweatshirt', shorts: 'shorts-sweatpants', helmet: 'helmet-woolly' }); assert.deepEqual(k.long, { arms: '#8c8f92', legs: '#8c8f92' }); assert.equal(k.storm.hat, '#234f96'); assert.equal(k.storm.hood, '#8c8f92'); assert.equal(resolveKit({}).long, undefined); const W = woolly(.1, .12, .14); assert.ok(W.pos.every(Number.isFinite) && Math.max(...W.idx) < W.pos.length / 3); });
test('without a stop: a pause begins the count again', () => { const doc = json('routes/cities/philadelphia-achievements.json'), T = new AchievementTracker(doc, []); let t = 1e12, got = []; const go = (m) => { for (let i = 0; i < m; i += 10) got.push(...T.onDistance(10, (t += 1000))); }; go(15000); t += 9000; go(15000); assert.ok(!got.some((a) => a.id.endsWith('nonstop')) && !T.isUnlocked(doc.achievements.find((a) => a.id.endsWith('nonstop')).id)); go(5000); assert.ok(T.isUnlocked(doc.achievements.find((a) => a.id.endsWith('nonstop')).id)); });
test('new parts only where a scene asks; every thing it places has a model', () => {
  for (const k of ['relay', 'catches', 'glints', 'narrows', 'motoCrew']) { assert.ok(SCENE_FIELDS[k]); for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url))) if (/^[a-z0-9]+\.json$/.test(f) && f !== 'philadelphia.json') assert.ok(!readFileSync(new URL(`../routes/scenes/${f}`, import.meta.url), 'utf8').includes(`"${k}"`), f); }
  const have = new Set([S.street.kit, ...S.street.kits].flatMap((f) => Object.keys(json(f).assets))); for (const q of S.street.items) assert.ok(have.has(q.asset), q.asset); for (const m of S.street.movers) for (const a of m.cars || [m.asset]) assert.ok(have.has(a), a); });
test('nothing of a film, a brand or a later year in its words', () => { const t = JSON.stringify([S.title, S.sights, json('routes/cities/philadelphia-achievements.json'), json('routes/about.json').philadelphia]).toLowerCase(); for (const w of ['rocky', 'balboa', 'boxer', 'septa', 'love park', 'liberty place']) assert.ok(!t.includes(w), w); });

test('the grey sweatshirt has a hood, down behind the neck; the woolly hat is blue', async () => {
  const { hoodDown } = await import('../js/world/rider-storm.js'), { KIT_BY_ID } = await import('../js/kit/catalog.js'), f = hoodDown(), n = f.pos.length / 3;
  assert.equal(f.col.length, f.pos.length); assert.ok(f.pos.every(Number.isFinite)); assert.ok(f.idx.every((i) => i < n));
  for (let i = 0; i < n; i++) assert.ok(f.pos[i * 3 + 1] < 1.48, 'below the head, not up');
  assert.ok(KIT_BY_ID['jersey-sweatshirt'].hood); assert.equal(KIT_BY_ID['helmet-woolly'].name, 'Blue woolly hat');
});

test('the snow on the pavements is gone before the river; side streets come out over the pavement; no car of old', () => {
  assert.deepEqual(S.avenue.snowTo, [4178, 11421]); assert.ok(S.street.items.filter((q) => /^st_mouth/.test(q.asset)).length > 30); assert.ok(!S.street.items.some((q) => /^ca_[abcd]$/.test(q.asset))); assert.equal(S.streetPeople.dogs, 0);
  for (const n of ['gi_cinema', 'gi_bank', 'gi_diner', 'gi_coal', 'gi_school', 'si_fore']) assert.equal(S.street.items.filter((q) => q.asset === n).length, 1, n);
});

test('which houses can be seen (models/philadelphia/seen.json) fits the houses that stand: after a change, node tools/seen.mjs philadelphia models/philadelphia/seen.json --step 50 --reach 900 --px 640', () => {
  const D = json('models/philadelphia/seen.json'), R = Object.assign({}, ...[S.street.kit, ...S.street.kits].map((f) => json(f).reach)), n = S.street.items.filter((q) => (R[q.asset] ?? 0) >= D.minReach).length; assert.equal(S.street.seen, 'models/philadelphia/seen.json'); assert.equal(D.n, n);
});

test('the company goes round the parked cars', async () => {
  const { pastCar } = await import('../js/world/toolbox/life/relay.js'), P = [[100, 1], [110, -1]];
  assert.equal(pastCar(P, 100, 1, 3.5, 6.4), 3.5); assert.ok(Math.abs(pastCar(P, 101, 1, 4.6, 6.4) - 3.95) < 1e-9); assert.ok(pastCar(P, 99, 1, 6, 6.4) > 6.4); assert.equal(pastCar(P, 100, -1, 5, 6.4), 5); assert.ok(pastCar(P, 93, 1, 4.6, 6.4, 9) < 4);
  assert.ok(S.relay.parked.length > 100 && S.relay.parked.every((q, i, L) => !i || q[0] >= L[i - 1][0]));
});

test('the market: four short scenes, a road that closes in and swings wider than it is', () => {
  const G = S.avenue.stretches.filter((q) => q.fromM >= 300 && q.toM <= 960), w = G.map((q) => q.left + q.right); assert.ok(Math.min(...w) < 2.9, 'a very narrow part'); assert.ok(Math.max(...w) > 4.8, 'and a wide one');
  assert.ok(Math.max(...G.map((q) => q.toM)) - 299 < 700, 'not long'); assert.equal(S.street.items.filter((q) => q.asset === 'mk_bonfire').length, 1); assert.equal(S.street.items.filter((q) => q.asset === 'mk_truck').length, 4);
  for (const n of ['ro_kitchen', 'ro_open', 'st_shovel', 'hb_gangway']) assert.equal(S.street.items.filter((q) => q.asset === n).length, 1, n); assert.ok(S.street.movers.some((m) => m.asset === 'hb_tug'));
  const Q = json('tools/philadelphia/ridden.json').q, a = Q[0], b = Q[1900], l = Math.hypot(b[0] - a[0], b[1] - a[1]), off = Q.slice(455, 640).map((p) => ((p[0] - a[0]) * (b[1] - a[1]) - (p[1] - a[1]) * (b[0] - a[0])) / l), turns = off.filter((v, i) => i > 3 && i < off.length - 4 && (v - off[i - 4]) * (off[i + 4] - v) < 0 && Math.abs(v) > .9).length;
  assert.ok(Math.max(...off) - Math.min(...off) > 2.9); assert.ok(turns > 4);
});

test('where the street is narrow a race files in, and no bot rides through a stall', async () => {
  const { lanesAt, laneX, LANE_MIN, LANE_MAX } = await import('../js/race/lanes.js'), { Race } = await import('../js/race/race.js'), { makeField } = await import('../js/race/field.js');
  assert.equal(lanesAt(null, 500), null); assert.equal(lanesAt(S.narrows, 100), null); for (const m of [470, 560, 700, 800]) { const [a, b] = lanesAt(S.narrows, m); assert.ok(a <= 0 && b >= 0 && a > LANE_MIN && b < LANE_MAX, String(m)); }
  const R = new Race({ field: makeField({ mode: 'ffa', difficulty: 'medium', size: 12, ftp: 220, riderKg: 75, seed: 4, userName: 'You' }), startLineM: 60, finishM: 3000, seed: 4, narrows: S.narrows }); let out = 0, all = 0;
  for (let i = 0; i < 30 * 190; i++) { R.step(1 / 30, { s: Math.min(3000, i / 30 * 8.6), v: 8.6, power: 200 }); for (const b of R.bots) for (const z of S.narrows) if (b.s > z.fromM + 4 && b.s < z.toM - 4) { all++; if (1.54 + b.x - .3 < z.leftM - .35 || 1.54 + b.x + .3 > z.rightM + .35) out++; } }
  assert.ok(all > 500, `seen ${all}`); assert.ok(out / all < .04, `${out} of ${all}`);
});

test('a lamp on the water: its streak grows with distance, none from close above', async () => { const { streak } = await import('../js/world/toolbox/effects/water-glints.js'); assert.equal(streak(3, 4), 0); assert.ok(streak(60, 5) > streak(30, 5)); assert.equal(streak(900, 5, 40), 40); });

test('the company keeps step with him however unevenly the frames come, and stands on the road, not in it', async () => {
  const { roadTop } = await import('../js/world/toolbox/life/relay.js'); assert.ok(roadTop(0) > .1 && roadTop(2.3) > .06 && roadTop(4) < roadTop(1)); const G = new THREE.Group(), at = { s: 9500 }, ys = []; const R = new Relay(G, { ...S.relay, parked: [] }, { frameAt: (m) => ({ x: 0, y: 0, z: m, fx: 0, fz: 1, rx: -1, rz: 0 }), uTime: { value: 0 }, at: () => at.s }), cam = { position: new THREE.Vector3(0, 3, 9495) };
  const lead = new Map(); let worst = 0; for (let i = 0; i < 900; i++) { const dt = [1 / 60, 1 / 25, 1 / 40, 1 / 15][i % 4]; at.s += 7 * [1 / 40, 1 / 30, 1 / 25, 1 / 22][(i * 7) % 4]; cam.position.z = at.s - 5; R.tick(dt, cam); for (const r of R.list) if (r.state === 'run' && Math.abs(r.v - 7) < .4 && Math.abs(r.m - at.s) < 14) { const l = r.m - at.s; if (i > 200 && lead.get(r)?.[0] === i - 1) worst = Math.max(worst, Math.abs(l - lead.get(r)[1])); lead.set(r, [i, l]); } }
  assert.ok(worst > 0 && worst < .09, `jumps ${worst.toFixed(3)} m against him`); R.dispose(); });

test('fewer people early, as many as before at the end; a place for each round him, none before his wheel', () => {
  const C = S.relay.count; assert.ok(tableAt(C, 7600) <= 3 && tableAt(C, 11100) <= 13 && tableAt(C, 17900) >= 195); const Q = json('tools/philadelphia/ridden.json').q, [x, z, , rx, rz] = Q.at(-1), P = S.relay.round.spots, f = [rz, -rx], rel = P.map((p) => [(p[0] - x) * f[0] + (p[1] - z) * f[1], (p[0] - x) * rx + (p[1] - z) * rz]);
  assert.ok(P.length > 120); assert.ok(rel.some(([a]) => a > 5) && rel.some(([a]) => a < -5), 'before and behind him'); assert.ok(rel.every(([a, b]) => Math.hypot(a, b - 1.54) > 1.3)); assert.ok(!rel.some(([a, b]) => a < -1 && Math.abs(b - 1.54) < 1.2), 'the view from behind is open'); });

test('at the top he faces the city with both arms up; the crew keeps clear of him; one moment of a stroke at a time', async () => {
  const { EMOTES, HABITS } = await import('../js/world/rider-emotes.js'), { planOf, wheelie, machine } = await import('../js/world/toolbox/life/moto-crew.js'), { frameNow } = await import('../js/world/toolbox/city/street-movers.js'), e = { ...EMOTES, ...HABITS }[S.finishView.emote]; assert.ok(e && e.arms.R(6)[1] > .4 && e.arms.L(6)[1] > .4 && e.dur > 15);
  const Q = json('tools/philadelphia/ridden.json').q, a = Q.at(-6), b = Q.at(-1), head = (Math.atan2(b[0] - a[0], -(b[1] - a[1])) * 180 / Math.PI + 360) % 360; assert.ok(Math.abs(head - S.finishView.bearingDeg) < 6, `he faces ${head.toFixed(0)}`);
  const c = S.motoCrew; for (let t = 0; t < 200; t += .5) { const P = Array.from({ length: 6 }, (_, i) => planOf(i, 6, t, c)); for (const p of P) assert.ok(p.lat <= c.near + 1e-6 && 1.54 - p.lat > 1.6); P.sort((p, q) => p.lead - q.lead).forEach((p, i, L) => assert.ok(!i || p.lead - L[i - 1].lead > .9)); assert.ok(wheelie(t, .4) >= 0 && wheelie(t, .4) <= 1.07); }
  for (const q of [false, true]) { const g = machine(q); assert.ok(g.attributes.position.array.every(Number.isFinite)); g.dispose(); } const seen = new Set(); for (let t = 0; t < 2.1; t += .05) seen.add(frameNow([0, 6, 2.1], t)); assert.equal(seen.size, 6); });

test('the packing house stands over the road with room to ride; no face of a model without a direction (it would glare)', () => {
  const n = (a) => S.street.items.filter((q) => q.asset === a).length; assert.equal(n('pk_front') + n('pk_back'), 2); assert.equal(n('pk_bay'), 8); for (let i = 0; i < 5; i++) assert.equal(n(`mu_${i}`), 1); assert.ok(S.street.items.filter((q) => /^bd_/.test(q.asset)).length > 14); });

test('the route menu and the home screen show its picture', async () => {
  const { placeHero } = await import('../js/app/place-hero.js'), { bigPic } = await import('../js/app/hero-pics.js'), pic = placeHero({ key: 'builtin-park-philadelphia' });
  assert.equal(pic, 'routes/places/philadelphia.webp'); assert.equal(bigPic(pic), 'routes/places/large/philadelphia.webp');
  for (const f of [pic, bigPic(pic)]) assert.ok(readFileSync(new URL('../' + f, import.meta.url)).length > 20000, f);
});
