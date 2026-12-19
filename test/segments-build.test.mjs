// Timed segments and achievements on every map (11 Dec 2026, map review; tools/segments/build_segments.mjs): the generator's
// pieces (the climb and flat finders, the road chains, the checks), its outputs (each map's segments and achievements files,
// valid and up to date, the index of the maps that have them), the detection riding them (a graph map's segment ridden
// along its own road, a scene's whole route ridden as the app builds it: each segment timed once, the right way only), the
// map a route's segments come from (graph or scene), the gantries' banners and the scene gantries on a stand-in route.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import * as S from '../tools/segments/lib.mjs';
import { MAPS } from '../tools/segments/maps.mjs';
import { segmentMapsIndex } from '../tools/segments/build_segments.mjs';
import { SegmentTracker, validateSegments, segmentMapOf, sceneIdOf } from '../js/segments.js';
import { AchievementTracker, validateAchievements } from '../js/achievements.js';
import { buildCatalogRoute } from '../js/routes.js';
import { routeAt } from '../js/gpx.js';

const read = (p) => JSON.parse(readFileSync(new URL(`../${p}`, import.meta.url), 'utf8'));
const types = (ev) => ev.filter((e) => e.type !== 'abort').map((e) => `${e.type}:${e.seg.id}`);

// ---------- The generator's pieces ----------
const line = (eles, step = 10) => eles.map((ele, i) => ({ lat: 40 + (i * step) / 110540, lon: -80, ele, s: i * step }));

test('bestClimb: the most net rise, its flat feet trimmed; findClimbs: each climb past a dip', () => {
  const P = line([...Array(20).fill(100), ...Array.from({ length: 50 }, (_, i) => 100 + i * 0.8), ...Array(20).fill(140)]);
  const c = S.bestClimb(P);
  assert.ok(c.rise > 35 && c.rise < 41, `${c.rise}`);
  assert.ok(P[c.i].s >= 100 && P[c.i].s <= 250, `foot at ${P[c.i].s}`);
  assert.ok(P[c.j].s >= 640 && P[c.j].s <= 740, `top at ${P[c.j].s}`);
  const two = line([...Array.from({ length: 40 }, (_, i) => i * 1.5), ...Array.from({ length: 30 }, (_, i) => 58 - i * 1.5), ...Array.from({ length: 40 }, (_, i) => 15 + i * 1.5)]);
  const cl = S.findClimbs(two, { minGain: 30, dipM: 10 });
  assert.equal(cl.length, 2);
  assert.equal(S.bestClimb(line([50, 40, 30, 20])), null, 'all downhill: no climb');
});

test('flatWindow: the flattest stretch of a length; verdict: what holds, what doesn\'t', () => {
  const P = line([...Array.from({ length: 60 }, (_, i) => i * 0.6), ...Array(60).fill(36)]);
  const w = S.flatWindow(P, 400);
  assert.ok(P[w.i].s >= 590, `flat from ${P[w.i].s}`);
  const st = S.stats(P.slice(w.i, w.j + 1));
  assert.ok(Math.abs(st.avgGradePct) < 0.5);
  assert.equal(S.verdict({ kind: 'sprint', lengthM: 400, avgGradePct: 0.2 }), null);
  assert.match(S.verdict({ kind: 'sprint', lengthM: 400, avgGradePct: 3 }), /not flat/);
  assert.match(S.verdict({ kind: 'climb', lengthM: 900, eleStart: 100, eleEnd: 110, avgGradePct: 1.1 }), /rises only/);
  assert.equal(S.verdict({ kind: 'climb', lengthM: 900, eleStart: 100, eleEnd: 160, avgGradePct: 6.7 }), null);
});

test('chainFor: the longest run of a road\'s edges, end to end; chainProfile: their samples in order, with the edge runs', () => {
  // n0 —a— n1 —b— n2 —c— n3, and a spur n1 —d— n4 of the same name, and another road n2 —x— n5
  const pts = (a, b) => Array.from({ length: 11 }, (_, i) => [a[0] + (b[0] - a[0]) * i / 10, a[1] + (b[1] - a[1]) * i / 10, i]);
  const N = { n0: [40, -80], n1: [40.001, -80], n2: [40.002, -80], n3: [40.003, -80], n4: [40.001, -80.0005], n5: [40.002, -80.001] };
  const E = [['a', 'n0', 'n1', 'Hill Road'], ['b', 'n2', 'n1', 'Hill Road'], ['c', 'n2', 'n3', 'Hill Road'], ['d', 'n1', 'n4', 'Hill Road'], ['x', 'n2', 'n5', 'Other']];
  const G = { edges: E.map(([id, from, to, name]) => { const p = pts(N[from], N[to]); const cum = [0]; for (let i = 1; i < p.length; i++) cum.push(cum[i - 1] + S.haversine(p[i - 1], p[i])); return { id, from, to, name, kind: 'residential', pts: p, cum, L: cum.at(-1), bridges: [] }; }) };
  const ch = S.chainFor(G, { roads: ['^Hill Road$'] });
  const keys = ch.map((c) => `${c.edge.id}${c.dir > 0 ? '+' : '-'}`).join(' ');
  assert.ok(keys === 'a+ b- c+' || keys === 'c- b+ a-', keys);
  assert.equal(ch.length, 3, 'the spur is shorter than the through road');
  const P = S.chainProfile(ch);
  assert.ok(Math.abs(P.at(-1).s - 333) < 5, `${P.at(-1).s}`);
  for (let i = 1; i < P.length; i++) assert.ok(P[i].s - P[i - 1].s > 5 && P[i].s - P[i - 1].s < 15, 'no doubled junction sample');
  const runs = S.edgeRuns(P);
  assert.equal(runs.length, 3);
  assert.ok(runs.some((r) => r.edge === 'b' && r.dir === '-'), 'b ridden against its own direction');
});

test('the scene helpers: a climb refined to its foot and top; a stretch ridden the other way runs downward in metres', () => {
  const n = 301, ele = Float64Array.from({ length: n }, (_, i) => (i < 100 ? 100 : i < 200 ? 100 + (i - 100) * 0.6 : 160 - (i - 200) * 0.3));
  const route = { dist: Float64Array.from({ length: n }, (_, i) => i * 10), lat: Float64Array.from({ length: n }, (_, i) => 40 + i * 10 / 110540), lon: new Float64Array(n).fill(-80), ele };
  const { a, b } = S.refineClimb(route, 1100, 1900, 300);
  assert.equal(b, 2000);
  assert.ok(a >= 800 && a <= 1000, `foot ${a}`);
  const back = S.routeProfile(route, 3000, 2000);
  assert.equal(back[0].at, 3000); assert.equal(back.at(-1).at, 2000); assert.equal(back.at(-1).s, 1000);
});

// ---------- The outputs ----------
const index = read('routes/cities/segment-maps.json');

test('the generator\'s outputs are up to date (node tools/segments/build_segments.mjs --check)', () => {
  const r = spawnSync(process.execPath, [new URL('../tools/segments/build_segments.mjs', import.meta.url).pathname, '--check'], { encoding: 'utf8' });
  assert.equal(r.status, 0, r.stdout.split('\n').filter((l) => /out of date/.test(l)).join('\n'));
});

test('the index lists exactly the maps with a segments or achievements file; every map of maps.mjs and Long Valley', () => {
  const files = readdirSync(new URL('../routes/cities/', import.meta.url)).map((f) => f.match(/^([a-z0-9]+)-(segments|achievements)\.json$/)?.[1]).filter(Boolean);
  assert.deepEqual(index.maps.map((m) => m.id).sort(), [...new Set(files)].sort());
  assert.deepEqual(index, segmentMapsIndex());
  for (const id of [...Object.keys(MAPS), 'longvalley']) assert.ok(index.maps.some((m) => m.id === id), id);
  for (const id of ['pgh', 'cny', 'skan', 'centralpark', 'outwest', 'alpedhuez', 'goingtothesun', 'bigsur', 'hetchhetchy', 'osnabrueck']) assert.ok(index.maps.find((m) => m.id === id).segments > 0, `${id} has segments`);
});

for (const m of index.maps.filter((x) => MAPS[x.id])) {
  test(`${m.id}: segments valid (climbs climb, sprints are flat or gently up, the line every ~10 m), achievements valid, each point reachable`, () => {
    const doc = read(`routes/cities/${m.id}-segments.json`), ach = read(`routes/cities/${m.id}-achievements.json`);
    assert.deepEqual(validateSegments(doc), []);
    assert.deepEqual(validateAchievements(ach, doc.segments), []);
    assert.equal(doc.map, m.id); assert.equal(ach.map, m.id);
    for (const s of doc.segments) {
      if (s.kind === 'climb') { assert.ok(s.eleEnd - s.eleStart >= 15 && s.avgGradePct >= 1.5, `${s.name}: ${s.eleEnd - s.eleStart} m, ${s.avgGradePct} %`); }
      else assert.ok(s.avgGradePct >= -1.5 && s.avgGradePct <= 3, `${s.name}: ${s.avgGradePct} %`);   // (a summit sprint may rise a little: KM18's Zebra amarilla is 2.2 %)
      for (let i = 1; i < s.path.length; i++) assert.ok(S.haversine(s.path[i - 1], s.path[i]) < 16, `${s.name}: a gap at ${i}`);
      if (doc.kind === 'scene') assert.ok(Number.isFinite(s.route?.fromM) && Number.isFinite(s.route?.toM), `${s.name}: its outbound metres`);
    }
    const ids = new Set();
    for (const a of ach.achievements) { assert.ok(a.id.startsWith(`${m.id}-`), a.id); assert.ok(!ids.has(a.id)); ids.add(a.id); assert.ok(a.name && a.description, a.id); }
    for (const pts of Object.values(ach.sets)) for (const p of pts) assert.ok(p.r >= 30 && p.r <= 3100 && Number.isFinite(p.lat), `${p.id}: r ${p.r}`);
  });
}

test('the reviews\' named climbs are there (or reported dropped): PGH, CNY, SKAN, Out West, NYC, the Alpe, Going-to-the-Sun, Big Sur', () => {
  const names = (id) => read(`routes/cities/${id}-segments.json`).segments.map((s) => s.name);
  for (const n of ['Brosville Street', 'Greenleaf Street', 'Dagmar Avenue', 'Pioneer Avenue', 'Crane Avenue', 'P J McArdle Roadway', 'South 18th Street', 'East Sycamore Street', 'Eliza Furnace Trail', 'North Shore Trail']) assert.ok(names('pgh').includes(n), n);
  assert.ok(names('cny').includes('Devoe Road') && names('cny').includes('Erie Canal TT'));
  assert.ok(names('skan').includes('Glen Haven Road'));
  for (const n of ['US 89 Canyon', 'Hancock Road', 'BLM 48', 'Sand Spring Road']) assert.ok(names('outwest').includes(n), n);
  for (const n of ['Harlem Hill', 'Cat Hill']) assert.ok(names('centralpark').includes(n), n);
  for (const n of ["Alpe d'Huez", 'Col du Noyer', 'Col Bayard', "Col d'Ornon"]) assert.ok(names('alpedhuez').includes(n), n);
  for (const n of ['Logan Pass (west)', 'Logan Pass (east)', 'Lake McDonald']) assert.ok(names('goingtothesun').includes(n), n);
  for (const n of ['Hurricane Point (south)', 'Hurricane Point (north)']) assert.ok(names('bigsur').includes(n), n);
  const alpe = read('routes/cities/alpedhuez-segments.json').segments.find((s) => s.name === "Alpe d'Huez");
  assert.ok(alpe.lengthM > 12500 && alpe.lengthM < 14500 && alpe.avgGradePct > 7.5, `${alpe.lengthM} m ${alpe.avgGradePct} %`);
  const ach = read('routes/cities/alpedhuez-achievements.json');
  assert.equal(ach.sets.virages.length, 21);
  assert.ok(read('routes/cities/pgh-achievements.json').sets.bridges.length >= 12);
});

// ---------- Riding them ----------
/** Ride a list of [lat, lon] in ~2.5 m steps at v m/s. */
function ridePath(tracker, path, v = 6) {
  const ev = []; let d = 0, t = 0;
  for (let i = 0; i + 1 < path.length; i++) {
    const L = S.haversine(path[i], path[i + 1]), n = Math.max(1, Math.round(L / 2.5));
    for (let q = 0; q < n; q++) {
      const f = q / n;
      ev.push(...tracker.update({ lat: path[i][0] + (path[i + 1][0] - path[i][0]) * f, lon: path[i][1] + (path[i + 1][1] - path[i][1]) * f, distM: d, timeS: t, power: 200 }));
      d += L / n; t += L / n / v;
    }
  }
  ev.push(...tracker.update({ lat: path.at(-1)[0], lon: path.at(-1)[1], distM: d + 1, timeS: t + 1 / v }));
  return ev;
}

for (const id of ['pgh', 'cny', 'skan', 'outwest']) {
  test(`${id}: each segment ridden along its road is timed (about its length at the speed ridden); ridden backwards, not`, () => {
    const doc = read(`routes/cities/${id}-segments.json`);
    for (const s of doc.segments) {
      // (a lead-in: the line's direction extended back 40 m, so it is a rolling start)
      const [a, b] = [s.path[0], s.path[3]], k = 40 / Math.max(1, S.haversine(a, b));
      const lead = [a[0] - (b[0] - a[0]) * k, a[1] - (b[1] - a[1]) * k];
      const ev = ridePath(new SegmentTracker([s]), [lead, ...s.path]);
      assert.deepEqual(types(ev), [`start:${s.id}`, `finish:${s.id}`], `${s.name}: ${ev.map((e) => `${e.type}${e.reason ? `(${e.reason})` : ''}`).join(' ')}`);
      const fin = ev.find((e) => e.type === 'finish');
      const L = s.path.slice(1).reduce((acc, p, i) => acc + S.haversine(s.path[i], p), 0);
      assert.ok(Math.abs(fin.elapsedS - L / 6) < 4, `${s.name}: ${fin.elapsedS.toFixed(1)} s vs ${(L / 6).toFixed(1)}`);
      if (s.kind === 'climb') assert.deepEqual(types(ridePath(new SegmentTracker([s]), s.path.slice().reverse())), [], `${s.name} ridden down`);
    }
  });
}

for (const id of ['alpedhuez', 'goingtothesun', 'bigsur', 'hetchhetchy', 'osnabrueck']) {
  test(`${id}: the whole route ridden as the app builds it times each segment once, the way it is ridden`, () => {
    const item = read('routes/parks/index.json').find((p) => p.id === id);
    const route = buildCatalogRoute(readFileSync(new URL(`../${item.file}`, import.meta.url), 'utf8'), item);
    const doc = read(`routes/cities/${id}-segments.json`);
    const tr = new SegmentTracker(doc.segments), v = 9, ev = [];
    const total = route.lapLoop ? route.total - 1 : route.total;
    for (let d = 0; d <= total; d += 4) { const p = routeAt(route, d); ev.push(...tr.update({ lat: p.lat, lon: p.lon, distM: d, timeS: d / v, power: 200 })); }
    const fins = ev.filter((e) => e.type === 'finish');
    for (const s of doc.segments) {
      const mine = fins.filter((e) => e.seg.id === s.id);
      assert.equal(mine.length, 1, `${s.name}: finished ${mine.length}× (${ev.filter((e) => e.seg.id === s.id).map((e) => `${e.type}${e.reason ? `(${e.reason})` : ''}`).join(' ')})`);
      assert.ok(Math.abs(mine[0].elapsedS - s.lengthM / v) < Math.max(4, s.lengthM / v * 0.03), `${s.name}: ${mine[0].elapsedS.toFixed(0)} s vs ${(s.lengthM / v).toFixed(0)}`);
    }
  });
}

test('achievements: a visit with `any` counts one point of each set (Three Rivers)', () => {
  const doc = { format: 'bikefree-achievements-1', map: 'm', sets: { a: [{ id: 'a1', lat: 40, lon: -80, r: 40 }, { id: 'a2', lat: 40.01, lon: -80, r: 40 }], b: [{ id: 'b1', lat: 40.02, lon: -80, r: 40 }] },
    achievements: [{ id: 'rivers', name: 'R', description: '', criteria: { type: 'visit', sets: ['a', 'b'], any: true } }, { id: 'all', name: 'A', description: '', criteria: { type: 'visit', sets: ['a', 'b'] } }] };
  assert.deepEqual(validateAchievements(doc), []);
  const t = new AchievementTracker(doc);
  assert.deepEqual(t.status(doc.achievements[0]), { done: 0, total: 2, unlocked: false });
  assert.deepEqual(t.onPosition(40.01, -80).map((a) => a.id), []);
  assert.deepEqual(t.status(doc.achievements[0]), { done: 1, total: 2, unlocked: false });
  assert.deepEqual(t.onPosition(40.02, -80).map((a) => a.id), ['rivers']);
  assert.equal(t.isUnlocked('all'), false);
});

// ---------- Which map a route's segments come from ----------
test('segmentMapOf: a graph map\'s id (its own routes and free rides), a park route\'s scene id, else null', () => {
  assert.equal(segmentMapOf({ graph: { json: { id: 'pgh' } } }), 'pgh');
  assert.equal(segmentMapOf({ base: { graph: { json: { id: 'longvalley' } } }, graph: true, netRide: {} }), 'longvalley');
  assert.equal(segmentMapOf({ id: 'alpedhuez', park: 'Gap → Alpe', sceneUrl: 'routes/scenes/alpedhuez.json' }), 'alpedhuez');
  assert.equal(segmentMapOf({ id: 'x', base: { id: 'bigsur', park: 'Big Sur', sceneUrl: 'routes/scenes/bigsur.json' } }), 'bigsur');
  assert.equal(segmentMapOf({ id: 'hetchhetchy', park: 'Yosemite' }), 'hetchhetchy', 'a park route before its scene is known');
  assert.equal(segmentMapOf({ id: 'endless', park: 'A world without end', endless: true }), null);
  assert.equal(segmentMapOf({ id: 'pgh-free', park: 'Pittsburgh', graph: true, netRide: {} }), null, 'a graph route without its map: not a scene');
  assert.equal(segmentMapOf({ name: 'My ride' }), null, 'a GPX of your own');
  assert.equal(sceneIdOf(null), null);
  // (the catalog's real park routes: each scene with segments resolves to its file)
  const parks = read('routes/parks/index.json');
  for (const m of index.maps.filter((x) => x.kind === 'scene')) {
    const item = parks.find((p) => p.id === m.id);
    const route = buildCatalogRoute(readFileSync(new URL(`../${item.file}`, import.meta.url), 'utf8'), item);
    assert.equal(segmentMapOf(route), m.id);
  }
});

// ---------- The gantries ----------
test('the gantries: banner words from the file (US, German, French without), two per segment; on a scene\'s route frame, the race-day banners kept', async () => {
  const { archesFromSegments, bannerTexts, SceneSegmentArches } = await import('../js/world/toolbox/roadside/segment-arches.js');
  const pgh = read('routes/cities/pgh-segments.json');
  const arches = archesFromSegments(pgh);
  assert.equal(arches.length, pgh.segments.length * 2);
  const climb = arches.find((a) => a.kind === 'climb' && a.end === 'finish'), sprint = arches.find((a) => a.kind === 'sprint' && a.end === 'finish');
  assert.equal(climb.title, 'SUMMIT'); assert.equal(sprint.title, 'FINISH');
  assert.equal(bannerTexts({ kind: 'sprint', name: 'X', lengthM: 500 }, read('routes/cities/osnabrueck-segments.json').banner)[1].title, 'ZIEL');
  assert.equal(bannerTexts({ kind: 'climb', name: 'X', lengthM: 1500, avgGradePct: 6 })[1].title, 'SOMMET');
  assert.match(bannerTexts({ kind: 'climb', name: 'Le Mur', lengthM: 1500, avgGradePct: 6.04 })[0].sub, /Le Mur · 1\.5 KM · 6\.0 %/);
  // a scene: a straight route along +z, race day's summit at 1000 m
  const doc = { banner: { summit: 'SOMMET' }, segments: [{ id: 'c', name: 'Col', kind: 'climb', lengthM: 800, avgGradePct: 5, route: { fromM: 200, toM: 1000 } }, { id: 'b', name: 'Back', kind: 'climb', lengthM: 500, avgGradePct: 4, route: { fromM: 1800, toM: 1300 } }] };
  const land = { frameAt: (s) => ({ x: 0, z: s, y: s * 0.05, fx: 0, fz: 1 }), heightAt: (x, z) => z * 0.05 - 0.2 };
  const parent = { children: [], add(c) { this.children.push(c); c.parent = this; }, remove(c) { this.children = this.children.filter((x) => x !== c); } };
  const sa = new SceneSegmentArches(parent, land, doc, { skipM: [1000] });
  assert.equal(sa.count, 3); assert.equal(sa.skipped, 1);
  sa.dispose();
});
