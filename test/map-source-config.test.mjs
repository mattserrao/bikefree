// [10 Dec] The graph maps' settings live in their source config (tools/city/<id>.json): a rebuild writes the map's
// profile and effects from it, so a setting added to the generated map only (routes/cities/<id>.json) is lost on the
// next build — Long Valley lost its Breton shop fronts, hedgerows, coast life and photo-look trees that way (a3288777).
// [11 Dec] Every graph map (routes/cities/graph-cities.json with a source config), and the values too, not just the keys
// (CNY's lean layers and tree settings and NYC's groundLift had drifted into the built maps only).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
import { isDeepStrictEqual } from 'node:util';

// (settings a build step writes into the built map after the build: tools/longvalley/mole_spur.mjs adds the Môle's bridge)
const BUILD_STEP = { longvalley: ['modelBridges'] };
const ids = JSON.parse(readFileSync('routes/cities/graph-cities.json', 'utf8')).map((m) => m.id).filter((id) => existsSync(`tools/city/${id}.json`));

test('every graph map with a source config is checked', () => {
  for (const id of ['pgh', 'cny', 'skan', 'nyc', 'outwest', 'longvalley']) assert.ok(ids.includes(id), id);
});

const obj = (p) => (typeof p === 'string' ? { preset: p } : p || {});
for (const id of ids) {
  const src = JSON.parse(readFileSync(`tools/city/${id}.json`, 'utf8')), map = JSON.parse(readFileSync(`routes/cities/${id}.json`, 'utf8'));
  const sp = obj(src.profile), mp = obj(map.profile), se = src.effects || {}, me = map.effects || {};
  test(`${id}: every profile and effects setting in the built map is in its source config`, () => {
    const missing = Object.keys(mp).filter((k) => !(k in sp)).concat(Object.keys(me).filter((k) => !(k in se)).map((k) => `effects.${k}`));
    assert.deepEqual(missing, [], `only in routes/cities/${id}.json (a rebuild drops them): ${missing.join(', ')}`);
  });
  test(`${id}: the built map's profile and effects match its source config`, () => {
    const skip = BUILD_STEP[id] || [];
    const differ = Object.keys(mp).filter((k) => k in sp && !skip.includes(k) && !isDeepStrictEqual(sp[k], mp[k]))
      .concat(Object.keys(me).filter((k) => k in se && !isDeepStrictEqual(se[k], me[k])).map((k) => `effects.${k}`));
    assert.deepEqual(differ, [], `routes/cities/${id}.json differs from tools/city/${id}.json (a rebuild reverts them): ${differ.join(', ')}`);
  });
}
