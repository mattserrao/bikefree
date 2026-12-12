#!/usr/bin/env node
// [cdb polish, 11 Dec] Côte des Brumes' junctions by place, not by road: the turn prompt read "Route de Braise (est) &
// Route de Braise (sud)" (review claude/cote-des-brumes-polish-review-2026-12-11.md, item 49). Each junction of
// routes/cities/longvalley.json takes the name of the nearest place in tools/city/longvalley.json "junctionPlaces"
// ([lat, lon, name], within 80 m); a junction with none keeps the graph builder's "A & B". The map's labels, its
// attribution and its provenance's sources are set from the same config ("mapLabels", "attribution", "sources": the
// map is fictional — no OSM or USGS data in it).
// Idempotent; a build step (tools/city/longvalley.json buildSteps) after mole_spur.mjs.
//   node tools/longvalley/place_names.mjs [--check]
import { splice } from './json_splice.mjs';
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const ROOT = fileURLToPath(new URL('../../', import.meta.url)), FILE = ROOT + 'routes/cities/longvalley.json';
const cfg = JSON.parse(readFileSync(ROOT + 'tools/city/longvalley.json', 'utf8'));
const text = readFileSync(FILE, 'utf8'), json = JSON.parse(text);
const KY = 110540, KX = 111320 * Math.cos(44.3 * Math.PI / 180);
const places = cfg.junctionPlaces || [];
let named = 0, missing = [];
const nodes = json.nodes.map((n) => {
  let best = null, bd = 80;
  for (const [la, lo, name] of places) { const d = Math.hypot((la - n.lat) * KY, (lo - n.lon) * KX); if (d < bd) { bd = d; best = name; } }
  if (!best) { missing.push(`${n.id} ${n.name}`); return n; }
  named++;
  return { ...n, name: best };
});
const dup = nodes.map((n) => n.name).filter((s, i, a) => a.indexOf(s) !== i);
if (dup.length) { console.error(`place_names: two junctions named ${[...new Set(dup)].join(', ')}`); process.exit(1); }
const labels = (cfg.mapLabels || []).map(([text, lat, lon, rank, painted]) => ({ text, lat, lon, kind: 'area', rank, ...(painted ? { painted: true } : {}) }));
const values = { nodes, mapLabels: labels };
if (cfg.attribution) values.attribution = cfg.attribution;
if (cfg.sources && json.provenance) values.provenance = { ...json.provenance, sources: cfg.sources };
const out = splice(text, values);
if (process.argv.includes('--check')) { if (out !== text) { console.error('place_names: routes/cities/longvalley.json is stale — run node tools/longvalley/place_names.mjs'); process.exit(1); } console.log('place_names: up to date'); process.exit(0); }
writeFileSync(FILE, out);
console.log(`place_names: ${named}/${nodes.length} junctions named by place${missing.length ? `; by road: ${missing.join('; ')}` : ''}`);
