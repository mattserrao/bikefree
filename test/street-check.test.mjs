// tools/polish/street_check.py: street things in a wall, in the air, sunk or in the lane, on any route, from a dump (here a made-up one). On Pittsburgh it finds what tools/pghoakland/check_things.py finds. [toolbox review, 1 Jan 2027]
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = fileURLToPath(new URL('../', import.meta.url)), PY = spawnSync('python3', ['-c', 'import numpy']).status === 0, skip = !PY && 'no python3 with numpy';
const run = (...a) => { const r = spawnSync('python3', a, { cwd: ROOT, encoding: 'utf8' }); assert.equal(r.stderr, ''); return { out: r.stdout, status: r.status }; };
const wall = { p: [[40, -5], [60, -5], [60, 15], [40, 15]] };
/** the same small thing five times: as it should be, in a wall, in the air, sunk, in the lane */
const dump = (a) => ({ things: [[a, 5, 10, 5, 0, 1, 100, 8, 10, 9], [a, 50, 10, 5, 0, 1, 200, 8, -999, 10], [a, 5, 18, 5, 30, 1, 300, -8, 10, 9], [a, 5, 9, 5, 0, 1, 400, 8, 10, 9], [a, 5, 10, 5, 0, 1, 500, 0.5, 10, 10]], b: [wall] });
const withDump = (d, f) => { const dir = mkdtempSync(join(tmpdir(), 'street-')), file = join(dir, 'd.json'); try { writeFileSync(file, JSON.stringify(d)); return f(file); } finally { rmSync(dir, { recursive: true, force: true }); } };

test('each fault is found once, a thing that is skipped is not judged', { skip }, () => withDump(dump('ak_chapel'), (f) => {      // (aoraki: a road kit, its points kept as steps)
  const r = run('tools/polish/street_check.py', 'aoraki', f); assert.equal(r.status, 1);
  const at = (m, kind) => assert.match(r.out, new RegExp(`^${kind} ak_chapel ${m} `, 'm')); at(200, 'in a wall'); at(300, 'in the air'); at(400, 'sunk'); at(500, 'in the lane'); assert.doesNotMatch(r.out, / 100 /);
  assert.deepEqual(run('tools/polish/street_check.py', 'aoraki', f, '--skip', 'ak_ch,zz'), { out: '0 of 5\n', status: 0 });
  assert.doesNotMatch(run('tools/polish/street_check.py', 'aoraki', f, '--walls', 'ak_ch').out, /^sunk/m);
}));

test('on Pittsburgh: the same findings as its own check', { skip }, () => {
  const own = readFileSync(join(ROOT, 'tools/pghoakland/check_things.py'), 'utf8'), names = [...own.match(/^SKIP = \(([^)]*)\)/m)[1].matchAll(/'([^']+)'/g)].map((m) => m[1]); assert.ok(names.length > 20);
  const scene = JSON.parse(readFileSync(join(ROOT, 'routes/scenes/pghoakland.json'), 'utf8')), some = [...new Set(scene.street.items.map((q) => q.asset))].slice(0, 12), things = some.flatMap((a) => dump(a).things);
  withDump({ things, b: [wall] }, (f) => { const a = run('tools/pghoakland/check_things.py', f).out, b = run('tools/polish/street_check.py', 'pghoakland', f, '--skip', names.join(',')).out; assert.ok(a.split('\n').length > 10, a); assert.equal(b, a); });
});
