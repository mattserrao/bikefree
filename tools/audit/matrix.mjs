// The audit's machines: one route each (request.json { routes: [...] }; route-audit.yml).
import fs from 'node:fs'; console.log(JSON.stringify({ include: JSON.parse(fs.readFileSync('tools/audit/request.json')).routes.map((r) => ({ routes: r })) }));
