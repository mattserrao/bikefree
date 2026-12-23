// The route card's words: routes/about.json, { route id: its scenery's own description }, read out of the scenes so that the card need not load one (js/app/preview.js).
//   node tools/build_route_about.mjs        after a scene's "description" was written or changed
import { readFileSync, writeFileSync } from 'node:fs';
const R = new URL('../', import.meta.url), read = (p) => JSON.parse(readFileSync(new URL(p, R), 'utf8')), out = {};
// (the first maps' descriptions are notes on how they were made, not words for a rider)
const NOTE = /stylized|cartoon|OpenStreetMap|bundled|\(user/i;
for (const r of read('routes/catalog.json')) { if (!r.scene) continue; let d; try { d = read(r.scene).description; } catch { continue; } if (d && d.length > 60 && !NOTE.test(d)) out[r.id] = d; }
writeFileSync(new URL('routes/about.json', R), `${JSON.stringify(out, null, 1)}\n`); console.log(Object.keys(out).length, 'routes');
