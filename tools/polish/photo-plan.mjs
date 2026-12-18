#!/usr/bin/env node
// Which machine photographs what (.github/workflows/route-photos.yml), from the last line of photo-request.txt:
//   routes: fuji shimanami                  these routes, at their nine spots with the look checks: a machine each
//   routes: fuji:4700,9000,12250 aoraki:60  these places (metres along the ride), eight to a machine: no look checks
//   routes: fuji:9000@60,9000@-45          looking 60° to the left, 45° to the right
//   routes: fuji quality=low                in the Light setting (low, balanced, high)
//   routes: fuji fuji:9000 both             in Balanced and in Light (the Light photos land in low/)
//   anything else                           every route, on 18 machines
// Prints the job matrix as JSON. [route polish, 18 Dec 2026]
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

export function photoPlan(text, spots) {
  const last = text.trim().split('\n').at(-1).trim(), m = last.match(/^routes:\s*(.+)$/);
  if (!m) return Array.from({ length: 18 }, (_, i) => ({ name: String(i + 1), args: `--shard ${i + 1}/18` }));
  const words = m[1].split(/\s+/), q = words.find((w) => w.startsWith('quality='))?.slice(8), tail = q ? ` --quality ${q}` : '', out = [];
  if (q && !['low', 'balanced', 'high'].includes(q)) throw new Error(`quality=${q}?`);
  for (const w of words.filter((x) => x !== 'both' && !x.startsWith('quality='))) {
    const [id, at] = w.split(':'); if (!spots[id] || at !== undefined && !/^\d+(@-?\d+)?(,\d+(@-?\d+)?)*$/.test(at)) throw new Error(`photo request: ${w}?`);
    if (!at) { out.push({ name: id, args: id + tail }); continue; }
    const list = at.split(','); for (let i = 0; i < list.length; i += 8) { const part = list[i].replace('@', '_'); out.push({ name: `${id}-${part}`, args: `${id}:${list.slice(i, i + 8).join(',')} --part ${part}${tail}` }); }
  }
  if (words.includes('both')) out.push(...out.map((j) => ({ name: `${j.name}-low`, args: `${j.args} --quality low --out tools/polish/out/low` })));
  if (out.length > 40) throw new Error(`photo request: ${out.length} machines (40 at most)`);
  return out;
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const here = (f) => readFileSync(new URL(f, import.meta.url), 'utf8');
  console.log(JSON.stringify({ include: photoPlan(here('photo-request.txt'), JSON.parse(here('spots.json'))) }));
}
