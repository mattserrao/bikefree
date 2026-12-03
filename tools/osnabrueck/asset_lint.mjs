#!/usr/bin/env node
// Osnabrück's Blender kits, checked (docs/osnabrueck/AGENTS.md rule 5): the Long Valley asset lint
// (tools/longvalley/asset_lint.mjs) generalised to any kit files — the same checks, Osnabrück's limits:
//   foot      its pivot on the ground: the lowest point within FOOT_M of 0 (or listed in OFF_GROUND with why)
//   scale     real size: taller than 0.15 m, no taller than MAX_H (St. Katharinen is 103 m), no wider than MAX_W (a stretch of town wall; the Felix Schoeller works, ~600 m end to end, is built as pieces up to 415 m wide)
//   lods      each LOD no heavier than the one before (lod1 ≤ lod0, lod2 ≤ lod1); every asset has both
//   budget    no asset over MAX_TRIS triangles at full detail; no kit file over MAX_MB
//   normals   unit normals (the packed bytes about 127 long)
//   names     the os_<area>_ prefix, and no asset name in two kits (they load into one namespace)
//
//   node tools/osnabrueck/asset_lint.mjs [models/osnabrueck/<area>.json …]   (default: every kit in models/osnabrueck)
import { readFileSync, readdirSync, statSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { basename } from 'node:path';

const ROOT = fileURLToPath(new URL('../../', import.meta.url));
export const FOOT_M = 1.5, MAX_H = 110, MAX_W = 450, MAX_TRIS = 60000, MAX_MB = 4;
export const OFF_GROUND = {};

const unpack = (b64, T) => { const b = Buffer.from(b64, 'base64'); return new T(b.buffer, b.byteOffset, b.byteLength / T.BYTES_PER_ELEMENT); };

export function lintKits(files) {
  const findings = [], stats = [], seen = new Map();
  const add = (kit, asset, check, note) => findings.push({ kit, asset, check, note });
  for (const path of files) {
    const f = basename(path), area = f.replace(/\.json$/, '');
    const mb = statSync(ROOT + path).size / 1e6;
    if (mb > MAX_MB) add(f, '*', 'budget', `${mb.toFixed(2)} MB > ${MAX_MB}`);
    const kit = JSON.parse(readFileSync(ROOT + path, 'utf8')), sc = kit.positionScale || 100;
    if (kit.format !== 'bikefree-scenery-1') add(f, '*', 'format', kit.format);
    const tris = {};
    for (const [name, a] of Object.entries(kit.assets)) {
      if (seen.has(name)) add(f, name, 'names', `also in ${seen.get(name)}: one would replace the other when loaded`); seen.set(name, f);
      if (!name.startsWith(`os_${area}_`)) add(f, name, 'names', `not prefixed os_${area}_`);
      const P = unpack(a.position, Int16Array), N = unpack(a.normal, Int8Array);
      tris[name] = P.length / 9;
      if (/-lod\d$/.test(name)) continue;
      let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity, z0 = Infinity, z1 = -Infinity;
      for (let i = 0; i < P.length; i += 3) { const x = P[i] / sc, y = P[i + 1] / sc, z = P[i + 2] / sc; x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); z0 = Math.min(z0, z); z1 = Math.max(z1, z); }
      let nl = 0; for (let i = 0; i < N.length; i += 3) nl += Math.hypot(N[i], N[i + 1], N[i + 2]); nl /= N.length / 3;
      const h = y1 - Math.min(0, y0), w = Math.max(x1 - x0, z1 - z0);
      stats.push({ kit: f, asset: name, tris: tris[name], h: +h.toFixed(1), w: +w.toFixed(1), foot: +y0.toFixed(2) });
      if (!OFF_GROUND[name] && Math.abs(y0) > FOOT_M) add(f, name, 'foot', `lowest point ${y0.toFixed(2)} m (pivot not on the ground)`);
      if (h < 0.15 || h > MAX_H || w > MAX_W) add(f, name, 'scale', `${h.toFixed(1)} m tall, ${w.toFixed(1)} m wide`);
      if (tris[name] > MAX_TRIS) add(f, name, 'budget', `${tris[name]} triangles > ${MAX_TRIS}`);
      if (nl < 100 || nl > 135) add(f, name, 'normals', `mean packed normal length ${nl.toFixed(0)} (≈127 expected)`);
      for (const k of [1, 2]) if (!kit.assets[`${name}-lod${k}`]) add(f, name, 'lods', `no ${name}-lod${k}`);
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
  let files = process.argv.slice(2);
  if (!files.length) files = existsSync(ROOT + 'models/osnabrueck') ? readdirSync(ROOT + 'models/osnabrueck').filter((f) => f.endsWith('.json')).map((f) => `models/osnabrueck/${f}`) : [];
  const { findings, stats } = lintKits(files);
  for (const s of stats) console.log(`  ${s.kit.padEnd(14)} ${s.asset.padEnd(26)} ${String(s.tris).padStart(6)} tris  ${String(s.h).padStart(6)} m tall  ${String(s.w).padStart(6)} m wide  foot ${s.foot}`);
  console.log(`assetLint: ${findings.length} findings`); for (const f of findings) console.log(`  ${f.check} ${f.kit} ${f.asset}: ${f.note}`);
  process.exit(findings.length ? 1 : 0);
}
