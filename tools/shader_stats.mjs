// [shader plan P0, 9 Dec] What the frame's shaders are: per program its fragment size (comment-stripped lines), texture
// calls, noise calls, loops, active samplers, the lights three.js compiled in, and which meshes use it; plus the scene's
// lights. Headless (the source is the same on every GPU); a JSON report and a summary line.
//   node tools/shader_stats.mjs [--map routes/cities/longvalley.json] [--edge e7+] [--at 190] [--quality high]
//        [--extra look=photo] [--out tools/bench/results/shader-stats.json]
import { writeFileSync, mkdirSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { serve, findChrome } from './lib/harness.mjs';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2), opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const MAP = opt('--map', 'routes/cities/longvalley.json'), EDGE = opt('--edge', 'e7+'), AT = opt('--at', '190'), Q = opt('--quality', 'high'), EXTRA = opt('--extra', 'look=photo');
const OUT = opt('--out', null);

export async function shaderStats(root = ROOT) {
  const { server } = await serve(root); const base = `http://127.0.0.1:${server.address().port}`;
  const { chromium } = await import('playwright-core');
  const b = await chromium.launch({ executablePath: findChrome(), args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  try {
    const page = await b.newPage({ viewport: { width: 640, height: 360 } });
    await page.goto(`${base}/tools/pgh-preview.html?${new URLSearchParams({ graph: MAP, edge: EDGE, at: AT, quality: Q })}${EXTRA ? '&' + EXTRA : ''}`);
    await page.waitForFunction(() => window.bfWorld && window.bfWorld.readiness().ready && window.bfLights, null, { timeout: 900000, polling: 1000 });
    return await page.evaluate(async () => {
      await new Promise((r) => setTimeout(r, 4000));
      const w = window.bfWorld, R = w.renderer, gl = R.getContext();
      const users = new Map();
      w.scene.traverse((o) => { const ms = o.material ? (Array.isArray(o.material) ? o.material : [o.material]) : []; for (const m of ms) { const p = R.properties.get(m)?.currentProgram; if (p) (users.get(p) || users.set(p, new Set()).get(p)).add((o.name || o.type).replace(/[\d\s.,-]+$/, '').slice(0, 28)); } });
      const strip = (t) => t.replace(/\/\/.*$/gm, '').replace(/\/\*[\s\S]*?\*\//g, '');
      const programs = (R.info.programs || []).map((p) => {
        const sh = gl.getAttachedShaders(p.program) || [];
        const kinds = sh.map((s) => [gl.getShaderParameter(s, gl.SHADER_TYPE), strip(gl.getShaderSource(s) || '')]);
        const fs = kinds.find(([t]) => t === gl.FRAGMENT_SHADER)?.[1] || '', vs = kinds.find(([t]) => t === gl.VERTEX_SHADER)?.[1] || '';
        const n = gl.getProgramParameter(p.program, gl.ACTIVE_UNIFORMS); let samplers = 0; const L = { dir: new Set(), point: new Set(), spot: new Set() };
        for (let i = 0; i < n; i++) {
          const u = gl.getActiveUniform(p.program, i); let m;
          if ([gl.SAMPLER_2D, gl.SAMPLER_CUBE, gl.SAMPLER_3D, gl.SAMPLER_2D_SHADOW, gl.SAMPLER_2D_ARRAY].includes(u.type)) samplers += u.size;
          if ((m = /^(directional|point|spot)Lights\[(\d+)\]/.exec(u.name))) L[m[1] === 'directional' ? 'dir' : m[1]].add(m[2]);
        }
        return {
          key: p.cacheKey.slice(0, 90), fsLines: fs.split('\n').filter((l) => l.trim()).length, vsLines: vs.split('\n').filter((l) => l.trim()).length,
          tex: (fs.match(/\btexture(2D|Lod|Grad|Proj|Cube)?\s*\(/g) || []).length, noise: (fs.match(/\bgw[NH]\s*\(/g) || []).length,
          loops: (fs.match(/\bfor\s*\(/g) || []).length, samplers, dirLights: L.dir.size, pointLights: L.point.size, spotLights: L.spot.size,
          users: [...(users.get(p) || [])].slice(0, 5),
        };
      });
      return { lights: window.bfLights().lights, programs };
    });
  } finally { await b.close(); server.close(); }
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const r = await shaderStats();
  const P = r.programs, lit = P.filter((p) => p.dirLights + p.pointLights + p.spotLights > 0), L = P.map((p) => p.fsLines).sort((a, b) => a - b);
  const sum = { programs: P.length, lit: lit.length, fsLinesMedian: L[L.length >> 1], fsLinesP90: L[Math.floor(L.length * .9)], fsLinesMax: L.at(-1), fsLinesTotal: L.reduce((a, b) => a + b, 0),
    litLights: [...new Set(lit.map((p) => `${p.dirLights}d/${p.pointLights}p/${p.spotLights}s`))].join(' '), maxSamplers: Math.max(...P.map((p) => p.samplers)) };
  console.log(JSON.stringify(sum));
  console.log('lights:', r.lights.map((l) => `${l.type}${l.name ? `(${l.name})` : ''} ${l.intensity}${l.shadow ? ' shadow' : ''}`).join(', '));
  for (const p of [...P].sort((a, b) => b.fsLines - a.fsLines).slice(0, 12)) console.log(`${String(p.fsLines).padStart(5)} lines ${String(p.tex).padStart(3)} tex ${String(p.noise).padStart(3)} noise ${p.samplers} samp ${p.dirLights}d/${p.pointLights}p/${p.spotLights}s | ${p.users.join(', ').slice(0, 50)}`);
  if (OUT) { mkdirSync(dirname(resolve(OUT)), { recursive: true }); writeFileSync(resolve(OUT), JSON.stringify({ summary: sum, ...r }, null, 1)); }
}
