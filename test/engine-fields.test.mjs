// The engine's switches (js/engine/routes.js) and the table that describes them (js/engine/route-fields.js) agree, the linter
// finds the mistakes it is there for, and the game never loads the table.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { ENGINE_ROUTES } from '../js/engine/routes.js';
import { ENGINE_FIELDS } from '../js/engine/route-fields.js';
import { lintEngineRoutes, literalKeys } from '../tools/lint_engine_routes.mjs';

const ROOT = new URL('..', import.meta.url), read = (p) => readFileSync(new URL(p, ROOT), 'utf8');

test('every route passes the engine linter (npm run lint:engine)', () => {
  assert.deepEqual(lintEngineRoutes(ENGINE_ROUTES, read('js/engine/routes.js')).errors, []);
});

test('every switch a route has is described, and every one described is used or marked unused', () => {
  const used = new Set(Object.values(ENGINE_ROUTES).flatMap((r) => Object.keys(r)));
  assert.deepEqual([...used].filter((k) => !ENGINE_FIELDS[k]), []);
  assert.deepEqual(Object.keys(ENGINE_FIELDS).filter((k) => !used.has(k) && !ENGINE_FIELDS[k].unused), []);
  for (const [k, f] of Object.entries(ENGINE_FIELDS)) {
    assert.equal(typeof f.doc, 'string', k);
    if (f.reads) assert.match(read(f.reads), new RegExp(`\\b${k}\\b`), `${f.reads} reads ${k}`);
  }
});

test('the linter finds a misspelt switch, a misspelt key, a wrong type and a route named twice', () => {
  const errors = (r, s) => lintEngineRoutes(r, s).errors.join('\n');
  assert.match(errors({ a: { rockKnd: 'granite' } }), /unknown switch "rockKnd" \(did you mean "rockKind"\?\)/);
  assert.match(errors({ a: { road: { mosy: true } } }), /unknown key "road\.mosy" \(did you mean "mossy"\?\)/);
  assert.match(errors({ a: { falls: [{ sprey: 1 }] } }), /"falls\.sprey" \(did you mean "spray"\?\)/);
  assert.match(errors({ a: { green: '0.5' } }), /"green" should be number, not string/);
  assert.equal(errors({ a: { trees: { anything0: 'scots' } } }), '');
  const twice = "export const ENGINE_ROUTES = {\n  // b: { it's only a comment }\n  a: { plain: /[/'{]b: /, look: { label: 'c: {' } }, b: {},\n  'a': {} };";
  assert.deepEqual(literalKeys(twice, twice.indexOf('{')), ['a', 'b', 'a']);
  assert.match(errors({}, twice), /^a: stands twice/);
});

test('no file of the game names the table', () => {
  const files = readdirSync(new URL('js/', ROOT), { recursive: true }).filter((f) => /\.m?js$/.test(f) && !/(^|[\\/])route-fields\.js$/.test(f));
  assert.ok(files.length > 100);
  assert.deepEqual(files.filter((f) => read(`js/${f.replaceAll('\\', '/')}`).includes('route-fields')), []);
});
