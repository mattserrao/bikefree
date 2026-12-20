// [1.32.0] The app's sound (js/sound.js): the files it names exist, the loop fits its file, events queue in order, and the
// settings turn each part off. A stand-in AudioContext: what was started, when.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync, readdirSync } from 'node:fs';
import { Sound, CUES, MENU, SCENES } from '../js/sound.js';
import { sanitizeSettings, DEFAULT_SETTINGS } from '../js/settings.js';

const R = (p) => new URL(`../${p}`, import.meta.url);
const wait = (ms) => new Promise((ok) => setTimeout(ok, ms));
const started = [];
const param = () => ({ value: 1, setTargetAtTime(v) { this.value = v; }, cancelScheduledValues() {} });
class AC {
  constructor() { this.state = 'running'; this.currentTime = 0; this.destination = {}; }
  node(x = {}) { return { connect(n) { return n; }, disconnect() {}, ...x }; }
  createDynamicsCompressor() { return this.node({ threshold: param(), ratio: param() }); }
  createGain() { return this.node({ gain: param() }); }
  createBufferSource() { const s = this.node({ start: (t, from = 0) => started.push({ file: s.buffer.file, from, loop: !!s.loop, s }), stop() { s.stopped = true; } }); return s; }
  async decodeAudioData(b) { return { file: b.file }; }
  async resume() { this.state = 'running'; } async suspend() { this.state = 'suspended'; }
}
globalThis.AudioContext = AC;
globalThis.fetch = async (u) => ({ ok: true, arrayBuffer: async () => ({ file: String(u).split('/').pop() }) });

test('sound: every file it names is there, listed for offline by its content', () => {
  const sw = readFileSync(R('sw-assets.js'), 'utf8');
  for (const f of [MENU.file, ...Object.keys(CUES).map((c) => `${c}.mp3`), ...Object.values(SCENES)]) { assert.ok(existsSync(R(`audio/${f}`)), f); assert.ok(sw.includes(`"audio/${f}"`), `${f} in sw-assets.js`); }
  assert.ok(MENU.start > 12 && MENU.end - MENU.start > 60);
});

test('sound: nothing before a click; the music starts with one, stops for a ride, and the switch works', async () => {
  started.length = 0; const S = new Sound();
  S.menuStart(); assert.equal(S.cue('finish'), false); await wait(5); assert.equal(started.length, 0);
  S.unlock(); S.unlock(); await wait(5);
  assert.equal(started.length, 1); assert.deepEqual([started[0].file, started[0].loop], ['menu.mp3', true]);
  S.menuStop(); assert.ok(started[0].s.stopped);
  S.configure({ menuMusic: false }); S.menuStart(); await wait(5); assert.equal(started.length, 1);
  S.configure({ menuMusic: true }); await wait(5); assert.equal(started.length, 2);
  // (a ride opened while the file loads: it never starts)
  S.menuStop(); S.menuStart(); S.menuStop(); await wait(5); assert.equal(started.length, 2);
});

test('sound: moments together play one at a time, the biggest first; repeats once; off is off', async () => {
  started.length = 0; const S = new Sound(); S.unlock();
  S.cue('segment'); S.cue('achievement'); S.cue('achievement'); S.cue('finish');
  await wait(220); assert.deepEqual(started.map((x) => x.file), ['finish.mp3']);
  await wait(CUES.finish.holdS * 1000 + 100); assert.deepEqual(started.map((x) => x.file), ['finish.mp3', 'achievement.mp3']);
  await wait(CUES.achievement.holdS * 1000 + 100); assert.equal(started.length, 3);
  S.cue('countdown', { now: true, from: 3 }); await wait(5); assert.deepEqual([started[3].file, started[3].from], ['countdown.mp3', 3]);
  S.configure({ eventSounds: false }); assert.equal(S.cue('best'), false);
  S.configure({ eventSounds: true, sound: false }); assert.equal(S.cue('best'), false);
});

test('sound: a win takes the finish\'s place, the KOM the PB\'s, whichever comes first', async () => {
  for (const order of [['finish', 'win'], ['win', 'finish'], ['best', 'kom'], ['kom', 'best'], ['win', 'tour'], ['achievement', 'achievement-big']]) {
    started.length = 0; const S = new Sound(); S.unlock();
    for (const id of order) S.cue(id);
    await wait(220); assert.equal(started.length, 1, order.join()); assert.ok(['win.mp3', 'kom.mp3', 'tour.mp3', 'achievement-big.mp3'].includes(started[0].file)); assert.equal(S.queue.length, 0);
  }
});

test('sound: every cue the app asks for is one there is', () => {
  const asked = new Set();
  for (const f of readdirSync(R('js/app'))) for (const m of readFileSync(R(`js/app/${f}`), 'utf8').matchAll(/sound\.cue\(([^;]*?)\);/g)) for (const q of m[1].replace(/\{.*$/, '').matchAll(/'([a-z-]+)'/g)) asked.add(q[1]);
  for (const a of asked) assert.ok(CUES[a], a);
  assert.deepEqual([...Object.keys(CUES)].filter((c) => !asked.has(c)), [], 'and none is unused');
});

test('sound: the podium\'s music runs with its scene and stops when it is skipped', async () => {
  started.length = 0; const S = new Sound(); S.unlock();
  S.sceneStart('podium'); await wait(5); assert.equal(started[0].file, 'podium.mp3'); S.sceneStop(); assert.ok(started[0].s.stopped);
  S.sceneStart('podium'); S.sceneStop(); await wait(5); assert.equal(started.length, 1, 'skipped while it loaded: never heard');
});

test('sound: its volumes are kept in range', () => {
  const s = sanitizeSettings({ ...DEFAULT_SETTINGS, menuMusicVol: 400, eventVol: 'x' });
  assert.deepEqual([s.menuMusicVol, s.eventVol], [100, DEFAULT_SETTINGS.eventVol]);
});
