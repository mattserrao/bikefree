// The Hour record's sound in the real app, through its test bench: records what comes out at the start, the middle, a tunnel and the last minute.
// node tools/velodrome/sound_check.mjs <out folder>   → <n>.webm, and what was asked for when [hour sound, 30 Dec 2026]
import fs from 'node:fs'; import path from 'node:path'; import { serve, launchChrome } from '../lib/harness.mjs';
const out = process.argv[2] || 'out/hour-sound'; fs.mkdirSync(out, { recursive: true });
const { server } = await serve(process.cwd()), b = await launchChrome({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--no-sandbox', '--autoplay-policy=no-user-gesture-required'] });
const p = await (await b.newContext({ viewport: { width: 640, height: 400 }, serviceWorkers: 'block' })).newPage(); p.setDefaultTimeout(240000); let bad = 0;
p.on('pageerror', (e) => { bad++; console.log('[page]', (e.stack || e.message).slice(0, 500)); }); p.on('console', (m) => { if (m.type() === 'error' && !/404|ERR_/.test(m.text())) { bad++; console.log('[error]', m.text().slice(0, 400)); } });
await p.goto(`http://127.0.0.1:${server.address().port}/index.html?bench=hour`); await p.waitForSelector('#hourBench');
await p.evaluate(async () => { window.HS = (await import('./js/app/hall-sound-ui.js')).hallSound; });
if (process.env.OFF) await p.evaluate(async (k) => { const { settings } = await import('./js/app/core.js'); for (const x of k.split(',')) settings[x] = false; }, process.env.OFF);
await p.selectOption('#hourBench select', process.env.BEST || '1'); await p.click('#hourBench [data-go]');
await p.waitForFunction(() => window.HS.run?.ready || window.bikefree.session.rideS > 3, null, { polling: 200 });
await p.evaluate(() => {
  const r = window.HS.run; window.T = []; if (!r) return; const m = r.mix, c = m.ctx, say = (k) => window.T.push(`${(window.bikefree.session.rideS || 0).toFixed(1)} ${k}`);
  for (const f of ['play', 'setZone', 'setHeat']) { const o = m[f].bind(m); m[f] = (...a) => { if (f === 'play') { if (a[0]) say(a[0]); } else if (f === 'setHeat') say(`heat ${a[0].toFixed(2)}`); else if (a[0] !== m.zone) say(`[${a[0].id}]`); return o(...a); }; }
  const d = c.createMediaStreamDestination(); m.end.connect(d); window.REC = d.stream;   // (the browser's own recorder: a page busy drawing doesn't break it up)
});
async function record(name, s) {
  await p.evaluate(() => { window.T.length = 0; window.CH = []; const r = window.R = window.REC && new MediaRecorder(window.REC, { audioBitsPerSecond: 160000 }); if (r) { r.ondataavailable = (e) => window.CH.push(e.data); r.start(); } }); await p.waitForTimeout(s * 1000);
  const { d, log } = await p.evaluate(async () => { const r = window.R; if (r) { await new Promise((ok) => { r.onstop = ok; r.stop(); }); } const u = new Uint8Array(await new Blob(window.CH).arrayBuffer()); let s = ''; for (let i = 0; i < u.length; i += 8192) s += String.fromCharCode(...u.subarray(i, i + 8192)); return { d: btoa(s), log: window.T.join(' · ') }; });
  fs.writeFileSync(path.join(out, `${name}.webm`), Buffer.from(d, 'base64')); console.log(name, '|', log);
}
await p.waitForFunction(() => window.bikefree.session.clockRuns, null, { polling: 100 }); await record('1-go', 25);
for (const [n, t, s] of [['2-middle', 1795, 40], ['3-last-minute', 3535, 80]]) { await p.click(`#hourBench [data-t="${t}"]`); await record(n, s); }
console.log('still running after the end:', await p.evaluate(() => !!window.HS.run)); await b.close(); server.close(); process.exit(bad ? 2 : 0);
