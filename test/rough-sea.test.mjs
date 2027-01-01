// [atlantic treatment, 23 Dec 2026] The gale coast's parts: the storm deck over the sky, trees bent by the wind, a bridge cast in one curve, what floats, rocks worn round — each only where a route asks.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import * as THREE from '../vendor/three.js';
import { SKY_GLSL } from '../js/engine/sky.js';
import { DECK, setDeck, decked, hideDisc } from '../js/engine/storm-deck.js';
import { ENGINE_ROUTES } from '../js/engine/routes.js';
import { WIND_KINDS, WIND_FORMS, WINDWARD } from '../js/engine/wind-trees.js';
import { kindOf } from '../js/engine/species.js';
import { depthAt, girderParts } from '../js/world/toolbox/structures/box-girder.js';
import { boatAt, backAt, lampAt, Afloat } from '../js/world/toolbox/effects/afloat.js';
import { roundRock } from '../js/world/toolbox/roadside/round-rocks.js';
import { SwellBursts } from '../js/world/toolbox/effects/swell-bursts.js';
import { SCENE_FIELDS } from '../js/world/toolbox/scene-schema.js';

const read = (p) => JSON.parse(readFileSync(new URL(`../${p}`, import.meta.url), 'utf8')), S = read('routes/scenes/atlantic.json');

test('storm deck: laid over the sky\'s own text, the open sky still there under another name; a look sets it, none clears it', () => {
  const g = decked(SKY_GLSL); assert.equal(g.split('vec3 skyFull(').length, 2); assert.ok(g.includes('vec3 skyOpen(vec3 d, float lod){')); assert.throws(() => decked('void main(){}'));
  assert.ok(hideDisc('x * pow(1. - cov * .98, 3.);').includes('deckAt')); setDeck([.9, .1, .5, .2]); assert.deepEqual(DECK.value.toArray(), [.9, .1, .5, .2]); setDeck(null); assert.equal(DECK.value.x, 0);
  assert.deepEqual(Object.keys(ENGINE_ROUTES).filter((k) => ENGINE_ROUTES[k].deck), ['vik', 'atlantic', 'hetchhetchy', 'crownrange', 'tremola', 'olympus', 'roubaix', 'buttevalley']); for (const q of ENGINE_ROUTES.atlantic.rideLight.keys) if (q.look.deck) assert.ok(q.look.deck.length === 4 && q.look.deck.every((v) => v >= 0 && v <= 1));
});

test('wind-bent trees: their names are known, their forms grow, and all turn one way', () => { for (const [k, [form]] of Object.entries(WIND_KINDS)) { assert.equal(kindOf(k)[0], k); assert.ok(WIND_FORMS[form] && WINDWARD.test(form)); } assert.ok(!WINDWARD.test('birch')); });

test('box girder: deepest over its main piers, thin between them, no hole in it, piers down to the sea bed', () => {
  const b = S.bridges[0]; assert.ok(b.girder); for (const m of b.mainPiers) assert.ok(Math.abs(depthAt(m, b) - b.girder.pierM) < .01); const mid = (b.mainPiers[0] + b.mainPiers[1]) / 2; assert.ok(Math.abs(depthAt(mid, b) - b.girder.midM) < .05);
  for (let m = b.fromM; m < b.toM; m++) assert.ok(Math.abs(depthAt(m + 1, b) - depthAt(m, b)) < .7, String(m));
  const q = girderParts({ ...b, fromM: 0, toM: 200, piers: [60, 140], mainPiers: [60, 140] }, { frameAt: (s) => ({ x: s, y: 20, z: 0, fx: 1, fz: 0 }), ground: () => -6 }); for (const g of [q.deck, q.rails]) { assert.ok(g.attributes.position.array.every(Number.isFinite)); assert.equal(g.attributes.position.count % 3, 0); g.computeBoundingBox(); } assert.ok(q.deck.boundingBox.min.y <= -8); assert.ok(q.rails.boundingBox.min.y > 19);
});

test('afloat: a boat stays by its place, an orca shows and goes under, a lamp flashes once a turn', () => {
  for (let t = 0; t < 60; t += .3) { const s = boatAt({ heaveM: 1.5 }, t); assert.ok(Math.abs(s.y) <= 1.51 && Math.abs(s.pitch) < .2); } const q = { everyS: 10, upS: 4, deepM: 3 }; assert.ok(backAt(q, 2).up && Math.abs(backAt(q, 2).y) < .01); assert.ok(!backAt(q, 7).up); assert.ok(lampAt({ everyS: 6 }, 0) > .95 && lampAt({ everyS: 6 }, 3) < .15);
  const kits = { get: () => new THREE.BoxGeometry(1, 1, 1) }, A = new Afloat(new THREE.Group(), [{ asset: 'x', kind: 'boat', atM: 100, right: 40, headDeg: 90 }, { kind: 'lamp', atM: 100, right: 60, y: 9 }], { frameAt: (s) => ({ x: s, z: 0, y: 5, fx: 1, fz: 0 }), kits }); A.tick(.1, { x: 0, z: 0 }); assert.equal(A.items.length, 2); assert.ok(A.items[0].o.visible); A.tick(.1, { x: 5000, z: 0 }); assert.ok(!A.items[0].o.visible && !A.items[1].o.visible); A.dispose();
});

test('round rocks: closed, as wide as the blocks they stand for', () => { for (const s of [41, 97]) { const g = roundRock(s), b = g.boundingBox; assert.ok(b.max.x - b.min.x > 5 && b.max.x - b.min.x < 14); assert.ok(b.max.y < 7 && b.min.y > -1); assert.ok([...g.attributes.normal.array].every(Number.isFinite)); } });

test('torn water has a shader of its own; the soft one stays as it was', () => { const f = { frameAt: (s) => ({ x: s, z: 0, y: 0, fx: 1, fz: 0 }) }, soft = new SwellBursts(new THREE.Group(), [{ atM: 1, puffs: 4 }], f), torn = new SwellBursts(new THREE.Group(), [{ atM: 1, puffs: 4, form: 'shatter' }], f); assert.equal(soft.mesh.material.customProgramCacheKey(), 'swell-bursts-1'); assert.notEqual(torn.mesh.material.customProgramCacheKey(), 'swell-bursts-1'); });

test('only the Atlantic Road asks for them (Lofoten for the shore rocks, Central Park for its rowing boats, Amalfi for its boats), every burst is down before its next, nothing afloat lies in the lane', () => {
  for (const k of ['afloat', 'shoreRocks']) { assert.ok(SCENE_FIELDS[k]); for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url)).filter((f) => f.endsWith('.json') && f !== 'atlantic.json' && !(k === 'shoreRocks' && (f === 'lofoten.json' || f === 'cairo.json' || f === 'kyoto.json')) && !(k === 'afloat' && (f === 'centralpark.json' || f === 'capepoint.json')) && !(k === 'afloat' && (f === 'amalfi.json' || f === 'chicago.json' || f === 'icefields.json' || f === 'bigsur.json' || f === 'jokulsarlon.json' || f === 'dynjandi.json' || f === 'sacalobra.json')))) assert.ok(!readFileSync(new URL(`../routes/scenes/${f}`, import.meta.url), 'utf8').includes(`"${k}"`), f); }
  for (const q of S.swellBursts) assert.ok(q.everyS >= 2 * Math.sqrt(2 * q.highM / 7.5) + .6 && Math.abs(q.right) > 9, JSON.stringify(q)); const kit = read('models/atlantic/coast.json').assets; for (const q of S.afloat) if (q.asset) assert.ok(kit[q.asset], q.asset);
});

test('the guardrail joins only where asked; the road past the finish is kept by the engine for the routes that ask (this one, Skaneateles Lake, Going-to-the-Sun, Torres del Paine, Linn Cove, Hunza, the Grossglockner, Kotor, Roubaix)', () => {
  const S = JSON.parse(readFileSync(new URL('../routes/scenes/atlantic.json', import.meta.url))), src = (f) => readFileSync(new URL('../' + f, import.meta.url), 'utf8');
  assert.ok(S.mountainRoad.guardwalls.every((g) => g.joined)); assert.ok(S.afloat.filter((q) => q.kind === 'rotor').length >= 3);
  assert.match(src('js/world/toolbox/structures/mountain-road.js'), /whole \|\| c\.joined \? step/); assert.equal((src('js/engine/routes.js').match(/roadOn: true/g) || []).length, 11);
});

test('the soft verge, the quiet names and the herds\' reach are off unless a route asks', () => {
  const src = (f) => readFileSync(new URL('../js/engine/' + f, import.meta.url), 'utf8');
  assert.match(src('ground.js'), /mat = dress\(o\.softVerge\)/); assert.match(src('ground.js'), /\$\{soft \? '-soft'/); assert.match(src('adopt.js'), /own\?\.quiet\?\.test/); assert.match(src('props.js'), /own\?\.herdM/);
  assert.equal(src('routes.js').split('quiet:').length - 1, 5, 'quiet:'); for (const [id, r] of Object.entries(ENGINE_ROUTES)) if ('softVerge' in r) assert.ok([true, false, 'fine'].includes(r.softVerge), `${id}: softVerge is true, 'fine' or false`);      // [toolbox review, 1 Jan 2027] the soft verge is a default now (defaults.js): its values are checked, its users no longer counted      // (softVerge: sleepyhollow, monza, crownrange, merzouga, jebeljais, nuwaraeliya, snaefell, capepoint, tremola, songkul, rastro, swartberg, alpedhuez, tourmalet, vallesagrado, aoraki, teide, dades, sacalobra, icefields, dalsnibba, haivan, kyoto, ninhbinh, timanfaya, giants, dynjandi, vik, masca, eriecanal, cairo, santorini, marrakech, hardknott, hellsgate, skaneateles, wuling, trecime, trollstigen, amalfi, atlantic, castillo, chalten, chapmans, denali, haleakala, lavaux, mapileng, roubaix; quiet: merzouga, vallesagrado, atlantic, centralpark, shimanami, siena, linncove, hunza, goingtothesun, kotor, hetchhetchy, tichka, bigsur, rio, machupicchu)
  assert.deepEqual(src('routes.js').split('\n').filter((l) => l.includes('herdM:')).map((l) => l.trim().split(':')[0]), ['atlantic', 'chicamocha']);      // (the routes that asked)
});
