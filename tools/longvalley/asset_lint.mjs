#!/usr/bin/env node
// Long Valley's Blender kits, checked (Project doc claude/long-valley-plan.md §5 assetLint) — offline, in `npm test`:
// every asset in models/longvalley/*.json
//   foot      its pivot on the ground: the lowest point within FOOT_M of 0 (pieces hung or set into the ground are listed
//             in OFF_GROUND with why)
//   scale     real size: taller than 0.15 m and no taller than MAX_H, no wider than MAX_W (a 1.8 m person is the yardstick:
//             a door, a boat, a lighthouse are each checked against their own range in RANGE)
//   lods      each LOD no heavier than the one before (lod1 ≤ lod0, lod2 ≤ lod1)
//   budget    no asset over MAX_TRIS triangles at full detail; no kit file over MAX_MB
//   normals   unit normals (the packed bytes about 127 long)
//   names     no asset name in two kits (they load into one namespace)
//
//   node tools/longvalley/asset_lint.mjs
//   node tools/longvalley/asset_lint.mjs models/osnabrueck/ends.json …   (any kits: a route scene's, docs/osnabrueck/AGENTS.md)
import { readFileSync, readdirSync, statSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const ROOT = fileURLToPath(new URL('../../', import.meta.url));
export const FOOT_M = 1.5, MAX_H = 80, MAX_W = 120, MAX_TRIS = 60000, MAX_MB = 2;
// assets whose foot is meant off zero (their builders place them by another point)
export const OFF_GROUND = {
  lv_lighthouse: 'its terrace footing goes 9 m into the headland slope',
  lv_stack1: 'sea stacks stand in 10 m of water', lv_stack2: 'sea stacks stand in 10 m of water', lv_stack3: 'sea stacks stand in 10 m of water',
  lv_portal: "a Sky Bridge tower's piers run 8 m down the fin", lv_anchor: 'a cable anchorage, sunk into the rock', lv_fort: "the ruin's footing follows the knoll down 4 m",
  lv_liftbridge: 'its abutments stand in the canal basin', lv_jetty: 'its piles stand in the lake', lv_boathouse: 'half in the water, on piles',
  lv_cwindmill_sails: "the sails are centred on their hub (set at the tower's axle, Blender (0, -3, 11)), not on the ground",
  lv_cpontoon: 'its posts stand in the water: the deck at z 0.6, the posts down to -1.5',
  lv_lferry: 'placed by its waterline (z 0): the hull draws 1.6 m below it',   // (tools/blender/longvalley/life.py)
  ow_windmill_wheel: "Out West's windmill wheel is centred on its hub (set on the tower's head, Blender (0, -0.95, 10.4))",   // (tools/blender/outwest/country.py)
};
// real-size ranges (m) by name: [min height, max height]
export const RANGE = { lv_lighthouse: [20, 45], lv_boat: [1.5, 12], lv_gate: [2, 9], lv_sign: [1, 6], lv_pine: [3, 25], lv_stall: [2, 5],
  kb_os_altstadt_marien: [70, 90] };   // (Kerbrume's borrowed Marienkirche: Osnabrück's, its tower ~80 m — tools/longvalley/slice_kerbrume.py)

const unpack = (b64, T) => { const b = Buffer.from(b64, 'base64'); return new T(b.buffer, b.byteOffset, b.byteLength / T.BYTES_PER_ELEMENT); };

export function lintKits(files = null) {
  const dir = ROOT + 'models/longvalley/', findings = [], stats = [];
  const list = files ? files.map((p) => ROOT + p) : readdirSync(dir).filter((f) => f.endsWith('.json')).map((f) => dir + f);
  const add = (kit, asset, check, note) => findings.push({ kit, asset, check, note });
  const seen = new Map();   // (one namespace: js/world/toolbox/city/kit-loader.js loads every kit into one map)
  for (const path of list) {
    const f = path.split('/').pop(), mb = statSync(path).size / 1e6;
    if (mb > MAX_MB) add(f, '*', 'budget', `${mb.toFixed(2)} MB > ${MAX_MB}`);
    const kit = JSON.parse(readFileSync(path, 'utf8')), sc = kit.positionScale || 100;
    if (kit.format === 'bikefree-pillars-1') {   // [pass 2] indexed archetypes with LODs: js/world/toolbox/landmarks/longvalley/pillar-kit.js
      for (const [name, a] of Object.entries(kit.assets)) {
        if (seen.has(name)) add(f, name, 'names', `also in ${seen.get(name)}: one would replace the other when loaded`); seen.set(name, f);
        const ls = a.lods || [];
        if (ls.length !== 3) add(f, name, 'lods', `${ls.length} LODs (3 expected)`);
        ls.forEach((L, i) => {
          if (i && L.tris >= ls[i - 1].tris) add(f, name, 'lods', `lod${i} ${L.tris} triangles >= lod${i - 1}'s ${ls[i - 1].tris}`);
          const P = unpack(L.position, Int16Array), N = unpack(L.normal, Int8Array); let y0 = Infinity, y1 = -Infinity;
          for (let k = 1; k < P.length; k += 3) { y0 = Math.min(y0, P[k] / sc); y1 = Math.max(y1, P[k] / sc); }
          let nl = 0; for (let k = 0; k < N.length; k += 3) nl += Math.hypot(N[k], N[k + 1], N[k + 2]); nl /= N.length / 3;
          if (i === 0) {
            stats.push({ kit: f, asset: name, tris: L.tris, h: +(y1 - Math.min(0, y0)).toFixed(1), w: +(a.r * 2).toFixed(1), foot: +y0.toFixed(2) });
            if (L.tris > MAX_TRIS) add(f, name, 'budget', `${L.tris} triangles > ${MAX_TRIS}`);
            if (Math.abs(P.length / 3 - L.tris) > 0 && P.length / 3 > L.tris * 3) add(f, name, 'budget', 'more vertices than 3 x triangles: not indexed');
          }
          if (Math.abs(y1 - a.h) > a.h * .12) add(f, name, 'scale', `lod${i} is ${y1.toFixed(0)} m tall, the archetype says ${a.h}`);
          if (nl < 100 || nl > 135) add(f, name, 'normals', `lod${i}: mean packed normal length ${nl.toFixed(0)} (≈127 expected)`);
        });
      }
      continue;
    }
    const tris = {};
    for (const [name, a] of Object.entries(kit.assets)) {
      if (seen.has(name)) add(f, name, 'names', `also in ${seen.get(name)}: one would replace the other when loaded`); seen.set(name, f);
      const P = unpack(a.position, Int16Array), N = unpack(a.normal, Int8Array);
      tris[name] = P.length / 9;
      if (/-lod\d$/.test(name)) continue;
      let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity, z0 = Infinity, z1 = -Infinity;
      for (let i = 0; i < P.length; i += 3) { const x = P[i] / sc, y = P[i + 1] / sc, z = P[i + 2] / sc; x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); z0 = Math.min(z0, z); z1 = Math.max(z1, z); }
      let nl = 0; for (let i = 0; i < N.length; i += 3) nl += Math.hypot(N[i], N[i + 1], N[i + 2]); nl /= N.length / 3;
      const h = y1 - Math.min(0, y0), w = Math.max(x1 - x0, z1 - z0);
      stats.push({ kit: f, asset: name, tris: tris[name], h: +h.toFixed(1), w: +w.toFixed(1), foot: +y0.toFixed(2) });
      if (!OFF_GROUND[name] && Math.abs(y0) > FOOT_M) add(f, name, 'foot', `lowest point ${y0.toFixed(2)} m (pivot not on the ground)`);
      const rk = Object.keys(RANGE).find((k) => name.startsWith(k));
      if (rk && (h < RANGE[rk][0] || h > RANGE[rk][1])) add(f, name, 'scale', `${h.toFixed(1)} m tall, outside ${RANGE[rk][0]}–${RANGE[rk][1]} m for ${rk}`);
      else if (h < 0.15 || (!rk && h > MAX_H) || w > MAX_W) add(f, name, 'scale', `${h.toFixed(1)} m tall, ${w.toFixed(1)} m wide`);
      if (tris[name] > MAX_TRIS) add(f, name, 'budget', `${tris[name]} triangles > ${MAX_TRIS}`);
      if (nl < 100 || nl > 135) add(f, name, 'normals', `mean packed normal length ${nl.toFixed(0)} (≈127 expected)`);
    }
    for (const name of Object.keys(tris)) {
      const m = name.match(/^(.*)-lod(\d)$/); if (!m) continue;
      const prev = +m[2] === 1 ? m[1] : `${m[1]}-lod${+m[2] - 1}`;
      if (tris[prev] != null && tris[name] > tris[prev]) add(f, name, 'lods', `${tris[name]} triangles > ${prev}'s ${tris[prev]}`);
    }
  }
  return { findings, stats };
}

if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) {
  const { findings, stats } = lintKits(process.argv.length > 2 ? process.argv.slice(2) : null);
  for (const s of stats) console.log(`  ${s.kit.padEnd(11)} ${s.asset.padEnd(26)} ${String(s.tris).padStart(6)} tris  ${String(s.h).padStart(6)} m tall  ${String(s.w).padStart(6)} m wide  foot ${s.foot}`);
  console.log(`assetLint: ${findings.length} findings`); for (const f of findings) console.log(`  ${f.check} ${f.kit} ${f.asset}: ${f.note}`);
  process.exit(findings.length ? 1 : 0);
}
