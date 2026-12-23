// The audit's machines: request.json { routes: [...] } dealt over at most 18 (route-audit.yml).
import fs from 'node:fs'; const { routes } = JSON.parse(fs.readFileSync('tools/audit/request.json')), n = Math.min(18, routes.length), g = Array.from({ length: n }, () => []);
routes.forEach((r, i) => g[i % n].push(r)); console.log(JSON.stringify({ include: g.map((x, i) => ({ name: String(i + 1), routes: x.join(' ') })) }));
