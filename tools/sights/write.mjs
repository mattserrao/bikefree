// The glances of every route in wishes.json (or the ones named) → tools/sights/glances.json, which tools/finish.py puts in the scenes. [sights, 23 Dec 2026]
//   node tools/sights/write.mjs [route …]     at most 3 a ride, the first wish first, 1.2 km apart; then python3 tools/check_scene_scripts.py --keep
import fs from 'node:fs'; import { world, solve } from './find.mjs';
const F = 'tools/sights/glances.json', wish = JSON.parse(fs.readFileSync('tools/sights/wishes.json')), old = fs.existsSync(F) ? JSON.parse(fs.readFileSync(F)) : {}, ids = process.argv.slice(2).length ? process.argv.slice(2) : Object.keys(wish);
for (const id of ids) {
  const W = world(id), all = wish[id].map((w) => solve(W, w).out.map((o) => ({ ...o, name: w.name }))), pick = []; for (let k = 0; k < 3; k++) for (const l of all) { const o = l[k]; if (o && pick.length < 3 && !pick.some((p) => o.g.fromM < p.g.toM + 1200 && o.g.toM > p.g.fromM - 1200)) pick.push(o); }
  if (pick.length) old[id] = pick.map((o) => ({ name: o.name, ...o.g })).sort((a, b) => a.fromM - b.fromM); else delete old[id]; console.log(id, pick.map((o) => `${o.name} ${(o.g.fromM / 1000).toFixed(1)}`).join(' · ') || '—');
}
fs.writeFileSync(F, `{\n${Object.keys(old).sort().map((k) => ` "${k}": [\n${old[k].map((g) => `  ${JSON.stringify(g)}`).join(',\n')}\n ]`).join(',\n')}\n}\n`);
