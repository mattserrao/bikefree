// The audit's second round: groups of routes a machine, and the Classic (phone) sample as strips.
import fs from 'node:fs'; const q = JSON.parse(fs.readFileSync('tools/audit/request.json'));
console.log(JSON.stringify({ include: [...q.groups.map((routes, i) => ({ routes, n: `r2-${i}`, classic: '' })), ...Object.entries(q.classic).map(([r, at]) => ({ routes: '', n: `classic-${r}`, classic: `${r} ${at}` }))] }));
