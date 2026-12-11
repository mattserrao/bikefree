// [11 Dec] tools/qc_emptiness.py on the fixed-route scenes (open item 6): every scene in tools/qc_emptiness.json within
// its limits, what counts (places, not atmospherics), and that a limit the scene can't meet fails the run.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, writeFileSync, mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { execFileSync, spawnSync } from 'node:child_process';

let py = true;
try { execFileSync('python3', ['-c', 'import numpy, scipy'], { stdio: 'ignore' }); } catch { py = false; }
const skip = !py && 'no python3 with numpy/scipy';
const cfg = JSON.parse(readFileSync('tools/qc_emptiness.json', 'utf8'));
const run = (...args) => spawnSync('python3', ['tools/qc_emptiness.py', ...args], { encoding: 'utf8' });

test('qc_emptiness config: the five route scenes, wilderness ones loose and documented, Alpe and Osnabrück stricter', () => {
  const ids = Object.keys(cfg.scenes).sort();
  assert.deepEqual(ids, ['alpedhuez', 'bigsur', 'goingtothesun', 'hetchhetchy', 'osnabrueck']);
  for (const id of ['bigsur', 'goingtothesun', 'hetchhetchy']) assert.match(cfg.scenes[id].note, /wilderness by design/, id);
  for (const id of ['alpedhuez', 'osnabrueck']) {
    for (const w of ['bigsur', 'goingtothesun', 'hetchhetchy']) {
      assert.ok(cfg.scenes[id].limit < cfg.scenes[w].limit && cfg.scenes[id].gapM < cfg.scenes[w].gapM, `${id} stricter than ${w}`);
    }
  }
});

test('qc_emptiness --all: every graph map and route scene within its limits', { skip }, () => {
  const r = run('--all', '--gaps', '0');
  assert.equal(r.status, 0, r.stdout + r.stderr);
  for (const id of [...Object.keys(cfg.maps), ...Object.keys(cfg.scenes)]) assert.match(r.stdout, new RegExp(`✓ ${id}:`), id);
});

test('qc_emptiness --scene: counts places (boards, lifts, buildings), never birds or the race-day crowd', { skip }, () => {
  const a = run('--scene', 'alpedhuez', '--gaps', '0');
  assert.equal(a.status, 0, a.stdout + a.stderr);
  for (const k of ['boards', 'buildings', 'lifts']) assert.match(a.stdout, new RegExp(`\\b${k} \\d+`), k);
  const g = run('--map', 'goingtothesun', '--gaps', '0');   // (--map takes a scene too)
  assert.equal(g.status, 0, g.stdout + g.stderr);
  assert.doesNotMatch(a.stdout + g.stdout, /ravens|eagles|ducks|crowd|flock|glaciers|fog/);
});

test('qc_emptiness --scene: past a limit exits 1; an excluded kind is not counted', { skip }, () => {
  const dir = mkdtempSync(join(tmpdir(), 'bf-empty-'));
  const strict = { ...cfg, scenes: { osnabrueck: { limit: 0.01, gapM: 100 }, hetchhetchy: { limit: 1, gapM: 1e6, exclude: ['bridges', 'dams'] } } };
  writeFileSync(join(dir, 'c.json'), JSON.stringify(strict));
  const o = run('--scene', 'osnabrueck', '--config', join(dir, 'c.json'));
  assert.equal(o.status, 1, o.stdout);
  assert.match(o.stdout, /✗ osnabrueck/);
  const h = run('--scene', 'hetchhetchy', '--config', join(dir, 'c.json'));
  assert.equal(h.status, 0, h.stdout + h.stderr);
  assert.doesNotMatch(h.stdout, /\bbridges \d|\bdams \d/);
});
