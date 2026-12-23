// Where to look: tools/audit/plan.json from the checks' output (folder in argv[2]) and the scene. About 24 views a route.
import fs from 'node:fs'; const { loadSceneSync } = await import('../qc_course.mjs').catch(() => ({})), { buildCatalogRoute } = await import('../../js/routes.js'); void loadSceneSync; let N = 24;
const C = process.argv[2], ids = process.argv.slice(3), idx = JSON.parse(fs.readFileSync('routes/parks/index.json')), plan = {}, rd = (f) => { try { return fs.readFileSync(f, 'utf8'); } catch { return ''; } };
const D = Math.PI / 180, pts = (r) => { const g = [...rd(r.file).matchAll(/<trkpt[^>]*lat="([-\d.]+)"[^>]*lon="([-\d.]+)"/g)].map((m) => [+m[1], +m[2]]); let s = 0; return g.map((p, i) => { if (i) { const q = g[i - 1]; s += Math.hypot((p[0] - q[0]) * 111320, (p[1] - q[1]) * 111320 * Math.cos(p[0] * D)); } return [...p, s]; }); };
for (const id of ids) {
  const r = idx.find((x) => x.id === id), sc = JSON.parse(rd(`routes/scenes/${id}.json`) || '{}'), g = pts(r), L = Math.min(g.at(-1)[2], (r.stats?.turnS || (r.km || 1e9) * 1000)), nn = (N = L > 60000 ? 36 : 24), V = [], ok = (s) => s > 40 && s < L - 25, gap = L / N * .4;
  const add = (s, why, yaw = 0, near = gap) => { s = Math.round(s); if (!ok(s) || V.length >= N || V.some((v) => Math.abs(v.s - s) < near && (v.yaw === yaw || !yaw))) return; V.push({ s, why, ...(yaw ? { yaw } : {}) }); };
  add(60, 'start'); add(L - 60, 'finish'); add(L - 260, 'run-in', 0, 100);
  for (const s of (r.stops || []).slice(0, 5)) add(s.atM - 70, `place: ${s.name}`);
  for (const q of (sc.sights || []).slice(0, 4)) if (q.lat) { let b = null; for (const p of g) if (p[2] < L) { const d = Math.hypot((p[0] - q.lat) * 111320, (p[1] - q.lon) * 111320 * Math.cos(q.lat * D)); if (!b || d < b.d) b = { d, s: p[2] }; } add(b.s - Math.min(250, b.d), `sight: ${q.name}`); }
  const ride = rd(`${C}/${id}/ride.txt`).split('\n').slice(1).map((l) => l.match(/^\s+(\w+)\s+(\d+)\s+(.*)/)).filter(Boolean); for (const m of ride.slice(0, 5)) add(+m[2] + (/close|chapter/.test(m[1]) ? 600 : 0), `check ${m[1]}: ${m[3].slice(0, 90)}`);
  const pl = [...rd(`${C}/${id}/placed.txt`).matchAll(/^km\s+([\d.]+)\s+(IN THE ROAD|IN THE AIR|BURIED)\s+(\S+)\s+(.*)$/gm)].filter((m) => !/mur|wall|fence|rail|valla|hedge/.test(m[3])); let n = 0; for (const m of pl) { const k = V.length; if (n < 4) add(+m[1] * 1000 - 25, `placed: ${m[2]} ${m[3]} ${m[4]}`.slice(0, 110)); n += V.length > k; }
  // side glances where the road is somewhere between the rest, then an even grid
  for (const f of [.2, .4, .6, .8]) add(L * f, 'glance', f * 10 % 4 ? 55 : -55, 1);
  for (let guard = 0; V.length < N && guard < 60; guard++) { const S = [0, ...V.filter((v) => !v.yaw).map((v) => v.s).sort((a, b) => a - b), L]; let b = 0, at = 0; for (let i = 1; i < S.length; i++) if (S[i] - S[i - 1] > b) { b = S[i] - S[i - 1]; at = (S[i] + S[i - 1]) / 2; } add(at, 'between', 0, 1); }
  V.sort((a, b) => a.s - b.s); const at = (f) => Math.round(L * f); plan[id] = { lengthM: Math.round(L), views: V, bursts: [at(.33), at(.7)], looks: [at(.15), at(.55)], cost: [at(.1), at(.5), at(.9)] };
}
fs.writeFileSync('tools/audit/plan.json', JSON.stringify(plan, null, 1)); console.log(Object.keys(plan).length, 'routes', Object.values(plan).reduce((a, p) => a + p.views.length, 0), 'views');
