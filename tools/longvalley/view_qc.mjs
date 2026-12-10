#!/usr/bin/env node
// Long Valley's view checks, in the page (Project doc claude/long-valley-plan.md §5) — the two that need a render:
//
//   revealFrame   each of the ride's reveals — the aqueduct from its approach, the lake out of the tunnel, the lake from
//                 the Wall's top looking back, the Pont du Ciel from the plateau, the lighthouse from the Corniche, the
//                 sea from the cliff road — is seen: from the rider's eye on the way to it, the landmark lies within the
//                 view cone ahead (offline, from the road's heading; "back" reveals are looked back at) and nothing
//                 drawn stands between the eye and it (a ray in the page, over the whole scene)
//   nightRead     at the night finish (the Montée du Phare, the ride's day at 1.0) the road ahead is readable: the
//                 road ahead in the headlight's reach (the band past the rider) at least NIGHT_MIN mean luminance (0–1)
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
  // (aims: [x, y, height] — an absolute height, or null for the ground there + up; the reveal is seen if any aim is clear)
  { name: 'aqueduct', eye: [3420, 3132], ahead: [3560, 3120], target: [4010, 3112], aims: [[3800, 3125, 23], [4010, 3125, 23], [4200, 3128, 23]] },   // (its parapets, just over the towpath's deck)
  { name: 'tunnel-lake', eye: [11125, 3605], ahead: [11400, 3760], cone: 70, target: [11470, 3380], aims: [[11300, 3500, 387], [11470, 3380, 387], [11650, 3420, 387]] },
  { name: 'wall-back', eye: [12100, 2565], ahead: [11990, 2565], target: [11470, 3380], cone: 70, aims: [[11400, 3300, 387], [11600, 3420, 387], [11250, 3450, 387]] },
  { name: 'pont-du-ciel', eye: [12330, 1680], ahead: [12420, 1450], target: [12645, 770], aims: [[12640, 900, 975], [12645, 770, 965], [12650, 640, 975]] },
  { name: 'lighthouse', eye: [260, -1180], ahead: [150, -1050], target: [-780, 0], up: 26 },
  { name: 'sea', eye: [1500, -2400], ahead: [1000, -1950], target: [700, -2500], up: 0, sea: true, cone: 55, aims: [[-600, -3600, 0.5], [-1200, -3000, 0.5], [200, -4200, 0.5]] },   // (the sea on the left: the chase camera's wide view holds it)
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
  const base = out.startsWith('/') ? '' : ROOT;   // ([10 Dec] an absolute --out as given)
  mkdirSync(base + out, { recursive: true });
  const findings = [];
  for (const r of REVEALS.filter((r) => !only.length || only.includes(r.name))) {
    const cone = coneCheck(r);
    if (cone > (r.cone || CONE_DEG)) findings.push({ check: 'revealFrame', severity: 'fail', name: r.name, note: `${cone.toFixed(0)}° off the way ahead (cone ${r.cone || CONE_DEG}°)` });
    const [ea, eo] = ll(...r.eye), [ta, to] = ll(...r.target);
    // (the eye as the chase camera has it, ~2.6 m over the road; the ray to the landmark over the whole scene — what
    //  it hits first, and how far short of the landmark that is)
    const aims = (r.aims || [[...r.target, null]]).map(([x, y, hh]) => { const [a, o] = ll(x, y); return [a, o, hh == null ? null : hh]; });
    const ev = `(() => { try { const e = w.proj.toLocal(${ea}, ${eo});
      const ey = (w._groundH(e.x, e.z) ?? 0) + 3.2;
      const ms = []; w.scene.traverse((m) => { if (m.isMesh && m.visible && !m.material?.transparent && !/rider|sky|cloud|beam|mist|water/i.test(m.name || '')) ms.push(m); });
      const res = ${JSON.stringify(aims)}.map(([la, lo, hh]) => { const t = w.proj.toLocal(la, lo);
        const ty = hh != null ? hh : ${r.sea ? 0.5 : `(w._groundH(t.x, t.z) ?? 0) + ${r.up || 0}`};
        const o = new T.Vector3(e.x, ey, e.z), d = new T.Vector3(t.x, ty, t.z).sub(o), L = d.length(); d.normalize();
        const rc = new T.Raycaster(o, d, 4, L * .9); let hit = null;
        for (const m of ms) { let h; try { h = rc.intersectObject(m, false)[0]; } catch { continue; } if (h && (!hit || h.distance < hit.distance)) hit = h; }
        return { L: Math.round(L), blocked: hit ? { at: Math.round(hit.distance), by: hit.object.name || hit.object.type } : null }; });
      return res.find((x) => !x.blocked) || res[0]; } catch (err) { return { error: String(err) }; } })()`;
    const log = shot(`${r.name}@${ea},${eo}@0#${ea},${eo},3.2,${ta},${to},${r.up ?? 2}`, 'ride:0.5', out, ev.replace(/\n\s*/g, ' '));
    const m = log.match(/eval: (.*)/);
    let res = null; try { res = JSON.parse(JSON.parse(m[1])); } catch { try { res = JSON.parse(m[1]); } catch { /* no eval */ } }
    if (!res) findings.push({ check: 'revealFrame', severity: 'fail', name: r.name, note: `no result: ${log.slice(-300)}` });
    else if (res.error) findings.push({ check: 'revealFrame', severity: 'fail', name: r.name, note: `page error: ${res.error}` });
    else if (res.blocked) findings.push({ check: 'revealFrame', severity: 'fail', name: r.name, note: `blocked ${res.blocked.at} m out of ${res.L} m by ${res.blocked.by}` });
    console.log(`${r.name}: ${cone.toFixed(0)}° off ahead · ${res ? res.error ? `error ${res.error}` : (res.blocked ? `blocked at ${res.blocked.at}/${res.L} m by ${res.blocked.by}` : `clear (${res.L} m)`) : 'no result'}`);
  }
  if (!only.length || only.includes('night')) {
    const [a, o] = ll(-600, -470);
    shot(`night@${a},${o},+@60`, 'ride:1', out, null);
    const png = decodePng(readFileSync(base + out + '/pgh-night.png'));
    const { width: W, height: H, channels: C, data } = png;
    let sum = 0, n = 0;
    // (the road ahead in the headlight's reach: the band past the rider, either side of the rider's own figure)
    for (let y = Math.floor(H * .52); y < Math.floor(H * .68); y++) for (let x = Math.floor(W * .36); x < Math.floor(W * .64); x++) {
      if (x > W * .46 && x < W * .54) continue;
      const k = (y * W + x) * C; sum += (0.2126 * data[k] + 0.7152 * data[k + 1] + 0.0722 * data[k + 2]) / 255; n++;
    }
    const lum = sum / n;
    if (lum < NIGHT_MIN) findings.push({ check: 'nightRead', severity: 'fail', name: 'night', note: `road ${lum.toFixed(3)} < ${NIGHT_MIN}` });
    console.log(`night: road luminance ${lum.toFixed(3)} (min ${NIGHT_MIN})`);
  }
  writeFileSync(base + out + '/view-qc.json', JSON.stringify(findings, null, 1));
  console.log(`Long Valley view checks: ${findings.length} fail`); for (const f of findings) console.log(`  ${f.check} ${f.name}: ${f.note}`);
  process.exit(findings.length ? 1 : 0);
}
