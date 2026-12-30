// [1.3.1] Moments: the emotes on the rider (they wait until it's safe, ease in and out, end), the emotes in the kit
// catalog, the finish's crowd beside the FINISH arch (people facing the road, barriers, flags), the celebration a win plays.
import { test } from 'node:test';
import assert from 'node:assert/strict';

// (a canvas the flag atlas can draw on, without a browser)
globalThis.document ??= { createElement: () => ({ width: 0, height: 0, getContext: () => new Proxy({}, { get: () => () => ({ addColorStop() {} }), set: () => true }) }) };

test('the rider\'s emotes: each defined, the arms only when it\'s safe (not sprinting, not up a steep climb), easing in and out, then done', async () => {
  const { EMOTES, EMOTE_RULES } = await import('../js/world/rider.js');
  const { EMOTE_ITEMS, KIT_BY_ID, DEFAULT_KIT, KIT_SLOTS } = await import('../js/kit/catalog.js');
  assert.equal(EMOTE_ITEMS.length, 21, 'twenty-one emotes, keys 1–9, 0, -, =, the backslash, [, ], ;, the apostrophe, the comma, the full stop, the slash and the backtick');
  for (const it of EMOTE_ITEMS) { assert.ok(EMOTES[it.emote], it.id); assert.ok(it.icon && it.how); }
  assert.ok(EMOTE_ITEMS[0].unlock.some((r) => r.type === 'default'), 'arms up: from the start');
  assert.ok(!KIT_SLOTS.includes('emote') && !DEFAULT_KIT.emote, 'played, not worn');
  for (const [name, e] of Object.entries(EMOTES)) assert.ok(e.dur > 1 && e.dur < 4.5 && e.sitUp >= 0 && e.sitUp <= 1, name);
  assert.ok(EMOTE_RULES.grade > 0 && EMOTE_RULES.ftp > 1 && EMOTE_RULES.waitS > 0);
  assert.equal(KIT_BY_ID['emote-bow'].unlock[0].tour, 'grand-tour-brumes');
});

test('the finish\'s crowd: people both sides facing the road, thickest at the line, barriers along the edges, flags on poles', async () => {
  const { finishCrowd, FINISH_CROWD } = await import('../js/world/toolbox/roadside/finish-crowd.js');
  const n = 60, dist = [], xs = [], zs = [], ele = [];
  for (let i = 0; i < n; i++) { dist.push(i * 10); xs.push(0); zs.push(i * 10); ele.push(0); }
  const route = { dist, ele, total: (n - 1) * 10, closed: false };
  const d = finishCrowd({ route, index: { xs, zs }, atM: 400, ground: () => 0, seed: 3 });
  const people = d.group.userData.people;
  assert.ok(people > 80 && people < 400, `${people} people`);
  const crowd = d.group.getObjectByName('Finish crowd people'), bars = d.group.getObjectByName('Finish barriers'), flags = d.group.getObjectByName('Finish flags');
  assert.ok(crowd && bars && flags);
  assert.equal(crowd.count, people);
  // each person off the road (|x| beyond the road and its barrier), and within the stretch
  const THREE = await import('../vendor/three.js'), m = new THREE.Matrix4(), p = new THREE.Vector3();
  let nearLine = 0, farBack = 0;
  for (let i = 0; i < crowd.count; i++) {
    crowd.getMatrixAt(i, m); p.setFromMatrixPosition(m);
    assert.ok(Math.abs(p.x) > 3.5 + 1, `person ${i} at x ${p.x.toFixed(2)}: off the road`);
    assert.ok(p.z > 400 - FINISH_CROWD.beforeM - 2 && p.z < 400 + FINISH_CROWD.afterM + 2);
    if (Math.abs(p.z - 400) < 15) nearLine++; else if (p.z < 400 - 45) farBack++;
  }
  assert.ok(nearLine / 30 > farBack / 30, 'thicker at the line than back down the road');
  assert.ok(bars.count >= 20 && flags.count >= 8);
  // a bank falling away more than maxDrop: no one there
  const steep = finishCrowd({ route, index: { xs, zs }, atM: 400, ground: () => -10, seed: 3 });
  assert.equal(steep.group.userData.people, 0);
  d.dispose(); steep.dispose();
});

test('a win\'s celebration: the best emote earned for it', async () => {
  // (the app's module needs the page: the rule itself, as emotes-ui.js celebrationFor applies it)
  const src = (await import('node:fs')).readFileSync(new URL('../js/app/emotes-ui.js', import.meta.url), 'utf8');
  assert.match(src, /kind === 'tour-win'\) return detail\.grand && has\('emote-bow'\) \? 'bow' : has\('emote-crossed-arms'\) \? 'crossedArms' : 'armsUp'/);
  assert.match(src, /kind === 'segment-top'\) return has\('emote-fist-pump'\) \? 'fistPump' : 'armsUp'/);
});
