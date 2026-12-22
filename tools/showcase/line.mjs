import fs from 'node:fs';
import { LINE, roadAt } from '../../js/showcase/course.js';
let r = 1e9, up = 0, g = [0, 0];
for (let s = 0; s < LINE.total; s += 2) { const p = roadAt(s); r = Math.min(r, 1 / Math.abs(p.curve)); up += Math.max(0, p.grade * 2); g = [Math.min(g[0], p.grade), Math.max(g[1], p.grade)]; }
console.log(`${(LINE.total / 1000).toFixed(2)} km, ${up.toFixed(0)} m up, ${(g[0] * 100).toFixed(1)} to ${(g[1] * 100).toFixed(1)} %, tightest bend ${r.toFixed(0)} m`);
fs.writeFileSync(process.argv[2], `${LINE.n}\n${Array.from(LINE.x, (x, i) => `${x} ${LINE.y[i]} ${LINE.z[i]}`).join('\n')}\n`);
