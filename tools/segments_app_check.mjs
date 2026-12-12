#!/usr/bin/env node
// [segments fix, 11 Dec 2026] The segment banner in the app (headless Chrome, demo ride, no drawing): on a Côte des Brumes
// route, put the rider before a run of back-to-back segments and ride through them. Checks: the banner counts down the last
// 100 m and is never blank between the countdown and the live banner (GO across the line), a stop on a segment counts on
// its time, the earlier result stays under the next segment's banner, no PB toast, the screen reader's line only on
// start / finish, the summary lists the segments; and that a junction's way onto a segment names it.
// Saves banner stills to tools/snapshots/segments/. Exits 1 on a failure.
//   node tools/segments_app_check.mjs [--route lv-loop]
import { mkdirSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { serve, findChrome } from './lib/harness.mjs';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const OUT = join(ROOT, 'tools/snapshots/segments');
mkdirSync(OUT, { recursive: true });
const routeId = process.argv.includes('--route') ? process.argv[process.argv.indexOf('--route') + 1] : 'lv-loop';
const { server } = await serve(ROOT);
const base = `http://127.0.0.1:${server.address().port}`;
const { chromium } = await import('playwright-core');
const browser = await chromium.launch({ executablePath: findChrome(), args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const page = await (await browser.newContext({ viewport: { width: 1280, height: 720 }, serviceWorkers: 'block' })).newPage();
page.setDefaultTimeout(600000);
const errors = [];
page.on('pageerror', (e) => errors.push((e.stack || e.message).split('\n').slice(0, 3).join(' | ')));
page.on('console', (m) => { if (m.type() === 'error' && !/404/.test(m.text())) errors.push(m.text()); });
await page.goto(`${base}/index.html`);
await page.click('.ride-tab[data-mode="route"]');
await page.click(`.city-row-btn[data-id="builtin-graph-${routeId}"]`);
await page.click('#demoBtn');
await page.evaluate(() => { setInterval(() => { const w = window.bikefree?.world; if (w && !w.__noDraw) { w.__noDraw = true; w._draw = () => {}; } }, 20); });
await page.click('#startBtn');
await page.waitForFunction(() => window.bikefree?.session?.running && document.getElementById('loadScreen').hidden, null, { polling: 500 });

// the route's segments, and the first run of two that follow each other (else the first segment)
const plan = await page.evaluate(async () => {
  const ui = await import('/js/app/segments-ui.js');
  const { session } = window.bikefree;
  let list = null;
  for (let k = 0; k < 100 && !list; k++) { list = ui.segmentsOnRoute(session.route); if (!list) await new Promise((r) => setTimeout(r, 100)); }
  const segs = (list || []).map((x) => ({ id: x.def.id, name: x.def.name, kind: x.def.kind, fromM: x.fromM, toM: x.toM }));
  let i = segs.findIndex((s, j) => segs[j + 1] && segs[j + 1].fromM - s.toM < 80);
  if (i < 0) i = 0;
  return { segs, i };
});
if (!plan.segs.length) { console.log('no segments on the route'); process.exit(1); }
const a = plan.segs[plan.i], b = plan.segs[plan.i + 1] && plan.segs[plan.i + 1].fromM - a.toM < 80 ? plan.segs[plan.i + 1] : null;
console.log('segments:', plan.segs.map((s) => `${s.name} ${Math.round(s.fromM)}–${Math.round(s.toM)}`).join(', '));
console.log('riding:', a.name, b ? `→ ${b.name}` : '');

// put the rider 250 m before the first; ride at 30 m/s (demo); a 20 s stop half-way along the first
const SPEED = 30, STOP_S = 20;
await page.evaluate(({ at, speed }) => {
  const { session } = window.bikefree;
  session.routeOffset = session.distanceM + session.routeStart - at;
  session.demoSpeedMps = speed;
  window.__log = []; window.__toasts = []; window.__said = [];
  const el = document.getElementById('hKom'), say = document.getElementById('hKomSay');
  new MutationObserver(() => window.__said.push(say.textContent)).observe(say, { childList: true, characterData: true, subtree: true });
  const toastBox = document.getElementById('toasts') || document.body;
  new MutationObserver((ms) => { for (const m of ms) for (const n of m.addedNodes) if (n.nodeType === 1 && /toast/.test(n.className)) window.__toasts.push(n.textContent); }).observe(toastBox, { childList: true, subtree: true });
  setInterval(() => { window.__log.push({ pos: Math.round(session.routePos), cls: el.hidden ? 'hidden' : el.className.replace('glass kom-banner', '').trim(), text: el.hidden ? '' : el.textContent.replace(/\s+/g, ' ').trim() }); }, 250);
}, { at: a.fromM - 250, speed: SPEED });

const shots = {};
const shoot = async (name) => { const el = await page.$('#hKom'); if (el && await el.isVisible()) { await el.screenshot({ path: join(OUT, `${name}.png`) }); shots[name] = true; } };
const waitPos = (m) => page.waitForFunction((m) => window.bikefree.session.routePos >= m, m, { polling: 100 });
await waitPos(a.fromM - 60); await shoot('1-countdown');
await page.waitForFunction(() => /\bgo\b/.test(document.getElementById('hKom').className), null, { polling: 50 }); await shoot('2-go');
const mid = (a.fromM + a.toM) / 2;
await waitPos(mid); await shoot('3-live');
const t0 = await page.evaluate(() => window.bikefree.session.rideS);
await page.evaluate(() => { window.bikefree.session.demoSpeedMps = 0; });
await page.waitForFunction(({ t0, s }) => window.bikefree.session.rideS >= t0 + s, { t0, s: STOP_S }, { polling: 200 });
await page.evaluate((v) => { window.bikefree.session.demoSpeedMps = v; }, SPEED);
await waitPos(a.toM + 5); await page.waitForTimeout(300); await shoot('4-result');
if (b) { await waitPos(b.fromM + 60); await page.waitForTimeout(300); await shoot('5-next-with-result'); }
const endAt = (b || a).toM + 40;
await waitPos(endAt);
const out = await page.evaluate(() => ({ log: window.__log, toasts: window.__toasts, said: window.__said }));

// the checks
const fails = [];
const seq = out.log.filter((l) => l.pos >= a.fromM - 260 && l.pos <= a.fromM + 80);
const gap = seq.filter((l) => l.pos >= a.fromM - 120 && l.cls === 'hidden');
if (gap.length) fails.push(`banner blank near the start: ${gap.map((l) => l.pos).join(',')}`);
if (!seq.some((l) => /near/.test(l.cls))) fails.push('no countdown');
if (!seq.some((l) => /\bgo\b/.test(l.cls))) fails.push('no GO');
const res = out.log.find((l) => /done/.test(l.cls) && l.text.includes(a.name));
const timeOf = (t) => { const m = /(\d+):(\d+\.\d)/.exec(t); return m ? +m[1] * 60 + +m[2] : null; };
const expect = (a.toM - a.fromM) / SPEED + STOP_S;
const got = res ? timeOf(res.text) : null;
if (got == null || Math.abs(got - expect) > 3) fails.push(`${a.name} time ${got} s, expected ≈ ${expect.toFixed(1)} s (stop included)`);
if (b && !out.log.some((l) => /live/.test(l.cls) && l.text.includes(b.name) && l.text.includes(`✓ ${a.name}`))) fails.push(`the ${a.name} result not kept under ${b.name}'s banner`);
if (out.toasts.some((t) => /New PB/.test(t))) fails.push('a PB toast');
const said = out.said.filter(Boolean);
if (!said.some((s) => /started/.test(s)) || !said.some((s) => s.startsWith(a.name))) fails.push(`screen reader lines: ${JSON.stringify(said)}`);
if (said.length > 8) fails.push(`screen reader spoke ${said.length} times`);

// a junction way onto a segment names it (the free-ride prompt): over the network's junctions
const arms = await page.evaluate(async () => {
  const ui = await import('/js/app/segments-ui.js'), { optionsAt } = await import('/js/network.js');
  const net = window.bikefree.session.turnRide?.net;
  if (!net) return { net: false };
  ui.segmentOnArm(net.id, { e: [...net.edges.values()][0], dir: 1 }); await new Promise((r) => setTimeout(r, 1500));
  const hits = new Set();
  for (const e of net.edges.values()) for (const dir of [1, -1]) { const x = ui.segmentOnArm(net.id, { e, dir }); if (x) hits.add(x.def.name); }
  return { net: net.id, hits: [...hits] };
});
if (arms.net && !arms.hits.length) fails.push('no junction arm leads onto a segment');

// the summary: end the ride
await page.evaluate(() => { const { session } = window.bikefree; session.demoSpeedMps = 0; });
const summary = await page.evaluate(async () => { const { segmentSummaryHtml } = await import('/js/app/segments-ui.js'); const d = document.createElement('div'); d.innerHTML = segmentSummaryHtml(); return d.textContent.replace(/\s+/g, ' '); });
if (!summary.includes(a.name)) fails.push('summary without the segment');

console.log(JSON.stringify({ result: res?.text, expectS: +expect.toFixed(1), said, toasts: out.toasts, arms, summary: summary.slice(0, 300), shots: Object.keys(shots), errors }, null, 1));
if (errors.length) fails.push(`${errors.length} page errors`);
console.log(fails.length ? `FAILED\n- ${fails.join('\n- ')}` : 'OK');
await browser.close(); server.close();
process.exitCode = fails.length ? 1 : 0;
