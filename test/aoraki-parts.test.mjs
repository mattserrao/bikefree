// Aoraki / Mount Cook's own parts (26 Dec 2026): the mountain laid over the land, the powder snow, the lupins' sea, and what the route promises.
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync, readdirSync, existsSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import * as THREE from '../vendor/three.js';
import { SculptedRock } from '../js/world/toolbox/landscape/sculpted-rock.js';
import { CloudFall } from '../js/engine/cloud-fall.js';
import { BEECH_KINDS } from '../js/engine/southern-beech.js';
const url = (f) => new URL(`../${f}`, import.meta.url), read = (f) => JSON.parse(readFileSync(url(f), 'utf8')), S = read('routes/scenes/aoraki.json'), at = () => ({ x: 0, z: 0 });
test('the mountain is one skin, higher than anything beside it, and marked as lying over the land', () => {
  const R = new SculptedRock(new THREE.Group(), S.sculptedRock, new Uint8Array(gunzipSync(readFileSync(url(S.sculptedRock.file)))), { toLocal: at }), m = R.group.children[0]; m.geometry.computeBoundingBox();
  assert.ok(m.position.y + m.geometry.boundingBox.max.y > 3690 && m.material.userData.overLand); R.dispose(); });
test('only the powder snow has billows; a cloud keeps its soft veil', () => { const q = S.cloudFall[0], f = (x) => new CloudFall(x, at).mesh.material.fragmentShader; assert.ok(q.billow && q.front && /float bl/.test(f(q))); assert.ok(!/float bl/.test(f({ ...q, billow: undefined }))); });
test('everything the road kit and the places ask for exists', () => { const kit = read(S.roadKit.kit), names = JSON.stringify(Object.keys(kit.assets)); for (const n of new Set(S.roadKit.items.map((q) => q.asset))) assert.ok(names.includes(`"${n}"`), n); for (const f of S.kits) assert.ok(existsSync(url(f)), f); });
test('beech and poplar have a form, a height and a colour', () => { for (const k of ['southbeech', 'southbeechyoung', 'southpoplar']) assert.equal(BEECH_KINDS[k].length, 4); });
test('low houses only: no five-storey fronts are left, and none from the map', () => { assert.ok(!S.frontRow && !S.buildings); for (const q of S.roadKit.items) assert.ok(!/flat|tower/.test(q.asset)); });
test('no other route has them unless it asks', () => { for (const f of readdirSync(url('routes/scenes/'))) if (/^[a-z]+\.json$/.test(f) && f !== 'aoraki.json' && f !== 'olympus.json') { const q = read(`routes/scenes/${f}`); assert.ok(!(q.sculptedRock?.overLand && f !== 'monaco.json') && !(q.summitLight?.rock && f !== 'buttevalley.json' && f !== 'monaco.json') && !q.cloudFall?.some?.((c) => c.billow), f); } });
