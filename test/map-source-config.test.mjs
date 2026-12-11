// [10 Dec] The graph maps' settings live in their source config (tools/city/<id>.json): a rebuild writes the map's
// profile and effects from it, so a setting added to the generated map only (routes/cities/<id>.json) is lost on the
// next build — Long Valley lost its Breton shop fronts, hedgerows, coast life and photo-look trees that way (a3288777).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';

for (const id of ['longvalley']) {
  test(`${id}: every profile and effects setting in the built map is in its source config`, () => {
    const src = JSON.parse(readFileSync(`tools/city/${id}.json`, 'utf8')), map = JSON.parse(readFileSync(`routes/cities/${id}.json`, 'utf8'));
    const missing = Object.keys(map.profile || {}).filter((k) => !(k in (src.profile || {})))
      .concat(Object.keys(map.effects || {}).filter((k) => !(k in (src.effects || {}))).map((k) => `effects.${k}`));
    assert.deepEqual(missing, [], `only in routes/cities/${id}.json (a rebuild drops them): ${missing.join(', ')}`);
  });
}
