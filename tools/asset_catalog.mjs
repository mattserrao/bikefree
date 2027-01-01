#!/usr/bin/env node
// Asset catalog (visual rework, 6 Dec 2026): every asset made for any map, in one list any map can place from.
//
//   node tools/asset_catalog.mjs            writes tools/asset-catalog.json and ASSETS.md
//   node tools/asset_catalog.mjs --check    fails if either is out of date (npm test)
//
// What it lists:
//   models      every baked model in models/** (Blender kits: bikefree-scenery-1 / bikefree-pillars-1), with its LODs,
//               triangles per LOD, kind, the maps that use its kit today, and how to place it ("place" in a scene or a
//               graph map's heroes JSON — toolbox/city/kit-place.js)
//   textures    every texture file (KTX2 sets, photos, atlases) with its size and the code or data that loads it
//   kits        every toolbox module (procedural kits) by folder, with its exports and its own one-line description
//   registries  the building generators, the planting planners, the biomes and the regional packs
import { readFileSync, writeFileSync, readdirSync, statSync, existsSync } from 'node:fs';
import { join, dirname, relative, basename } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const check = process.argv.includes('--check');
const read = (p) => readFileSync(join(ROOT, p), 'utf8');
const walk = (dir, out = []) => { for (const f of readdirSync(join(ROOT, dir))) { const p = `${dir}/${f}`; if (statSync(join(ROOT, p)).isDirectory()) walk(p, out); else out.push(p); } return out; };

// the places assets are referenced from: map data (scenes, graph maps' heroes) and code
const DATA = [...walk('routes/scenes').filter((p) => p.endsWith('.json')), ...walk('routes/cities').filter((p) => /-(heroes|presets)\.json$|^routes\/cities\/[a-z]+\.json$/.test(p))];
const CODE = walk('js').filter((p) => p.endsWith('.js'));
const TEXT = new Map([...DATA, ...CODE].map((p) => [p, read(p)]));
const mapOf = (p) => {
  const m = p.match(/routes\/(?:scenes|cities)\/([a-z]+?)(?:-[a-z]+)?\.json$/) || p.match(/toolbox\/(?:city|landmarks)\/(longvalley|osnabrueck)\//) || p.match(/toolbox\/(?:city|landmarks)\/(nyc|pgh|cny|skan|outwest)-/);
  return m ? { pittsburgh: 'pgh (old)', longvalley: 'longvalley' }[m[1]] || m[1] : null;
};
const usersOf = (needle) => { const u = new Set(); for (const [p, t] of TEXT) if (t.includes(needle)) u.add(mapOf(p) || relative(ROOT, join(ROOT, p))); return [...u].sort(); };

// ---- models
const KIND = [
  [/_art_|statue|sculpt/i, 'art'],
  [/horse|hawk|pigeon|bird|deer|dog|cow|goat/i, 'animal'],
  [/cypress|pine|fir\d|broadleaf|palm|sage|yucca|fern|lupine|grass|apple|tree|bush|hedge|flower|plant|ivy|parterre|garden|reeds|regenwald|leafpile|poppy|shrub|succulent/i, 'vegetation'],
  [/^p[A-H]$|pillar|hoodoo|butte|rock|cliff|ridge|boulder|outcrop|erratic|stack\d|megalith|quarry/i, 'rock'],
  [/boat|ship|pier|quay|harbo|buoy|barge|jetty|dock|pedalo/i, 'coastal'],
  [/lighthouse|aqueduct|dom\b|rathaus|bethesda|castle|cathedral|church|monument|fountain|brunnen|gate|museum|schoeller|marien|theater|gugg|_met$|belvedere|needle|campanile|watertower|_fort$|sk_|tower|sherman|maine|lebow|tavern/i, 'landmark'],
  [/bench|lamp|sign|bollard|bin\b|kiosk|stall|table|chair|fence|rail|post|planter|bike|pedicab|cart|carriage|umbrella|market|parasol|tent|beerset|bauwagen|laube|drums|blower|engineers|anchor|cross|scooter|bin_rec/i, 'prop'],
  [/house|home|shop|facade|giebel|gable|row|block|hall|barn|shed|wall|roof|building|town|street|awning|bulkhead|cornice|tank|parapet|chimney/i, 'building'],
  [/dam|weir|spillway|viaduct|portal|kom|echo/i, 'structure'],
];
const kindOf = (name) => (KIND.find(([re]) => re.test(name)) || [null, 'other'])[1];
const models = [];
for (const file of walk('models').filter((p) => p.endsWith('.json') && !p.endsWith('rider.json'))) {
  const d = JSON.parse(read(file));
  const assets = d.assets || {};
  const users = usersOf(file.replace(/^\//, ''));
  const base = new Map();
  for (const [name, part] of Object.entries(assets)) {
    const m = name.match(/^(.*?)(?:-lod(\d?))?$/), id = m[1], lod = m[2] === undefined ? 0 : +(m[2] || 1);   // ('-lod' alone: LOD 1)
    if (Array.isArray(part.triangles)) { base.set(id, { id, kit: file, kind: d.format === 'bikefree-town-1' ? part.w ? 'building' : 'furniture' : kindOf(id), lods: part.triangles, format: d.format, users }); continue; }   // [colombia finish] (the old towns' kits: three levels in one entry)
    const tris = typeof part.triangles === 'number' ? part.triangles : part.lods ? null : null;
    const e = base.get(id) || { id, kit: file, kind: kindOf(id), lods: [], format: d.format, users };
    e.lods[lod] = tris ?? (Array.isArray(part.lods) ? part.lods.length : null);
    base.set(id, e);
  }
  for (const e of base.values()) { e.landmark = e.kind === 'landmark'; e.lods = e.lods.map((t) => t ?? null); models.push(e); }
}
models.sort((a, b) => a.kit.localeCompare(b.kit) || a.id.localeCompare(b.id));

// ---- textures
const textures = walk('textures').concat(walk('models').filter((p) => /\.(webp|png|jpg|ktx2)$/.test(p)))
  .filter((p) => /\.(ktx2|jpg|jpeg|png|webp)$/.test(p))
  .map((p) => ({ file: p, kb: Math.round(statSync(join(ROOT, p)).size / 1024), users: usersOf(basename(p).replace(/-(albedo|nra)\.ktx2$/, '').replace(/\.(ktx2|jpg|png|webp)$/, '')) }));

// ---- procedural kits (toolbox modules)
const kits = walk('js/world/toolbox').filter((p) => p.endsWith('.js')).map((p) => {
  const t = read(p);
  const desc = (t.match(/^\/\/ ?(.+)$/m)?.[1] || '').replace(/\s+/g, ' ').slice(0, 160);
  const exports = [...t.matchAll(/^export (?:async )?(?:function\*?|class|const|let) (\w+)/gm)].map((m) => m[1]);
  return { module: p.replace('js/world/toolbox/', ''), folder: p.split('/')[3], exports, desc, mapOwned: /toolbox\/(?:city|landmarks)\/(longvalley|osnabrueck)\/|toolbox\/(?:city|landmarks)\/(nyc|pgh|cny|skan|outwest)-/.test(p) };
});

// ---- registries
const keysOf = (p, name) => { const t = read(p), i = t.indexOf(`export const ${name} = {`); if (i < 0) return []; const body = t.slice(i, t.indexOf('\n};', i)); return [...body.matchAll(/^\s{2}['"]?([\w-]+)['"]?:/gm)].map((m) => m[1]); };
const registries = {
  generators: keysOf('js/world/toolbox/structures/building-engine.js', 'GENERATORS'),
  planners: keysOf('js/world/toolbox/vegetation/planting.js', 'PLANNERS'),
  biomes: keysOf('js/world/toolbox/landscape/biomes.js', 'BIOME_DEFS'),
  packs: readdirSync(join(ROOT, 'js/world/toolbox/packs')).filter((f) => f.endsWith('.js') && !['index.js', 'meta.js'].includes(f)).map((f) => f.replace('.js', '')),
  presets: readdirSync(join(ROOT, 'routes/presets')).filter((f) => f.endsWith('.json')).map((f) => f.replace('.json', '')),
};

const catalog = { format: 'bikefree-assets-1', note: 'Generated by node tools/asset_catalog.mjs. Do not edit.', counts: { models: models.length, textures: textures.length, kits: kits.length }, models, textures, kits, registries };
const json = JSON.stringify(catalog, null, 1) + '\n';

// ---- ASSETS.md
const byKind = {}; for (const m of models) (byKind[m.kind] ||= []).push(m);
const tri = (m) => m.lods.filter((x) => x != null).join(' / ') || '—';
let md = `# Assets\n\nEvery asset made for any bikefree map, in one place (generated by \`node tools/asset_catalog.mjs\`; \`npm test\` fails if it is out of date). Browse them with the gallery: \`tools/asset-gallery.html\` (\`npm start\`, then open it).\n\n`;
md += `**${models.length} baked models** · **${textures.length} textures** · **${kits.length} toolbox modules** · ${registries.generators.length} building generators · ${registries.planners.length} planting planners · ${registries.biomes.length} biomes · ${registries.packs.length} regional packs · ${registries.presets.length} route presets\n\n`;
md += `## Placing any model on any map\n\nA route scene, or a graph map's heroes JSON, lists the kit files it needs in \`"kits"\` and places models by id in \`"place"\`:\n\n\`\`\`json\n"kits": ["models/longvalley/coast.json"],\n"place": [{ "asset": "lv_lighthouse", "lat": 43.04, "lon": -76.29, "rot": 120, "scale": 1 }]\n\`\`\`\n\n\`rot\` is degrees about the vertical, \`scale\` uniform; \`x\`/\`z\` (metres) work in place of \`lat\`/\`lon\`, and \`y\` (metres above the ground) lifts it. The model sits on the ground there and picks its LOD by distance (toolbox/city/kit-place.js). Landmarks (one-offs: the Dom, Bethesda, the lighthouse) are placeable the same way but are made for their own map.\n\n`;
md += `## Baked models by kind\n\n`;
for (const k of Object.keys(byKind).sort()) {
  md += `### ${k} (${byKind[k].length})\n\n| id | kit | triangles (LOD 0 / 1 / 2) | used by |\n|---|---|---|---|\n`;
  for (const m of byKind[k]) md += `| \`${m.id}\` | ${m.kit.replace('models/', '')} | ${tri(m)} | ${m.users.join(', ') || '—'} |\n`;
  md += '\n';
}
md += `## Textures\n\n| file | KB | loaded by |\n|---|---|---|\n`;
for (const t of textures) md += `| ${t.file} | ${t.kb} | ${t.users.slice(0, 6).join(', ') || '—'} |\n`;
md += `\n## Toolbox modules (procedural kits)\n\nMap-owned modules (built for one map; their pieces are still usable through their exports) are marked ●.\n\n`;
const byFolder = {}; for (const k of kits) (byFolder[k.folder] ||= []).push(k);
for (const f of Object.keys(byFolder).sort()) {
  md += `### ${f}\n\n| module | exports | what it is |\n|---|---|---|\n`;
  for (const k of byFolder[f]) md += `| ${k.mapOwned ? '● ' : ''}\`${k.module}\` | ${k.exports.slice(0, 6).map((e) => `\`${e}\``).join(' ')}${k.exports.length > 6 ? ' …' : ''} | ${k.desc.replace(/\|/g, '\\|')} |\n`;
  md += '\n';
}
md += `## Registries\n\n`;
for (const [k, v] of Object.entries(registries)) md += `- **${k}:** ${v.map((x) => `\`${x}\``).join(', ')}\n`;

// ---- [region toolbox, 18 Dec 2026] scene fields, model helpers and route tools: what a region's builder looks up
const { SCENE_FIELDS } = await import('../js/world/toolbox/scene-schema.js'), esc = (t) => String(t || '').replace(/\|/g, '\\|').replace(/\s+/g, ' ').trim(), cut = (t, n) => (t.length > n ? t.slice(0, n - 1) + '…' : t);
const sceneText = readdirSync(join(ROOT, 'routes/scenes')).filter((f) => f.endsWith('.json')).map((f) => read(`routes/scenes/${f}`));
md += `\n## Scene fields\n\nEvery field a route's scene may have (\`js/world/toolbox/scene-schema.js\` has the whole text).\n\n| field | keys | what it does | scenes |\n|---|---|---|---|\n`;
for (const [k, f] of Object.entries(SCENE_FIELDS)) md += `| \`${k}\` | ${(f.keys || []).join(', ')} | ${esc(cut(String(f.doc || ''), 260))} | ${sceneText.filter((t) => new RegExp(`^\\s{0,4}"${k}":`, 'm').test(t)).length} |\n`;
// the engine's switches: one entry a route in js/engine/routes.js, described in route-fields.js
const { ENGINE_FIELDS } = await import('../js/engine/route-fields.js'), { ENGINE_ROUTES } = await import('../js/engine/routes.js');
md += `\n## Engine switches\n\nEvery key a route's entry in \`js/engine/routes.js\` may have (\`js/engine/route-fields.js\` has the whole text; \`npm run lint:engine\` checks them).\n\n| switch | keys | read by | what it does | routes |\n|---|---|---|---|---|\n`;
for (const [k, f] of Object.entries(ENGINE_FIELDS)) md += `| \`${k}\` | ${f.open ? '(names of trees)' : (f.keys || []).join(', ')} | ${f.reads ? `\`${f.reads}\`` : ''} | ${esc(cut(f.doc, 260))} | ${Object.values(ENGINE_ROUTES).filter((r) => k in r).length} |\n`;
md += `\n## Model helpers (Blender kits)\n\nFunctions another kit can import instead of drawing the thing again (\`tools/blender/austral/austral.py\` shows how): \`f(lod)\` returns a mesh; a function with more arguments draws into one.\n\n| kit script | functions |\n|---|---|\n`;
for (const d of readdirSync(join(ROOT, 'tools/blender'), { withFileTypes: true }).filter((e) => e.isDirectory()).map((e) => e.name).sort()) for (const f of readdirSync(join(ROOT, 'tools/blender', d)).filter((x) => x.endsWith('.py')).sort()) {
  const fn = [...read(`tools/blender/${d}/${f}`).matchAll(/^def (\w+)\(([^)]*)\)/gm)].filter((m) => m[1] !== 'main');
  if (fn.length) md += `| ${d}/${f} | ${fn.map((m) => `\`${m[1]}(${cut(m[2], 60)})\``).join(' ')} |\n`;
}
md += `\n## Route tools\n\n| tool | what it does |\n|---|---|\n`;
const TOOLS = ['new_region.py', 'region_kit.py', 'trace_osm.py', 'settle.py', 'fetch_osm_corridor.py', 'fetch_open_landdata.py', 'build_park_routes.py', 'build_places.py', 'build_terrain_grid.py', 'far_terrain_route.py', 'qc_course.mjs', 'qc_surfaces.py', 'check_scene_scripts.py', ...readdirSync(join(ROOT, 'tools/polish')).filter((x) => /\.(py|mjs|sh)$/.test(x)).sort().map((x) => `polish/${x}`)];
for (const f of TOOLS) {
  const t = read(`tools/${f}`).split('\n').filter((l) => l.trim() && !/^(#!|import|from|set )/.test(l)).slice(0, 3).map((l) => l.replace(/^\s*(\/\/|#|\/\*+|\*|""")\s?/, '')).join(' ').split('"""')[0];
  md += `| \`tools/${f}\` | ${esc(cut(t, 300))} |\n`;
}

if (check) {
  const stale = [['tools/asset-catalog.json', json], ['ASSETS.md', md]].filter(([p, t]) => !existsSync(join(ROOT, p)) || read(p) !== t).map(([p]) => p);
  if (stale.length) { console.error(`stale: ${stale.join(', ')} (node tools/asset_catalog.mjs)`); process.exit(1); }
  console.log('asset catalog up to date');
} else {
  writeFileSync(join(ROOT, 'tools/asset-catalog.json'), json); writeFileSync(join(ROOT, 'ASSETS.md'), md);
  console.log(`tools/asset-catalog.json, ASSETS.md: ${models.length} models, ${textures.length} textures, ${kits.length} modules`);
}
