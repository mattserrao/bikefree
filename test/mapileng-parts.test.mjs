// Mã Pí Lèng's parts (mapileng treatment, 25 Dec 2026): painted fields whose colour says which crop grows on them, limestone towers rooted on slopes, the street kit of the plateau; all off unless a route asks.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { cropOf, HAGIANG_KINDS, MORE_HAGIANG } from '../js/engine/hagiang.js';
import { paintGround, barePaint } from '../js/engine/land-paint.js';
import { ENGINE_ROUTES } from '../js/engine/routes.js';

const read = (p) => JSON.parse(readFileSync(new URL(p, import.meta.url))), S = read('../routes/scenes/mapileng.json');

test('the red of a field says its crop', () => { for (const [v, c] of [[179, 'mustard'], [204, 'maize'], [230, 'rice'], [255, 'buckwheat'], [0, null], [100, null]]) assert.equal(cropOf(v / 255), c); });
test('plots: another shader than painted cinder, and nothing for a route without paint', () => {
  assert.equal(paintGround({}).key, ''); assert.equal(paintGround({ uPaintC: {} }).key, '-paint'); assert.equal(paintGround({ uPaintC: {}, uPaintPlots: {} }).key, '-plots');
  const P = { plots: true, x0: 0, z0: 0, w: 2, h: 1, W: 2, H: 1, data: new Uint8Array([255, 0, 0, 0]) }, c = { x: .5, z: .5, ok: 1, turf: 1, wild: 1 }, d = { x: 1.5, z: .5, ok: 1, turf: 1, wild: 1 }; barePaint(P, c); barePaint(P, d); assert.deepEqual([c.turf, c.paint, d.turf], [0, 1, 1]);
  for (const f of readdirSync(new URL('../routes/scenes/', import.meta.url)).filter((q) => /^[a-z0-9]+\.json$/.test(q) && q !== 'mapileng.json' && q !== 'ninhbinh.json' && q !== 'vallesagrado.json')) assert.ok(!read(`../routes/scenes/${f}`).landPaint?.plots, f);
});
test('its trees and crops have names of their own', () => { assert.ok(HAGIANG_KINDS.samoc && MORE_HAGIANG.karstcrops); assert.equal(ENGINE_ROUTES.mapileng.trees.eucalipto0, 'samoc'); });
test('every thing beside the road is in the kit, and none stands in the lane', () => {
  const kit = read('../models/mapileng/street.json').assets; for (const q of S.roadKit.items) { assert.ok(kit[q.asset], q.asset); if (q.lat != null && !['day', 'congcho'].includes(q.asset)) assert.ok(q.lat >= 3.5, `${q.asset} at ${q.atM}`); }
});
test('the towers stand clear of the road', () => { for (const t of ENGINE_ROUTES.mapileng.towers) assert.ok(Math.abs(t.side) > t.w * .6 + 4, `${t.atM}`); });

test('the moss is laid from above only on level land where a route asks; a held slab leans with its street', async () => {
  const { jungleGround, jungleUniforms } = await import('../js/engine/jungle-rock.js'), { planRoadKit } = await import('../js/world/toolbox/roadside/road-kit.js');
  const plain = jungleGround(jungleUniforms({ jungle: {} })), own = jungleGround(jungleUniforms({ jungle: { steepTo: .74 } })); assert.ok(plain.pars.includes('smoothstep(.34, .64, abs(nG.y))')); assert.ok(own.pars.includes('uJSteep + .16') && own.key !== plain.key);
  const at = { frameAt: (s) => ({ x: 0, y: 0, z: -s, fx: 0, fz: -1 }), heightAt: () => 5, toLocal: () => ({ x: 0, z: 0 }) }, [a, b] = planRoadKit([{ asset: 'a', atM: 0, y: 3, lean: .02 }, { asset: 'a', atM: 0, lean: .02 }], at); assert.equal(a.lean, .02); assert.ok(!('lean' in b));
});
