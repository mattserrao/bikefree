#!/usr/bin/env node
// [mobile quality, 21 Dec 2026] The ride screen's panels on phones, without the 3D world: the app's page with its ride screen
// shown and filled for the busiest moments (a stage race on a climb with drafting and the demo; its panel open; a workout; a
// junction with a pacer and a ghost; the minimap), at 360, 393 and 430 px and on its side. Exits 1 when two panels overlap, one
// leaves the screen, a segment's tag is cut, a button is under 40 px, or the top panels reach past 34 % of an upright screen
// (the open race panel, asked for by a tap, may). Shots of 393 px: tools/.cache/phone-hud/.
//   node tools/phone_hud_check.mjs [--bg still.png]
import { mkdirSync, readFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { serve, findChrome } from './lib/harness.mjs';
const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..'), OUT = join(ROOT, 'tools/.cache/phone-hud'); mkdirSync(OUT, { recursive: true });
const bgAt = process.argv.indexOf('--bg'), bg = bgAt > 0 ? `data:image/png;base64,${readFileSync(process.argv[bgAt + 1]).toString('base64')}` : null;
const { server } = await serve(ROOT);
const { chromium } = await import('playwright-core');
const browser = await chromium.launch({ executablePath: findChrome() });
const SIZES = [[360, 640], [393, 793], [430, 860], [852, 393]], STATES = ['race', 'race-open', 'workout', 'junction', 'map', 'soon'], fails = [];

const fill = ([state, bg]) => {
  if (window.bikefree?.session) window.bikefree.session.dispatchEvent = () => true;   // (the app's ticks: they'd write their own numbers back)
  const $ = (i) => document.getElementById(i), t = (i, v) => { $(i).textContent = v; $(i).hidden = false; };
  for (const e of document.body.children) if (e.id !== 'rideScreen') e.style.display = 'none';
  const R = $('rideScreen'); R.hidden = false; $('loadScreen').hidden = true; $('pauseOverlay').hidden = true;
  $('worldView').innerHTML = bg ? `<img src="${bg}" style="width:100%;height:100%;object-fit:cover;display:block">` : '';
  for (const i of ['hDemo', 'hAlert', 'hPacer', 'hDraft', 'hVeloCall', 'hGhost', 'hState', 'hTurn', 'hKom', 'hRace', 'emoteMenu', 'hMap', 'hFps', 'hRow2Box']) $(i).hidden = true;
  $('hTitle').classList.remove('show'); $('hPowerSub').hidden = true; scrollTo(0, 0);
  t('hTime', '1:12:16'); t('hDist', '24.07'); t('hSpeed', '15.0'); t('hCad', '102'); t('hPower', '1024'); t('hHr', '182'); t('hGear', '12'); t('hZone', 'Z6');
  t('hGrade', '−10.3%'); t('hGradeLabel', 'grade'); t('hRow1', '+4.7%'); t('hRow1L', 'next ½ mi'); t('hRow3', '12.1 mi'); t('hRow3L', 'to the finish'); $('hRow1Box').hidden = $('hRow3Box').hidden = false;
  const race = (open) => { const b = $('hRace'); b.hidden = false; b.classList.toggle('open', !!open);
    b.innerHTML = '<div class="rc-mini"><b>28<i>/30</i></b><span>▲ 0.2 s</span><span>▼ 0.1 s</span><span>leader +1.4 s</span><em></em></div><div class="rc-note">Tour of the Gods · stage 1 of 4 · 2 climbs, a sprint</div><div class="rc-pos"><b>28 / 30</b><small>12.1 mi to go</small></div><div class="rc-gaps"><small>ahead</small><b>−0.2 s</b><small>behind</small><b>+0.1 s</b><small>leader</small><b>+1.4 s</b></div><ol>'
      + ['1 Matteo Bianchi leader', '2 Jonas Keller +0.2 s', '3 Lukas Weber +0.4 s', '27 Tom Archer +1.2 s', '28 You +1.4 s', '29 Ivan Petrov +1.5 s'].map((x) => { const [p, a, b2, ...g] = x.split(' '); return `<li class="${a === 'You' ? 'me' : ''}"><span>${p}</span><i style="background:#4af"></i><span>${a} ${a === 'You' ? '' : b2}</span><span>${a === 'You' ? '+1.4 s' : g.join(' ')}</span></li>`; }).join('') + '</ol>'; };
  const kom = (html, cls = 'live') => { $('hKom').hidden = false; $('hKom').className = `glass kom-banner ${cls}`; $('hKom').innerHTML = html; };
  const climb = '<div class="kom-head"><span class="kom-kind climb">KOM</span><span class="kom-name">Mirador de los Farallones de Cali · 7.2 %</span></div><div class="kom-line"><b>12:15</b><small class="behind">+0:12.4 vs best</small><small>2.1 mi to go</small></div><div class="kom-bar"><i style="width:36%"></i></div>';
  $('hDemo').hidden = false; t('hDemoLabel', 'Demo · 15 mph'); $('hFps').hidden = false; $('hFps').textContent = '30 fps · 0.62M triangles';
  if (state === 'race' || state === 'race-open') { race(state === 'race-open'); kom(climb); $('hDraft').hidden = false; $('hDraftV').textContent = '−38 %'; }
  if (state === 'workout') { t('hGrade', '19:42'); t('hGradeLabel', 'Threshold over-unders · left'); t('hRow1', '245 W'); t('hRow1L', 'next · 4:00'); t('hRow2', '48:10'); t('hRow2L', 'workout left'); $('hRow2Box').hidden = false; t('hRow3', '102%'); t('hRow3L', 'intensity'); $('hPowerSub').hidden = false; $('hPowerSub').textContent = 'target 230 W'; t('hTitle', 'Over-unders 4 × 9 · Tour des Brumes'); $('hTitle').classList.add('show'); kom(climb); }
  if (state === 'junction') { $('hTurn').hidden = false; $('hTurn').innerHTML = '<div class="turn-head"><b>Place du Marché</b><span>in 350 ft</span></div><div class="turn-opts"><div class="turn-opt"><i>←</i><b>Left</b></div><div class="turn-opt on"><i>↑</i><b>Straight</b></div><div class="turn-opt"><i>→</i><b>Right</b></div></div>'; kom(climb); $('hPacer').hidden = false; t('hPacerT', 'Pacer 180 W · 12 s ahead'); $('hGhost').hidden = false; t('hGhostL', 'Ghost'); t('hGhostV', '+0:12'); $('hAlert').hidden = false; t('hAlert', 'Trainer reconnecting…'); }
  if (state === 'map') { $('hMap').hidden = false; t('hState', 'Paused — pedal to resume'); }
  if (state === 'soon') { kom('<div class="kom-head"><span class="kom-kind climb">KOM</span><span class="kom-name">The Caldera Wall</span></div><div class="kom-count">250 ft</div><div class="kom-line"><small>to the start</small><small>best 12:03</small></div>', 'soon near'); race(); }
  const c = $('hudProfile'), W = c.clientWidth, H = c.clientHeight, x = c.getContext('2d'), p = W <= 600 ? 12 : 0; c.width = W * 3; c.height = H * 3; x.scale(3, 3);
  x.fillStyle = 'rgba(201,216,74,.7)'; x.beginPath(); x.moveTo(p, H); for (let i = p; i <= W - p; i += 3) { const u = (i - p) / (W - 2 * p); x.lineTo(i, H - 6 - (H - 14) * (Math.exp(-((u - .21) ** 2) / .016) + .8 * Math.exp(-((u - .58) ** 2) / .03))); } x.lineTo(W - p, H); x.fill();
  x.fillStyle = '#fff'; x.beginPath(); x.arc(p, H - 8, 4, 0, 7); x.fill();
};
const measure = () => new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(() => {
  const S = ['.hud-tl', '.hud-tr', '#hDemo', '#hAlert', '#hPacer', '#hDraft', '#hGhost', '#hState', '#hTitle', '#hTurn', '#hKom', '#hRace', '.hud-buttons', '.strip', '#hudProfile', '#hudRows', '#hMap', '#hFps'];
  const up = document.querySelector('.hud').classList.contains('upright');
  const shown = S.map((s) => [s, document.querySelector(s)]).filter(([s, e]) => e && e.getClientRects().length && getComputedStyle(e).opacity > 0 && !(s === '#hudRows' && !up)).map(([s, e]) => { const b = e.getBoundingClientRect(); return { s, x: b.left, y: b.top, r: b.right, b: b.bottom }; }).filter((b) => b.r - b.x > 1);
  const bad = [];
  for (let i = 0; i < shown.length; i++) for (let j = i + 1; j < shown.length; j++) { const a = shown[i], c = shown[j], w = Math.min(a.r, c.r) - Math.max(a.x, c.x), h = Math.min(a.b, c.b) - Math.max(a.y, c.y); if (w > 1.5 && h > 1.5) bad.push(`${a.s} over ${c.s} (${Math.round(w)} × ${Math.round(h)} px)`); }
  for (const b of shown) if (b.x < -1 || b.r > innerWidth + 1 || b.y < -1 || b.b > innerHeight + 1) bad.push(`${b.s} leaves the screen (${[b.x, b.y, b.r, b.b].map(Math.round)})`);
  for (const k of document.querySelectorAll('#hKom .kom-kind')) if (k.getClientRects().length) { const a = k.getBoundingClientRect(), b = k.parentElement.getBoundingClientRect(); if (a.left < b.left - 1 || a.right > b.right + 1) bad.push('the segment\'s tag is cut'); }
  for (const e of document.querySelectorAll('.hud-tl b, .hud-tl small, #hudRows b, .rc-mini b')) if (e.getClientRects().length && e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).display !== 'inline' && getComputedStyle(e).textOverflow !== 'ellipsis') bad.push(`"${e.textContent}" is cut`);
  if (up) for (const e of document.querySelectorAll('.hud-buttons button')) if (e.getBoundingClientRect().width < 40) bad.push(`${e.id}: under 40 px`);
  const top = Math.max(0, ...shown.filter((b) => b.y < innerHeight / 2 && b.b < innerHeight * .8 && !['#hMap', '.hud-buttons'].includes(b.s)).map((b) => b.b)) / innerHeight;
  done({ bad, top: Math.round(top * 100), up });
})));
for (const [w, h] of SIZES) {
  const ctx = await browser.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 3, isMobile: true, hasTouch: true, colorScheme: 'dark', serviceWorkers: 'block' });
  const page = await ctx.newPage();
  await page.goto(`http://127.0.0.1:${server.address().port}/index.html`, { waitUntil: 'load' }); await page.waitForTimeout(1500);
  await page.evaluate(fill, ['race', bg]); await page.waitForTimeout(800);   // (the ride screen slides in once)
  for (const s of STATES) {
    await page.evaluate(fill, [s, bg]); await page.waitForTimeout(150);
    const m = await page.evaluate(measure);
    if (m.up && s !== 'race-open' && m.top > (h < 700 ? 38 : 34)) m.bad.push(`the top panels reach ${m.top} % down`);
    console.log(`${m.bad.length ? 'FAIL' : 'ok  '} ${w} × ${h} ${s.padEnd(10)} top panels end ${m.top} % down${m.bad.length ? `\n       ${m.bad.join('\n       ')}` : ''}`);
    for (const b of m.bad) fails.push(`${w}px ${s}: ${b}`);
    if (w === 393 || w === 852) await page.screenshot({ path: join(OUT, `${w}-${s}.png`) });
  }
  await ctx.close();
}
await browser.close(); server.close();
process.exitCode = fails.length ? 1 : 0;
