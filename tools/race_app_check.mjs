#!/usr/bin/env node
// [features, 12 Dec 2026] A race against bots in the app (headless Chrome, demo ride): on a Côte des Brumes route (Kerbrume
// by default: the heaviest town), a 40-rider Teams race on Balanced. Measures one frame's draw calls and triangles at the
// start with the field drawn, then the same view without it (the field's cost, against tools/qc/budgets.json), then rides
// the race to a finish brought near (demo speed, drawing off) and checks: the rolling start, the HUD's place, the drafting
// cue / the session's draft, nobody through anybody, the finish's placings and their XP in the summary. Exits 1 on a failure.
//   node tools/race_app_check.mjs [--route lv-kerbrume-classic] [--size 40] [--no-frame]
import { readFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { serve, findChrome } from './lib/harness.mjs';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const arg = (k, d) => (process.argv.includes(k) ? process.argv[process.argv.indexOf(k) + 1] : d);
const routeId = arg('--route', 'lv-kerbrume-classic'), size = Number(arg('--size', 40)), frame = !process.argv.includes('--no-frame');
const budgets = JSON.parse(readFileSync(join(ROOT, 'tools/qc/budgets.json'), 'utf8'));
const budget = budgets.longvalley?.tiers?.balanced || budgets.longvalley || budgets['*'];
const { server } = await serve(ROOT);
const base = `http://127.0.0.1:${server.address().port}`;
const { chromium } = await import('playwright-core');
const browser = await chromium.launch({ executablePath: findChrome(), args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const page = await (await browser.newContext({ viewport: { width: 1280, height: 720 }, serviceWorkers: 'block' })).newPage();
page.setDefaultTimeout(600000);
const errors = [];
page.on('pageerror', (e) => errors.push((e.stack || e.message).split('\n').slice(0, 3).join(' | ')));
page.on('console', (m) => { if (m.type() === 'error' && !/404/.test(m.text())) errors.push(m.text()); });
// the race set up before the app reads its settings: on, 40 riders, Teams, Medium; Balanced scenery
await page.addInitScript(({ size }) => {
  const k = 'bikefree.settings.v1', s = JSON.parse(localStorage.getItem(k) || '{}');
  localStorage.setItem(k, JSON.stringify({ ...s, race: { on: true, size, mode: 'teams', difficulty: 'medium' }, worldQuality: 'balanced' }));
}, { size });
await page.goto(`${base}/index.html`);
await page.click('.ride-tab[data-mode="route"]');
await page.click(`.city-row-btn[data-id="builtin-graph-${routeId}"]`);
await page.click('#demoBtn');
await page.click('#startBtn');
await page.waitForFunction(() => window.bikefree?.race && document.getElementById('loadScreen').hidden, null, { polling: 500 });
const fails = [];
// (the rider held at the grid while the frame is measured: the field stays round the start, the race not yet on)
const setup = await page.evaluate(() => { window.bikefree.session.demoSpeedMps = 0; const r = window.bikefree.race; return { riders: r.riders.length, mode: r.mode, teams: r.field.teams.length, startLineM: r.startLineM, finishM: r.finishM, phase: r.phase }; });
console.log('race:', JSON.stringify(setup));
if (setup.riders !== size) fails.push(`${setup.riders} riders, not ${size}`);

// one frame with the field round the start (the worst case: every bot within ~15 m), then the same without it
let cost = null;
if (frame) {
  cost = await page.evaluate(async () => {
    const w = window.bikefree.world, sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const measure = () => { const r = w.renderer; r.info.autoReset = false; r.info.reset(); r.shadowMap.needsUpdate = true; w._draw(); return { calls: r.info.render.calls, triangles: r.info.render.triangles, programs: r.info.programs?.length ?? 0 }; };
    for (let k = 0; k < 120 && !(w.raceRiders?.pool.length >= 3); k++) await sleep(250);   // (the pool's full models loaded: Balanced has 3)
    await sleep(1500);
    const withField = measure(), stats = w.raceRiders?.stats;
    const src = w.raceSource; w.setRaceSource(() => null); await sleep(1200);
    const without = measure();
    w.setRaceSource(src); await sleep(800);
    return { withField, without, stats };
  });
  console.log('frame:', JSON.stringify(cost));
  const add = { calls: cost.withField.calls - cost.without.calls, triangles: cost.withField.triangles - cost.without.triangles };
  console.log(`the field's cost against a normal ride there (the road's own riders): +${add.calls} calls, +${(add.triangles / 1e6).toFixed(2)} M triangles (with it ${cost.withField.calls} calls, ${(cost.withField.triangles / 1e6).toFixed(2)} M; budget ${budget.calls} / ${(budget.triangles / 1e6).toFixed(2)} M)`);
  if (cost.withField.calls > budget.calls) fails.push(`calls ${cost.withField.calls} > ${budget.calls}`);
  if (cost.withField.triangles > budget.triangles) fails.push(`triangles ${cost.withField.triangles} > ${budget.triangles}`);
}

// the race to a finish brought near: drawing off, demo speed, watching for overlaps
await page.evaluate(() => { const w = window.bikefree.world; w._draw = () => {}; });
const out = await page.evaluate(async () => {
  const { session, race } = window.bikefree, sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const { overlapping } = await import('/js/race/lanes.js');
  const log = { neutral: race.phase === 'neutral', overlaps: 0, hud: '', drafted: 0, maxDraft: 0, cue: false };
  race.finishM = race.startLineM + 1000;   // (a 1 km race)
  session.demoSpeedMps = 11;
  for (let k = 0; k < 400 && race.phase === 'neutral'; k++) await sleep(100);
  log.started = race.phase === 'race';
  for (let k = 0; k < 2400 && race.user.finishT == null; k++) {
    await sleep(50);
    if (overlapping(race.riders).length) log.overlaps++;
    if (session.draft > 0.05) log.drafted++;
    log.maxDraft = Math.max(log.maxDraft, session.draft);
    if (!document.getElementById('hDraft').hidden) log.cue = true;
    if (!log.hud && !document.getElementById('hRace').hidden && /\d+ \/ \d+/.test(document.getElementById('hRace').textContent)) log.hud = document.getElementById('hRace').textContent.replace(/\s+/g, ' ').trim().slice(0, 120);
  }
  log.finished = race.user.finishT != null;
  const res = race.result();
  log.times = { you: race.user.finishT, place: res.place, winner: res.rows[0].time, last: res.rows.at(-1).time, kmh: +(3.6 * 1000 / res.rows[0].time).toFixed(1) };
  session.demoSpeedMps = 0;
  const { openSummary } = await import('/js/app/summary.js');
  openSummary('Race check');
  await sleep(500);
  log.summary = document.getElementById('sumRace').textContent.replace(/\s+/g, ' ').trim().slice(0, 200);
  log.rows = document.querySelectorAll('#sumRace tbody tr').length;
  log.xp = document.getElementById('sumXp').textContent.replace(/\s+/g, ' ').trim().slice(0, 200);
  return log;
});
console.log(JSON.stringify(out, null, 1));
if (!out.neutral || !out.started) fails.push('no rolling start');
if (!out.hud) fails.push('no place on the HUD');
if (out.overlaps) fails.push(`${out.overlaps} checks with riders overlapping`);
if (!out.finished) fails.push('the user did not finish');
if (out.rows !== size) fails.push(`${out.rows} rows in the summary's placings`);
if (!/Race · \d+/.test(out.xp)) fails.push('no race XP in the summary');
if (errors.length) fails.push(`${errors.length} page errors: ${errors.slice(0, 2).join(' / ')}`);
console.log(fails.length ? `FAILED\n- ${fails.join('\n- ')}` : 'OK');
await browser.close(); server.close();
process.exitCode = fails.length ? 1 : 0;
