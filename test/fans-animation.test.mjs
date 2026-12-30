// Fans and animation (30 Dec 2026): the riders' legs and lean, the emotes, the camera on a win, the fans.
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFile } from 'node:fs/promises';
import { turnCadence, cadenceFor, styleOf, PEDAL } from '../js/world/toolbox/core/pedal.js';
import { EMOTES, HABITS } from '../js/world/rider-emotes.js';
import { swingAt, swingS, overRoad } from '../js/world/toolbox/core/win-swing.js';
import { habitFor, between } from '../js/world/toolbox/life/race-riders.js';
import { crowdOf, person, suit, thing, KINDS, SUITS, THINGS, ALONE, DO, pickDo, loud, answerTo, LOCALS, SUIT_NAMES } from '../js/engine/fans.js';
import { fanSpots } from '../js/engine/fan-spots.js';
import { wearOf, localOf } from '../js/engine/fan-dress.js';

test('the legs follow the trainer without a jump, and stop', () => {
  let c = 80; for (let i = 0; i < 60; i++) { const n = turnCadence(c, 95, 1 / 60); assert.ok(n >= c && n - c < 1.5); c = n; } assert.ok(Math.abs(c - 95) < .5);
  for (let i = 0; i < 90; i++) c = turnCadence(c, 0, 1 / 60); assert.equal(c, 0); assert.equal(turnCadence(undefined, undefined, .016), 0);
});
test('a rider of the field turns his own cadence: slower up a hill, none when he lets it roll', () => {
  const S = styleOf('b7'); assert.deepEqual(S, styleOf('b7')); assert.notEqual(S.spin, styleOf('b8').spin);
  const flat = cadenceFor(S, { v: 10, grade: 0, share: .8 }), hill = cadenceFor(S, { v: 3.6, grade: 9, share: .9 }), sprint = cadenceFor(S, { v: 14, grade: 0, share: 1.6 });
  assert.ok(hill < flat - 12 && sprint > flat + 5, `${hill} ${flat} ${sprint}`); assert.equal(cadenceFor(S, { v: 15, grade: -7, share: 0 }), 0);
  for (let i = 0; i < 60; i++) for (const g of [-5, 0, 4, 12]) { const c = cadenceFor(styleOf(`x${i}`), { v: 6, grade: g, share: .8 }); assert.ok(c >= PEDAL.minRpm && c <= PEDAL.maxRpm); }
});
test('every emote and habit: numbers at every moment, no arm asked for more than it can reach, both hands off only when he sits up', async () => {
  const R = JSON.parse(await readFile(new URL('../models/rider.json', import.meta.url))).rig, arm = R.upperArm + R.forearm;
  for (const [name, e] of [...Object.entries(EMOTES), ...Object.entries(HABITS)]) {
    const on = Object.keys(e.arms); if (on.length < 2) assert.ok(e.sitUp <= .2, `${name}: one hand on the bars cannot reach from there`);
    for (let t = 0; t <= e.dur; t += .05) { for (const s of on) { const q = e.arms[s](t); assert.ok(q.length === 3 && q.every(Number.isFinite), `${name} ${s} ${t}`); assert.ok(Math.hypot(...q) < arm * 1.06, `${name} ${s} at ${t.toFixed(2)}: ${Math.hypot(...q).toFixed(2)} m`); const h = e.hand?.[s], v = typeof h === 'function' ? h(t) : h; if (v) assert.ok(['open', 'flat', 'fist', 'point'].includes(v), `${name}: ${v}`); }
      for (const f of [e.head, e.body]) if (f) assert.ok(f(t).every((v) => Number.isFinite(v) && Math.abs(v) < 1.3), `${name} ${t}`); }
  }
});
test('the camera goes round and comes back to where it was', () => { assert.equal(swingAt(0), 0); assert.equal(swingAt(3), 1); assert.ok(swingAt(swingS() - .001) < 1e-3); let a = 0, step = 0; for (let t = 0; t < swingS(); t += 1 / 60) { const b = swingAt(t); step = Math.max(step, Math.abs(b - a)); a = b; } assert.ok(step < .03); });
test('habits only when the road allows it', () => { const r = { speed: 9, grade: 1, power: 150, ftp: 250 }; assert.equal(habitFor(r, .1), 'lookBack'); assert.equal(habitFor(r, .9), 'shake'); assert.equal(habitFor(r, .9, true), 'elbow'); assert.equal(habitFor({ ...r, grade: 8 }, .1), null); assert.equal(habitFor({ ...r, power: 260 }, .1), null); });

const flat = { heightAt: () => 0 }, place = (s, d) => ({ x: -d, z: s, y: s * .06, a: 0, grade: .06, curve: 0 }), land = { heightAt: (x, z) => z * .06 }; void flat;
const zone = (a, b, side, fenced, per, rows) => Object.assign([a, b, side, fenced, per, rows], { people: true });
test('the fans: the same every time, off the road, some behind the boards on them, friends and fathers in pairs', () => {
  const R = { zones: [zone(10, 700, 1, true, 1.2, 3), zone(10, 700, -1, false, 1.2, 2)] }, course = { total: 2000 }, A = crowdOf(land, course, R, place), B = crowdOf(land, course, R, place);
  assert.equal(A.all.length, B.all.length); assert.deepEqual(A.all.map((q) => [q.x, q.do, q.kind]), B.all.map((q) => [q.x, q.do, q.kind])); assert.ok(A.all.length > 1000);
  for (const q of A.all) { assert.ok(Math.abs(q.x) > 4.4, `on the road: ${q.x}`); assert.ok(q.kind >= 0 && q.kind < KINDS && Number.isInteger(q.do)); }
  const n = (w) => A.all.filter((q) => q.do === DO[w]).length; assert.equal(n('kid'), n('carry')); assert.ok(n('kid') > 3); assert.ok(Math.abs(n('mateL') - n('mateR')) <= 0 && n('mateL') > 30); assert.ok(A.all.filter((q) => q.do === DO.bang).every((q) => q.x < 0) && n('bang') > 20 && A.all.filter((q) => q.do === DO.hand).every((q) => q.x > 0) && n('hand') > 20);
  const suits = A.all.filter((q) => q.suit != null); assert.ok(suits.length >= 1 && suits.length <= 6); assert.ok(A.runners.length >= 3 && A.runners.length < 40);
  assert.equal(crowdOf(land, course, { ...R, noRun: true, plain: true }, place).runners.length, 0);
});
test('the people themselves: within their triangles, every corner a number', () => {
  const tris = (g) => g.index.count / 3; for (let k = 0; k < KINDS; k++) { assert.ok(tris(person(k, true)) < 4900, `near ${k}: ${tris(person(k, true))}`); assert.ok(tris(person(k, false)) < 1180, `mid ${k}: ${tris(person(k, false))}`); assert.ok(tris(person(k, false, false, true)) < 470, `far ${k}: ${tris(person(k, false, false, true))}`); }
  for (const g of [...Array(SUITS).keys()].map((k) => suit(k)).concat(THINGS.map(thing), person(1, true, true), person(4, true, 'mild'), person(7, true, 'mild'), person(6, true, true))) { assert.ok(tris(g) > 1 && tris(g) < 5600, String(tris(g))); for (const a of Object.values(g.attributes)) assert.ok(a.array.every(Number.isFinite)); }
});
test('how loud, and what they answer', () => { assert.ok(loud({ power: 100, ftp: 250 }) < loud({ power: 320, ftp: 250 })); assert.ok(loud({ power: 900, ftp: 200, grade: 9 }, { finish: true }) <= 1.5); assert.equal(answerTo('wave'), 1); assert.equal(answerTo('armsUp'), 2); const seen = new Set(); for (let i = 0; i < 1000; i++) seen.add(pickDo(i / 1000)); assert.equal(seen.size, ALONE.length); });
test('the crowd keeps its beat: no clock is multiplied by the loudness or by how far off the rider is', async () => {
  const src = (await readFile(new URL('../js/engine/fans.js', import.meta.url), 'utf8')).match(/const POSE = [\s\S]*?`;/)[0]; const w = src.match(/, w = ([^,;]+)/)[1]; assert.ok(!/loud|\be\b/.test(w), w);
  for (const m of src.matchAll(/(?:sin|cos)\(t[b]? \* ([^;]*?)\)/g)) assert.ok(!/loud|\be\b|mix\(/.test(m[1]), m[0]);
});
test('dressed for where they stand: snow clothes at the top of the Stelvio, T-shirts below, robes only where they are worn', () => {
  const w = wearOf({ snowLineM: 2150, place: 'Italy' }, 'Italy', {}), share = (y, k, f = w) => { let n = 0; for (let i = 0; i < 400; i++) n += f(y, i / 400) === k; return n / 400; };
  assert.ok(share(2700, 2) > .9, `snow at 2700: ${share(2700, 2)}`); assert.ok(share(300, 0) > .9); assert.equal(share(100, 2, wearOf({}, 'Italy', { winter: true })), 1); assert.equal(share(3000, 1, wearOf({}, 'Italy', { mild: true })), 1);
  assert.equal(localOf('Vietnam').list[0].hat, 'cone'); assert.ok(!localOf('Italy').list.some((q) => q.long === 'robe')); assert.equal(localOf('Nowhere').list.length, 0); assert.ok(localOf('Monaco').list.length && localOf('sierra-nevada').list.length);
  const n = (g) => g.index.count / 3; for (const c of ['Vietnam', 'Peru', 'Morocco', 'Austria', 'Pakistan', 'Mexico', 'Spain', 'Belgium', 'Kenya', 'Norway', 'United States', 'Kyrgyzstan', 'Monaco', 'Romania', 'Egypt']) { const L = localOf(c); assert.ok(L.suits.every((n) => SUIT_NAMES.includes(n)), c); assert.ok(L.list.length >= 2, c); L.list.forEach((o, i) => { for (const [q, far, most] of [[true, false, 6200], [false, false, 1800], [false, true, 900]]) { const g = person(LOCALS + i, q, false, far, o); assert.ok(n(g) < most, `${c} ${o.hat}: ${n(g)}`); for (const a of Object.values(g.attributes)) assert.ok(a.array.every(Number.isFinite)); } }); }
  const R = { zones: [zone(10, 700, 1, true, 1.2, 3)], local: localOf('Vietnam'), wear: () => 0 }, all = crowdOf(land, { total: 2000 }, R, place).all, k = all.filter((q) => q.kind >= LOCALS).length / all.length; assert.ok(k > .10 && k < .25, `${k}`); assert.ok(new Set(all.map((q) => q.kind)).size === KINDS + 3);
});
test('fans between the crowds: along the whole way, clear of the crowds and of what is closed, a wild corner every few kilometres', () => {
  const T = 24000, o = { total: T, grade: (s) => (s > 12000 ? 7 : 0), turn: (s) => (s % 900 < 60 ? 80 : 5), homes: (s) => s < 2000, ok: () => true, free: (a, b) => b < 5000 || a > 5600, taken: [[8000, 9000]] }, S = fanSpots(o);
  assert.deepEqual(S, fanSpots(o)); assert.equal(fanSpots({ ...o, k: 0 }).length, 0); assert.ok(fanSpots({ ...o, k: .5 }).length < S.length * .7);
  for (const q of S) { assert.ok(q.s > 0 && q.s + q.len < T); assert.ok(q.s + q.len < 5000 || q.s > 5600); assert.ok(q.s + q.len < 8000 || q.s > 9000); }
  let at = 0, gap = 0; for (const q of [...S, { s: T, len: 0 }]) { if (!(at > 4000 && at < 9100)) gap = Math.max(gap, q.s - at); at = q.s + q.len; } assert.ok(gap < 800, `${gap}`); const C = S.filter((q) => q.kind === 'corner'); assert.ok(C.length >= 4 && C.length <= 6 && C.every((q) => q.sides.length === 2)); assert.ok(S.some((q) => q.kind === 'camp'));
  assert.equal(fanSpots({ ...o, ok: () => false }).length, 0);
});
test('a wild corner: the first row may step in, some run with him, on the flat only a dash; no costume in the small groups', () => {
  const Z = [1, -1].map((e) => Object.assign([100, 186, e, false, .95, 3, undefined], { people: true, corner: { climb: false } })), few = Object.assign([400, 410, 1, false, .62, 1, undefined], { people: true, few: true });
  const run = (g) => crowdOf({ heightAt: (x, z) => z * g }, { total: 2000 }, { zones: [...Z, few] }, (s, d) => ({ x: -d, z: s, y: s * g, a: 0, grade: g, curve: 0 })), F = run(0), C = run(.06); assert.ok(F.runners.length === 3 && F.runners.every((q) => q.far < 25), `${F.runners.length}`); assert.ok(C.runners.length >= 3 && C.runners.some((q) => q.far > 37));
  assert.ok(F.all.filter((q) => q.w < 0).length > 20); assert.ok(F.all.some((q) => q.few) && F.all.every((q) => !(q.few && q.suit != null)));
});
test('the camera of a win stays over the road, and nobody of the field stands in it', () => {
  const at = () => ({ pos: { x: 0, z: 0 }, fwd: { x: 0, z: 1 } }); for (const x of [-9, -2, 0, 4, 12]) { const p = overRoad({ x, z: 5 }, at); assert.ok(Math.abs(p.x) <= 3.1001 && Math.abs(p.z - 5) < 1e-9); } assert.equal(overRoad({ x: 2, z: 1 }, at).x, 2);
  const cam = { x: 0, z: 6 }, me = { x: 0, z: 0 }; assert.equal(between(cam, me, { x: .3, z: 3 }), true); assert.equal(between(cam, me, { x: 0, z: -4 }), false); assert.equal(between(cam, me, { x: 3.5, z: 3 }), false); assert.equal(between(null, me, me), false);
});
test('the fans cheer whoever comes past: up as the others come, down when they have gone, quiet far off, whatever the frame rate', async () => {
  const { makeFans } = await import('../js/engine/fans.js'), { G } = await import('../js/engine/lit.js'), { rider } = await import('../js/world/toolbox/core/ride-spot.js');
  const go = (fps) => { const F = makeFans(land, { total: 2000 }, { zones: [zone(40, 300, 1, false, 1.2, 2)] }, { place, sheet: { at: () => [0, 0, 1, 1], map: null } }), at = (z) => { const q = F.all.filter((e) => Math.abs(e.z - z) < 6 && e.seed < .4); assert.ok(q.length > 2); return q.reduce((s, e) => s + (e.oth || 0), 0) / q.length; }, out = []; let t = 10;
    const run = (s, z) => { for (let i = 0; i < s * fps; i++) { t += 1 / fps; G.uTime.value = t; G.uRider.value.set(-1.5, 0, 0); rider.pack = z == null ? null : [{ x: -1.5, y: 0, z }]; F.update({ x: -1.5, y: 2, z: -5 }, { x: 0, y: 0, z: 1 }, 1); } };
    run(2, null); out.push(at(100)); run(2, 100); out.push(at(100), at(200)); run(6, null); out.push(at(100)); rider.pack = null; return out; };
  const a = go(60), b = go(25); assert.equal(a[0], 0); assert.ok(a[1] > .9, `beside them: ${a[1]}`); assert.equal(a[2], 0); assert.ok(a[3] < .02, `gone: ${a[3]}`); a.forEach((v, i) => assert.ok(Math.abs(v - b[i]) < .03));
});
