// The Hour record's sound (js/hall-sound/): whole hours ridden through the director. Nothing is said twice, nothing is said that isn't so, the two never
// start over each other, the countdown falls on its seconds, every file is there, and it all works without the commentators. [hour sound, 30 Dec 2026]
import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { Director } from '../js/hall-sound/director.js';
import * as pack from '../js/hall-sound/velodrome.js';
import { LAP_M } from '../js/velodrome/track.js';
const R = (p) => new URL(`../${p}`, import.meta.url), words = existsSync(R('js/hall-sound/commentary.js')) ? await import('../js/hall-sound/commentary.js') : null;
const SCRIPT = words?.SCRIPT ?? null;

const rng = (n) => () => { n = (n * 16807) % 2147483647; return n / 2147483647; };
/** ride({ watts(t), v(t), best m/s | null }) → every action with its time and the state it was asked in */
function ride({ watts = () => 200, v = () => 11, best = 10.9, script = SCRIPT, seed = 5 } = {}) {
  const d = new Director({ pack, script, random: rng(seed) }), log = d.atLine().map((a) => ({ ...a, t: -10 })); let m = 0;
  for (let t = .1; t < 3600; t += .1) { m += v(t) * .1; const gapM = best == null ? null : m - best * t; for (const a of d.update({ t, s: pack.LAP * .02 + m, v: v(t), watts: watts(t), gapM, moving: v(t) > .5 })) { log.push({ ...a, t, gapS: gapM == null ? null : gapM / v(t) }); if (a.say) d.spoke(a.say.reduce((x, n) => x + script[n].text.length / 15 + .2, 0)); } }
  return [...log, ...d.over({ ahead: true }).map((a) => ({ ...a, t: 3600 }))];
}
const wave = (t) => 200 + 60 * Math.sin(t / 130) + (t % 700 > 640 ? 60 : 0), RIDES = { even: {}, waves: { watts: wave, v: (t) => 11 + (wave(t) - 200) / 80, best: 11 }, first: { best: null, watts: wave }, behind: { best: 11.4, watts: (t) => 220 - t / 40 } };
const said = (log) => log.filter((a) => a.say), names = (log) => said(log).flatMap((a) => a.say);

test('the lap: one tunnel at its start and end, every place named, metres to its mouth', () => {
  assert.equal(pack.zoneAt(0).id, 'tunnel'); assert.equal(pack.zoneAt(LAP_M - 5), pack.zoneAt(5)); assert.equal(pack.zoneAt(-5).tunnel, true); assert.equal(pack.toTunnel(3), 0); assert.ok(Math.abs(pack.toTunnel(LAP_M - 115) - 100) < 1e-6);
  const seen = []; for (let s = 0; s < LAP_M; s++) if (seen.at(-1) !== pack.zoneAt(s).id) seen.push(pack.zoneAt(s).id); assert.deepEqual(seen, ['tunnel', 'finish', 'east', 'bridge', 'west', 'back', 'tunnel']);
});
test('every file asked for is there, and no file lies unused', () => {
  const need = new Set(['hum', 'life', 'roar', 'burst', ...pack.CHANTS.map((c) => c.id), ...Object.values(pack.MOMENTS).flat()]);
  for (const f of need) assert.ok(existsSync(R(`audio/hall/${f}.mp3`)), f);
  for (const f of readdirSync(R('audio/hall/'))) if (f.endsWith('.mp3') && f !== 'voices.mp3') assert.ok(need.has(f.slice(0, -4)), `${f} is not used`);
});
test('the hall: quiet in the middle, all of it at the end; many chants, none twice in a row of eight', () => {
  assert.ok(pack.heatAt(1800) < .2 && pack.heatAt(600) > .4 && pack.heatAt(3599) > .95); const c = ride().filter((a) => a.chant).map((a) => a.play);
  assert.ok(new Set(c).size >= 20, `${new Set(c).size} different`); c.forEach((x, i) => assert.ok(!c.slice(Math.max(0, i - 3), i).includes(x), x));
});
test('the count: a push from the hall as ten seconds begin, each number on its second', { skip: !SCRIPT }, () => {
  const n = ride().filter((a) => a.number); assert.deepEqual(n.map((a) => a.number), [10, 9, 8, 7, 6, 5, 4, 3, 2, 1]); for (const a of n) assert.ok(Math.abs(a.t + a.delay - (3600 - a.number)) < .01);
});
for (const [k, r] of Object.entries(RIDES)) test(`commentary, ${k}: nothing twice, nothing untrue, no talking over the last exchange`, { skip: !SCRIPT }, () => {
  const log = ride(r), all = names(log); assert.equal(new Set(all).size, all.length); assert.ok(all.length > 25, `${all.length} lines`); let end = -99;
  for (const a of said(log)) {
    if (a.t > 0 && a.why !== 'over') assert.ok(a.t >= end - .6, `${a.say[0]} at ${a.t.toFixed(0)}, the last ran to ${end.toFixed(0)}`); if (a.t > 0) end = a.t + a.say.reduce((x, n) => x + SCRIPT[n].text.length / 15 + .2, 0);
    for (const n of a.say) {
      if (r.best === null) assert.ok(!/^B-|chase|f4/.test(n), `${n} without a best hour`);
      if (/-ahead$/.test(n)) assert.ok(a.gapS >= 3, n); if (/-behind$/.test(n)) assert.ok(a.gapS <= -3, n); if (/-level$/.test(n)) assert.ok(Math.abs(a.gapS) < 3, n);
      if (n === 'chase-1') assert.ok(a.gapS < -3.4 && a.gapS > -4.4, `four seconds: ${a.gapS}`); if (n === 'chase-2') assert.ok(a.gapS < -2.4 && a.gapS > -3.3); if (n === 'chase-6' || n === 'f4') assert.ok(a.gapS >= 0);
      if (n === 'A-middle-up') assert.ok(a.t > 1500 && a.t < 2100); if (n === 'A-late-steady') assert.ok(a.t > 3000); if (n === 'lonely-0') assert.ok(a.t >= 1800 && a.t < 1850); if (n === 'last-0') assert.ok(a.t >= 3000 && a.t < 3050); if (/^f[1-5]/.test(n)) assert.ok(a.t > 3540 && a.t < 3587);
    }
  }
});
test('stopping: the hall sinks to a hum and nobody talks about your pace; the test bench may jump', () => {
  const d = new Director({ pack, script: SCRIPT, random: rng(3) }), out = []; let s = 0; for (let t = 0; t < 400; t += .1) { const on = t < 300, v = on ? 11 : 0; s += v * .1; out.push(...d.update({ t, s, v, watts: on ? 200 : 0, gapM: on ? 5 : -900, moving: on }).map((a) => ({ ...a, t }))); }
  assert.ok(out.filter((a) => a.heat != null).at(-1).heat < .1); assert.equal(out.filter((a) => a.t > 303 && (a.say || a.chant)).length, 0); assert.ok(Array.isArray(d.update({ t: 3535, s, v: 11, watts: 200, gapM: 20, moving: true })));
});
test('without the commentators all the rest plays', () => { const log = ride({ script: null }); assert.equal(said(log).length + log.filter((a) => a.number).length, 0); assert.ok(log.some((a) => a.play === 'countcrowd') && log.some((a) => a.play === 'finish') && log.some((a) => a.end)); });
test('the lines: each has its bytes in the one file', { skip: !words }, async () => {
  const all = readFileSync(R('audio/hall/voices.mp3')); globalThis.fetch = async () => ({ ok: true, arrayBuffer: async () => all.buffer.slice(all.byteOffset, all.byteOffset + all.length) }); let sum = 0;
  for (const n of words.LINES) { const b = new Uint8Array(await words.line(n, 'http://x/')); assert.ok(b.length > 1500 && b[0] === 0x49 || b[0] === 0xff, n); sum += b.length; } assert.equal(sum, all.length); for (const n of Object.keys(SCRIPT)) assert.ok(words.LINES.includes(n), n); assert.equal(words.COUNT.length, 10);
});
export { ride, names, said };
