// [amalfi treatment, 24 Dec 2026] The parts made for the Amalfi Coast, by what they promise: divers, a coast's lights, houses let into a cliff.
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
const { diveAt, fallS } = await import('../js/world/toolbox/life/cliff-divers.js'), { litAt } = await import('../js/world/toolbox/effects/coast-lights.js'), { ENGINE_ROUTES } = await import('../js/engine/routes.js');
const scene = (id) => JSON.parse(fs.readFileSync(new URL(`../routes/scenes/${id}.json`, import.meta.url))), S = scene('amalfi');

test('a diver stands, leaps, and goes in head first', () => {
  const h = 26, T = fallS(h); assert.ok(T > 2 && T < 3); assert.equal(diveAt(1, h).y, h); let was = 0;
  for (let u = 1.9; u < 1.9 + T; u += .05) { const d = diveAt(u, h); assert.ok(d.on && d.out >= was && d.y > -.5); was = d.out; }
  assert.ok(diveAt(1.9 + T - .01, h).tip > 3); assert.ok(!diveAt(1.9 + T + .1, h).on && diveAt(1.9 + T + .1, h).wet > 0);
});
test('the lights come on one after the other, all by the end', () => { const c = { fromM: 100, fullM: 200 }; let some = 0; for (let i = 0; i < 60; i++) { assert.equal(litAt(100, i, c), 0); assert.equal(litAt(200, i, c), 1); some += litAt(150, i, c) > .5; } assert.ok(some > 10 && some < 50); });
test('the engine’s tunnel is one of the scene’s, and the divers leap from the bridge', () => {
  const B = ENGINE_ROUTES.amalfi.bore, b = S.bridges[0]; for (const [m, n] of [[B.fromM, B.toM], B.second]) assert.ok(S.mountainRoad.tunnels.some((t) => t.fromM === m && t.toM === n)); assert.ok(!Object.entries(ENGINE_ROUTES).some(([id, o]) => !['amalfi', 'wuling', 'goingtothesun', 'transfagarasan', 'guanajuato'].includes(id) && o.bore?.second)); for (const d of S.cliffDivers) assert.ok(d.atM > b.fromM && d.atM < b.toM && Math.abs(d.right) > 5);
});
test('every house in the cliff has its niche, clear of the lane', () => { const V = S.place.filter((q) => /^am_villa/.test(q.asset)); assert.ok(V.length > 20); for (const q of V) { assert.ok(q.lateralM >= 7); assert.ok(S.niches.some((n) => n.atM === q.atM && n.side === q.side)); } });
test('off unless a scene asks', () => { for (const f of fs.readdirSync(new URL('../routes/scenes/', import.meta.url))) { if (f === 'amalfi.json' || f === 'snaefell.json' || !f.endsWith('.json')) continue; const rs = f === 'rastro.json'; const q = scene(f.slice(0, -5)); for (const k of [...(f === 'monaco.json' ? [] : ['cliffDivers']), ...(f === 'bigsur.json' || f === 'sleepyhollow.json' ? [] : ['coastLights']), 'niches']) if (k !== 'niches' || !['chapmans.json', 'deathroad.json', 'mapileng.json', 'haivan.json'].includes(f)) if (!(k === 'coastLights' && (f === 'rio.json' || rs))) assert.equal(q[k], undefined, `${f} ${k}`); } });
test('the second tunnel: what the ground\'s shader uses, it declares (a merge once dropped the line, and the land went)', () => { const g = fs.readFileSync(new URL('../js/engine/ground.js', import.meta.url), 'utf8'); for (const k of ["uniform vec3 uBoreC, uBoreD; uniform vec2 uBow;", "uBoreC ? ['A', 'C']", "'-bore2'"]) assert.equal(g.split(k).length, 2, k); });
