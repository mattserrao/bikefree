#!/usr/bin/env node
// Long Valley's view checks, in the page (Project doc claude/long-valley-plan.md §5) — the two that need a render:
//
//   revealFrame   each of the ride's reveals — the aqueduct from its approach, the lake out of the tunnel, the lake from
//                 the Wall's top looking back, the Pont du Ciel from the plateau, the lighthouse from the Corniche, the
//                 sea from the cliff road — is seen: from the rider's eye on the way to it, the landmark lies within the
//                 view cone ahead (offline, from the road's heading; "back" reveals are looked back at) and nothing
//                 drawn stands between the eye and it (a ray in the page, over the whole scene)
//   nightRead     at the night finish (the Montée du Phare, the ride's day at 1.0) the road ahead is readable: the
//                 road patch in the frame's lower middle at least NIGHT_MIN mean luminance (0–1)
//
//   node tools/longvalley/view_qc.mjs [name …] [--out tools/.cache/qc/longvalley/views]   (one render each, ~2 min)
import { spawnSync } from 'node:child_process';
import { readFileSync, mkdirSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { decodePng } from '../lib/png.mjs';

const ROOT = fileURLToPath(new URL('../../', import.meta.url));
const O = { lat: 44.30, lon: -3.50 }, KY = 110540, KX = 111320 * Math.cos(44.30 * Math.PI / 180);
const ll = (x, y) => [+(O.lat + y / KY).toFixed(7), +(O.lon + x / KX).toFixed(7)];
export const NIGHT_MIN = 0.1;
export const CONE_DEG = 38;

// the reveals: the eye (on the road, x/y local m, heading of travel as a second road point), the landmark (and how
// high over its ground to aim), whether it's looked back at
export const REVEALS = [
  { name: 'aqueduct', eye: [3420, 3132], ahead: [3560, 3120], target: [4010, 3112], up: 12 },
  { name: 'tunnel-lake', eye: [10960, 3800], ahead: [11120, 3600], target: [11470, 3380], up: 2 },
  { name: 'wall-back', eye: [12230, 1890], ahead: [12420, 1450], target: [11470, 3380], up: 2, back: true },
  { name: 'pont-du-ciel', eye: [12330, 1680], ahead: [12420, 1450], target: [12645, 770], up: 28 },
  { name: 'lighthouse', eye: [260, -1180], ahead: [150, -1050], target: [-780, 0], up: 26 },
  { name: 'sea', eye: [1500, -2400], ahead: [1000, -1950], target: [700, -2500], up: 0, sea: true, cone: 55 },   // (the sea on the left: the chase camera's wide view holds it)
];

export function coneCheck(r) {
  const hx = r.ahead[0] - r.eye[0], hy = r.ahead[1] - r.eye[1], tx = r.target[0] - r.eye[0], ty = r.target[1] - r.eye[1];
  let a = Math.abs(Math.atan2(hx * ty - hy * tx, hx * tx + hy * ty)) * 180 / Math.PI;
  if (r.back) a = 180 - a;
  return a;
}

function shot(spec, time, out, evalJs) {
  const args = ['tools/snap_pgh.mjs', '--software', '--graph', 'routes/cities/longvalley.json', '--time', time, '--out', out, spec, ...(evalJs ? ['--eval', evalJs] : [])];
  const p = spawnSync('node', args, { cwd: ROOT, encoding: 'utf8', env: { ...process.env, SNAP_WAIT: process.env.SNAP_WAIT || '480000' }, timeout: 900000 });
  return p.stdout + p.stderr;
}

if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) {
  const args = process.argv.slice(2), outI = args.indexOf('--out');
  const out = outI >= 0 ? args[outI + 1] : 'tools/.cache/qc/longvalley/views';
  const only = args.filter((a, i) => !a.startsWith('--') && (outI < 0 || i !== outI + 1));
  mkdirSync(ROOT + out, { recursive: true });
  const findings = [];
  for (const r of REVEALS.filter((r) => !only.length || only.includes(r.name))) {
    const cone = coneCheck(r);
    if (cone > (r.cone || CONE_DEG)) findings.push({ check: 'revealFrame', severity: 'fail', name: r.name, note: `${cone.toFixed(0)}° off the way ahead (cone ${r.cone || CONE_DEG}°)` });
    const [ea, eo] = ll(...r.eye), [ta, to] = ll(...r.target);
    // (the eye as the chase camera has it, ~2.6 m over the road; the ray to the landmark over the whole scene — what
    //  it hits first, and how far short of the landmark that is)
    const ev = `(() => { const e = w.proj.toLocal(${ea}, ${eo}), t = w.proj.toLocal(${ta}, ${to});
      const ey = w._groundH(e.x, e.z) + 2.6, ty = ${r.sea ? 0.5 : `w._groundH(t.x, t.z) + ${r.up}`};
      const o = new T.Vector3(e.x, ey, e.z), d = new T.Vector3(t.x, ty, t.z).sub(o), L = d.length(); d.normalize();
      const rc = new T.Raycaster(o, d, 0.5, L); const ms = []; w.scene.traverse((m) => { if (m.isMesh && m.visible && !/rider|sky|cloud|beam|mist/i.test(m.name || '')) ms.push(m); });
      const hit = rc.intersectObjects(ms, false).find((h) => h.distance < L - ${r.sea ? 40 : 45});
      return { L: Math.round(L), blocked: hit ? { at: Math.round(hit.distance), by: hit.object.name || hit.object.type } : null }; })()`;
    const log = shot(`${r.name}@${ea},${eo}@0#${ea},${eo},2.6,${ta},${to},${r.up}`, 'ride:0.5', out, ev.replace(/\n\s*/g, ' '));
    const m = log.match(/eval: (.*)/);
    let res = null; try { res = JSON.parse(JSON.parse(m[1])); } catch { try { res = JSON.parse(m[1]); } catch { /* no eval */ } }
    if (!res) findings.push({ check: 'revealFrame', severity: 'fail', name: r.name, note: `no result: ${log.slice(-300)}` });
    else if (res.blocked) findings.push({ check: 'revealFrame', severity: 'fail', name: r.name, note: `blocked ${res.blocked.at} m out of ${res.L} m by ${res.blocked.by}` });
    console.log(`${r.name}: ${cone.toFixed(0)}° off ahead · ${res ? (res.blocked ? `blocked at ${res.blocked.at}/${res.L} m by ${res.blocked.by}` : `clear (${res.L} m)`) : 'no result'}`);
  }
  if (!only.length || only.includes('night')) {
    const [a, o] = ll(-600, -470);
    shot(`night@${a},${o},+@60`, 'ride:1', out, null);
    const png = decodePng(readFileSync(ROOT + out + '/pgh-night.png'));
    const { width: W, height: H, channels: C, data } = png;
    let sum = 0, n = 0;
    for (let y = Math.floor(H * .72); y < Math.floor(H * .95); y++) for (let x = Math.floor(W * .4); x < Math.floor(W * .6); x++) {
      const k = (y * W + x) * C; sum += (0.2126 * data[k] + 0.7152 * data[k + 1] + 0.0722 * data[k + 2]) / 255; n++;
    }
    const lum = sum / n;
    if (lum < NIGHT_MIN) findings.push({ check: 'nightRead', severity: 'fail', name: 'night', note: `road ${lum.toFixed(3)} < ${NIGHT_MIN}` });
    console.log(`night: road luminance ${lum.toFixed(3)} (min ${NIGHT_MIN})`);
  }
  writeFileSync(ROOT + out + '/view-qc.json', JSON.stringify(findings, null, 1));
  console.log(`Long Valley view checks: ${findings.length} fail`); for (const f of findings) console.log(`  ${f.check} ${f.name}: ${f.note}`);
  process.exit(findings.length ? 1 : 0);
}
