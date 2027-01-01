// An unknown key inside a scene's block fails the linter; only the old ones in tools/lint-baseline.json pass, as warnings.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { lintScene, BASELINE } from '../tools/lint_scene.mjs';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const scene = (id) => JSON.parse(readFileSync(join(ROOT, 'routes/scenes', `${id}.json`), 'utf8'));
const unknown = (list, key) => list.filter((e) => e.includes(`unknown field "${key}"`));

test('a new unknown key inside a block is an error, with the right key suggested', () => {
  const bad = { ...scene('kyoto'), treeRows: [{ fromM: 0, toM: 100, side: 1 }] };
  const { errors, warnings } = lintScene(bad, 'kyoto');
  assert.equal(unknown(errors, 'treeRows.side').length, 1);
  assert.match(unknown(errors, 'treeRows.side')[0], /did you mean "sides"/);
  assert.equal(unknown(warnings, 'treeRows.side').length, 0);
});

test('an old one in the baseline is a warning marked (known), for its own scene and key only', () => {
  const s = scene('meteora'), { errors, warnings } = lintScene(s, 'meteora.json');
  assert.deepEqual(errors, []);
  assert.ok(unknown(warnings, 'treeRows.side').length && unknown(warnings, 'treeRows.side').every((w) => w.endsWith('(known)')));
  assert.ok(unknown(lintScene(s, 'another').errors, 'treeRows.side').length);
  assert.equal(unknown(lintScene({ ...s, treeRows: [{ sidez: 1 }] }, 'meteora').errors, 'treeRows.sidez').length, 1);
});

test('the baseline holds no entry that is no longer needed', () => {
  for (const [id, keys] of Object.entries(BASELINE)) {
    const { errors } = lintScene(scene(id), id, {});
    for (const key of keys) assert.ok(unknown(errors, key).length, `${id}: "${key}" is not in the scene any more, or is a known field now: take it out of tools/lint-baseline.json`);
  }
});
