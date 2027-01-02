// Fans and animation (30 Dec 2026): the riders' legs and lean, the emotes, the camera on a win, the fans.
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFile } from 'node:fs/promises';
import { turnCadence, cadenceFor, styleOf, PEDAL } from '../js/world/toolbox/core/pedal.js';
import { EMOTES, HABITS } from '../js/world/rider-emotes.js';
import { swingAt, swingS, overRoad } from '../js/world/toolbox/core/win-swing.js';
import { between } from '../js/world/toolbox/life/race-riders.js';
import { habitFor, glide, finishAct } from '../js/world/toolbox/life/rider-manners.js';
import { stepPosture, postureState } from '../js/world/rider.js';
import { readFileSync } from 'node:fs'; import { folk } from '../js/engine/folk.js'; import { parse } from '../js/world/rider-look.js';
import { crowdOf, folkGeo, suit, thing, KINDS, SUITS, THINGS, ALONE, DO, pickDo, loud, answerTo, LOCALS, SUIT_NAMES, OVER, moodAt, pickQuiet } from '../js/engine/fans.js';
import { fanSpots } from '../js/engine/fan-spots.js';
import { wearOf, localOf } from '../js/engine/fan-dress.js';

{ const b = readFileSync(new URL('../models/look/folk.bin', import.meta.url)); folk.use(parse(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength))); }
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
test('habits only when the road allows it: others on a hill than on the flat, none at his limit', () => {
  const r = { speed: 9, grade: 1, power: 150, ftp: 250 }; assert.equal(habitFor(r, .1), 'lookBack'); assert.equal(habitFor(r, .9), 'shake'); assert.equal(habitFor(r, .9, true), 'elbow'); assert.equal(habitFor({ ...r, power: 245 }, .1), null); assert.equal(habitFor({ ...r, speed: 2 }, .1), null); assert.equal(habitFor({ ...r, grade: -8 }, .1), null);
  const hill = { speed: 4, grade: 8, power: 250, ftp: 250 }, seen = new Set(); for (let x = 0; x < 1; x += .01) { const h = habitFor(hill, x); assert.ok(h === 'rise' || HABITS[h], h); seen.add(h); } assert.ok(seen.size >= 3 && seen.has('rise') && seen.has('puff')); assert.equal(habitFor({ ...hill, power: 300 }, .1), null); assert.notEqual(habitFor({ ...hill, grade: 12 }, .8), 'drink');
});
test('a sprint on the flat: out of the saddle after most of a second, not for a moment\'s peak, back down after a while; an attack sooner', () => {
  const ride = (st, e, s, v = 12) => { for (let t = 0; t < s; t += .05) stepPosture(st, { cadence: 100, ftp: 250, ...e }, v, .05); return st.posture; }; let st = postureState();
  assert.equal(ride(st, { grade: 0, power: 220 }, 3), 'seated'); assert.equal(ride(st, { grade: 0, power: 500 }, .4), 'seated'); assert.equal(ride(st, { grade: 0, power: 220 }, 1), 'seated'); assert.equal(ride(st, { grade: 0, power: 500 }, 2), 'sprint'); assert.equal(ride(st, { grade: 0, power: 300 }, 3), 'sprint'); assert.equal(ride(st, { grade: 0, power: 200 }, 2), 'seated');
  st = postureState(); assert.equal(ride(st, { grade: 1, power: 320 }, 6), 'seated'); assert.equal(ride(st, { grade: 1, power: 320, push: true }, 2), 'sprint'); st = postureState(); ride(st, { grade: 0, power: 600 }, 23); assert.equal(st.posture, 'sprint'); assert.equal(ride(st, { grade: 0, power: 600 }, 4), 'seated');
  st = postureState(); assert.equal(ride(st, { grade: 9, power: 600 }, 2, 6), 'standing'); st = postureState(); assert.equal(ride(st, { grade: 6, power: 200 }, 2, 4), 'seated'); assert.equal(ride(st, { grade: 6, power: 200, rise: true }, 2, 4), 'standing'); assert.equal(ride(st, { grade: 6, power: 200 }, 2, 4), 'standing'); assert.equal(ride(st, { grade: 4, power: 150 }, 2, 4), 'seated');
});
test('a change of line: no step sideways, turned the way he goes, leaning in and then out, the same at any frame rate; there within a second', () => {
  const go = (fps) => { let g = glide(null, 0, 11, 1 / fps), x = 0, most = 0, left = 0, right = 0, at1 = 0; for (let i = 0; i < 3 * fps; i++) { x = Math.min(.9, x + .7 / fps); const was = g.vx; g = glide(g, x, 11, 1 / fps); most = Math.max(most, Math.abs(g.vx - was) * fps); right = Math.max(right, g.lean); left = Math.min(left, g.lean); if (i === Math.round(2.3 * fps)) at1 = g.x; } return { most, left, right, at1 }; };
  const a = go(60), b = go(25); assert.ok(a.most < 3 && a.right > .06 && a.left < -.06, JSON.stringify(a)); assert.ok(Math.abs(a.at1 - .9) < .02); assert.ok(Math.abs(a.right - b.right) < .03); assert.deepEqual(glide({ x: 0, vx: 1 }, 5, 10, .02), { x: 5, vx: 0, yaw: 0, lean: 0 }); assert.equal(glide({ x: 0, vx: .5 }, .5, 0, .02).yaw, 0);
});
test('over the line: the winner is left to his salute, a place is a fist, the others spent or sitting up', () => {
  assert.equal(finishAct({ place: 1 }, .5), null); assert.equal(finishAct({ place: 2 }, .5), 'fist'); assert.equal(finishAct({ place: 3, close: true }, .2), 'beaten'); assert.equal(finishAct({ place: 9, mate: true }, .2), 'fist'); for (let x = 0; x < 1; x += .02) assert.ok(HABITS[finishAct({ place: 12, close: true }, x)]);
});
test('they answer: a wave from the nearest two on the right side, a look when one goes by, a hand on a shoulder after the race', async () => {
  const THREE = await import('../vendor/three.js'), { RaceRiders } = await import('../js/world/toolbox/life/race-riders.js'), { rider: spot } = await import('../js/world/toolbox/core/ride-spot.js'); const said = [];
  const model = () => { const m = { group: new THREE.Group(), mesh: new THREE.Mesh(), t: 0, id: null, setKit() {}, setLean(q) { m.lean = q; }, update(p, f, c, v, dt, e) { m.e = e; if (m.t > 0) m.t -= dt; }, emote(n) { said.push([m.group.uuid, n]); m.t = 2; return true; }, get emoting() { return m.t > 0; }, dispose() {} }; m.mesh.material.userData = {}; return m; };
  const me = new THREE.Group(), world = { scene: new THREE.Scene(), camera: new THREE.PerspectiveCamera(), rider: { group: me }, qualityKey: 'high' }; world.camera.position.set(0, 2, -5);
  const R = new RaceRiders(world, { capacity: 6, near: 6, loadRider: async () => model() }); await new Promise((r) => setTimeout(r, 5));
  const place = (p, lane, o) => { o.pos.set(-(lane - .22) * 7, 0, p); o.fwd.set(0, 0, 1); return o; }, follow = (a, b) => b, field = [0, 1, 2, 3].map((i) => ({ id: `r${i}`, pos: 6 + i * 3, x: i % 2 ? .8 : -.8, speed: 9, cadence: 85, grade: 0, power: 170, ftp: 250 })), run = (s) => { for (let i = 0; i < s * 30; i++) R.tick(1 / 30, field, place, follow); };
  spot.effort = { power: 180, ftp: 250 }; spot.emote = null; R.rand = () => .4; run(1); said.length = 0; spot.emote = { name: 'wave', at: performance.now() }; run(3); const hi = said.filter((q) => /^hello/.test(q[1])).map((q) => q[1]); assert.deepEqual(hi, ['helloRight', 'helloLeft'], JSON.stringify(said));      // (the first is left of you: you are on his right)
  said.length = 0; run(60); said.length = 0; field[0].pos = -4; run(1.2); assert.ok(said.some((q) => q[1] === 'lookRight'), JSON.stringify(said)); said.length = 0;
  field.forEach((r, i) => { r.done = true; r.place = i + 2; r.pos = 30 + (i >> 1) * 5; r.x = i % 2 ? .5 : -.2; r.speed = 4; }); run(12); assert.ok(said.filter((q) => /^pat/.test(q[1])).length >= 1, JSON.stringify(said)); assert.ok(said.some((q) => q[1] === 'fist')); spot.emote = spot.effort = null; R.dispose();
});
test('a race to its end: places from 1 on, each once, and who was beaten by a wheel', async () => {
  const { Race } = await import('../js/race/race.js'), { makeField } = await import('../js/race/field.js'), { DEFAULTS, stepSpeed } = await import('../js/physics.js'); const race = new Race({ field: makeField({ size: 14, mode: 'ffa', difficulty: 'medium', ftp: 200, riderKg: 75, seed: 4 }), startLineM: 40, finishM: 5000, gradeAt: () => 0, params: { ...DEFAULTS, riderKg: 75 }, seed: 4 });
  let s = 0, v = 0, sprints = 0; for (let t = 0; t < 2000 && !race.done; t += .25) { v = stepSpeed(v, 190, 0, .25, { ...DEFAULTS, riderKg: 75, cda: DEFAULTS.cda * (1 - race.userDraft) }); s += v * .25; race.step(.25, { s, v, power: 190 }); sprints += race.bots.some((b) => b.state === 'sprint' && b.power > 1.3 * b.cp) ? 1 : 0; }
  assert.ok(race.done && sprints > 5); assert.deepEqual(race.riders.map((r) => r.fin).sort((a, b) => a - b), race.riders.map((_, i) => i + 1)); const one = race.riders.find((r) => r.fin === 1); assert.equal(one.close, false); assert.ok(race.riders.some((r) => r.close));
});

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
  const tris = (g) => g.index.count / 3; for (let k = 0; k < KINDS + 2; k++) [4200, 1400, 560].forEach((most, lod) => { const g = k < KINDS ? folkGeo(k, lod) : folkGeo(0, lod, false, null, k); assert.ok(tris(g) < most, `${k}, level ${lod}: ${tris(g)}`); });
  for (const k of Array(SUITS).keys()) { const a = tris(suit(k)), b = tris(suit(k, false)); assert.ok(a < 9200 && b < 4200, `${SUIT_NAMES[k]}: ${a}, ${b}`); }      // (a few on a route, in full within 28 m)
  for (const g of [].concat(THINGS.map(thing), folkGeo(1, 0, true), folkGeo(4, 0, 'mild'), folkGeo(7, 0, 'mild'), folkGeo(6, 0, true))) { assert.ok(tris(g) > 1 && tris(g) < 5600, String(tris(g))); for (const a of Object.values(g.attributes)) assert.ok(a.array.every(Number.isFinite)); }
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
  const n = (g) => g.index.count / 3; for (const c of ['Vietnam', 'Peru', 'Morocco', 'Austria', 'Pakistan', 'Mexico', 'Spain', 'Belgium', 'Kenya', 'Norway', 'United States', 'Kyrgyzstan', 'Monaco', 'Romania', 'Egypt']) { const L = localOf(c); assert.ok(L.suits.every((n) => SUIT_NAMES.includes(n)), c); assert.ok(L.list.length >= 2, c); L.list.forEach((o, i) => { for (const [lod, most] of [[0, 6200], [1, 2400], [2, 900]]) { const g = folkGeo(LOCALS + i, lod, false, o); assert.ok(n(g) < most, `${c} ${o.hat}: ${n(g)}`); for (const a of Object.values(g.attributes)) assert.ok(a.array.every(Number.isFinite)); } }); }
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

test('far off: cards made from the people themselves, and nobody changes all at once', async () => {
  const { bakeCell, poseAt, CW, CH } = await import('../js/engine/fan-cards.js'), g = folkGeo(3, 2), sum = (c, k) => c.reduce((a, v, i) => a + (i % 4 === k ? v : 0), 0);
  for (const pose of [0, 1, 2]) for (const view of [0, 2, 4]) { const c = bakeCell(g, pose, view); assert.equal(c.length, CW * CH * 4); assert.ok(sum(c, 3) > 120 && sum(c, 3) < CW * CH * .5, `cover ${pose} ${view}: ${sum(c, 3)}`); for (const k of [0, 1, 2]) assert.ok(sum(c, k) > 4, `${pose} ${view} ${k}`); assert.ok(c.every((v) => v >= 0 && v <= 1)); }
  const high = (pose) => { const c = bakeCell(g, pose, 0); let y = 0; for (let i = 0; i < CW * CH; i++) if (c[i * 4 + 3] > .3) y = Math.max(y, Math.floor(i / CW)); return y; }; assert.ok(high(2) > high(0), 'his arms are up'); assert.deepEqual(poseAt([.1, 1, 0], 0, 2), [.1, 1, 0]);
  for (const [a, b] of OVER) assert.ok(b > a + 2); assert.ok(OVER[2][0] >= 120, 'no cards nearer than 120 m (owner, 2 Jan 2027)');
});
test('how loud a place is: the finish, a climb, a corner; quiet elsewhere', () => {
  assert.equal(moodAt({ toFinish: 400 }), 1); assert.equal(moodAt({ grade: .08 }), 1); assert.equal(moodAt({ corner: true }), 1); assert.equal(moodAt({ toFinish: 5000, grade: .01 }), 0); let calm = 0; for (let i = 0; i < 1000; i++) if ([DO.clap, DO.calm, DO.wave, DO.film].includes(pickQuiet(i / 1000))) calm++; assert.ok(calm > 700);
});
test('the far figures of every kind and country fit their table (fans.js FAR_T)', async () => {
  const T = +/FAR_T = (\d+)/.exec(readFileSync(new URL('../js/engine/fans.js', import.meta.url), 'utf8'))[1], most = (g) => g.index.count / 3; for (const c of [false, 'mild', true]) for (let k = 0; k < KINDS; k++) assert.ok(most(folkGeo(k, 2, c)) <= T, `${k} ${c}: ${most(folkGeo(k, 2, c))}`);
  for (const c of ['Vietnam', 'Peru', 'Morocco', 'Austria', 'Pakistan', 'Mexico', 'Spain', 'Belgium', 'Kenya', 'Norway', 'United States', 'Kyrgyzstan', 'Japan', 'France', 'Italy', 'Brazil']) for (const o of localOf(c)?.list || []) for (const w of [false, 'mild']) { const n = most(folkGeo(LOCALS, 2, w, o)); assert.ok(n <= T, `${c} ${JSON.stringify(o)}: ${n}`); }
});
