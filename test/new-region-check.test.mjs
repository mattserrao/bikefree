// Every route that is out is registered everywhere the app looks for it (tools/new_region.py check: the same words tell whoever
// adds the next one what is still missing).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const ROOT = fileURLToPath(new URL('../', import.meta.url));
const PY = spawnSync('python3', ['--version']).status === 0;

test('no route lacks a registration', { skip: !PY && 'no python3' }, () => {
  const r = spawnSync('python3', ['tools/new_region.py', 'check', '--all'], { cwd: ROOT, encoding: 'utf8' });
  const missing = r.stdout.split('\n').filter((l) => l && !/ note: /.test(l)).join('\n');
  assert.equal(r.status, 0, `${missing}\n${r.stderr}`);
  assert.match(r.stdout, /^0 missing\b/m);
});
