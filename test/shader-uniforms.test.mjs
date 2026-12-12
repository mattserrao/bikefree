// [legacy restore, 12 Dec] Every uniform a toolbox shader reads is declared in the code that compiles. The cdb polish
// (a7383cbd) declared the facades' uBkRenderK / uBkShopK inside `#ifdef BK_NIGHT`: on every map without lit windows
// (PGH, CNY, SKAN, NYC, Out West, Osnabrück…) the building kit's shader failed to compile and three.js drew none of its
// houses — the source snapshot (shader-sources.snap.json) was rewritten with the broken shader, so nothing caught it.
// Here each material's generated source is run through a small preprocessor (#ifdef / #ifndef / #if defined / #else /
// #elif / #endif, with the material's own defines) for each variant, and each `u[A-Z]…` identifier used in the code
// that survives must be declared there (a uniform, a #define, or a local).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import * as THREE from '../vendor/three.js';
import { factories, generated } from './shader-sources.mjs';

/** The lines of src that compile with these defines (a GLSL preprocessor's conditionals only; no macro expansion). */
export function preprocess(src, defines = {}) {
  const def = new Set(Object.keys(defines));
  const out = [], stack = [];   // each: { active, taken, parent }
  const live = () => stack.every((s) => s.active);
  const evalIf = (expr) => {
    const js = expr.replace(/\/\/.*$/, '').replace(/defined\s*\(\s*(\w+)\s*\)/g, (_, n) => (def.has(n) ? '1' : '0'))
      .replace(/defined\s+(\w+)/g, (_, n) => (def.has(n) ? '1' : '0'))
      .replace(/\b([A-Za-z_]\w*)\b/g, (_, n) => (n in defines && /^-?\d+(\.\d+)?$/.test(String(defines[n])) ? String(defines[n]) : '0'));
    try { return !!Function(`return (${js});`)(); } catch { return true; }
  };
  for (const raw of src.split('\n')) {
    const line = raw.trim();
    let m;
    if ((m = line.match(/^#\s*ifdef\s+(\w+)/))) { const a = def.has(m[1]); stack.push({ active: a, taken: a }); continue; }
    if ((m = line.match(/^#\s*ifndef\s+(\w+)/))) { const a = !def.has(m[1]); stack.push({ active: a, taken: a }); continue; }
    if ((m = line.match(/^#\s*if\s+(.*)$/))) { const a = evalIf(m[1]); stack.push({ active: a, taken: a }); continue; }
    if ((m = line.match(/^#\s*elif\s+(.*)$/))) { const s = stack.at(-1); s.active = !s.taken && evalIf(m[1]); s.taken ||= s.active; continue; }
    if (/^#\s*else\b/.test(line)) { const s = stack.at(-1); s.active = !s.taken; s.taken = true; continue; }
    if (/^#\s*endif\b/.test(line)) { stack.pop(); continue; }
    if (!live()) continue;
    if ((m = line.match(/^#\s*define\s+(\w+)(?:\s+(.*))?$/))) { def.add(m[1]); if (m[2] != null) defines = { ...defines, [m[1]]: m[2] }; }
    if ((m = line.match(/^#\s*undef\s+(\w+)/))) def.delete(m[1]);
    out.push(raw);
  }
  return out.join('\n');
}

/** The u[A-Z]… names the compiled code reads but never declares. */
export function undeclaredUniforms(src, defines = {}) {
  const code = preprocess(src, defines).replace(/\/\*[\s\S]*?\*\//g, '').replace(/\/\/.*$/gm, '');
  const declared = new Set();
  for (const m of code.matchAll(/\buniform\s+(?:(?:lowp|mediump|highp)\s+)?\w+\s+([^;]+);/g)) for (const n of m[1].split(',')) declared.add(n.trim().replace(/\[.*$/, '').split(/\s|=/)[0]);
  for (const m of code.matchAll(/#\s*define\s+(\w+)/g)) declared.add(m[1]);
  // locals, parameters and struct members of that shape: `<type> uName` / `<type> uName[` (not a uniform, but declared)
  for (const m of code.matchAll(/\b(?:float|int|bool|vec[234]|ivec[234]|mat[234]|sampler2D|samplerCube)\s+(u[A-Z]\w*)/g)) declared.add(m[1]);
  const used = new Set([...code.matchAll(/\b(u[A-Z]\w*)\b/g)].map((m) => m[1]));
  return [...used].filter((n) => !declared.has(n)).sort();
}

test('the preprocessor keeps the branch the defines choose', () => {
  const src = '#ifdef A\na\n#else\nb\n#endif\n#if defined( B ) || defined( A )\nc\n#endif\n#ifndef A\nd\n#endif';
  assert.equal(preprocess(src, { A: '' }).replace(/\n/g, ''), 'ac');
  assert.equal(preprocess(src, {}).replace(/\n/g, ''), 'bd');
});

test('the facade shader declares its uniforms on every variant (no lit windows, lit windows, trim sheet)', async () => {
  const { makeFacadeMaterial } = await import('../js/world/toolbox/structures/buildings/facade-material.js');
  const variants = { plain: {}, night: { night: { value: 0 } }, trim: { trim: true }, trimNight: { trim: true, night: { value: 0 } } };
  for (const [name, opts] of Object.entries(variants)) {
    const g = generated(makeFacadeMaterial({}, opts));
    const defs = JSON.parse(g.defines);
    assert.deepEqual(undeclaredUniforms(g.vertexShader, defs), [], `facade ${name}: vertex`);
    assert.deepEqual(undeclaredUniforms(g.fragmentShader, defs), [], `facade ${name}: fragment`);
  }
});

test('every constructible toolbox material declares the uniforms it reads', async () => {
  const bad = [];
  for (const [k, f] of Object.entries(await factories())) {
    let mats;
    try { mats = [].concat(await f()); } catch { continue; }
    mats.forEach((m, i) => {
      let g; try { g = generated(m); } catch { return; }
      const defs = JSON.parse(g.defines || '{}');
      for (const [stage, src] of [['vertex', g.vertexShader], ['fragment', g.fragmentShader]]) {
        const u = undeclaredUniforms(src, defs);
        if (u.length) bad.push(`${k}#${i} ${stage}: ${u.join(', ')}`);
      }
    });
  }
  assert.deepEqual(bad, []);
});

test('the sky domes sit on the far plane with a reversed depth buffer too (route scenes: no white-out)', async () => {
  // [legacy restore, 12 Dec] gl_Position.xyww is depth 1: the far plane normally, the NEAR plane with three's reversed
  // depth buffer (world.js, where EXT_clip_control exists). Drawn after the solid scene (perf pass 2), a dome there covered
  // every pixel with the haze colour — Going-to-the-Sun "bright white with no real color".
  const { sky } = await import('../js/world/toolbox/effects/sky.js');
  const { makeSkyDome } = await import('../js/world/toolbox/atmosphere/sky-dome.js');
  const world = { scene: new THREE.Scene() };
  sky.install(world, {});
  const fx = world.scene.getObjectByName('Sky dome');
  const domes = { effects: fx.material, shared: makeSkyDome().mesh.material };
  for (const [name, mat] of Object.entries(domes)) {
    assert.ok(mat?.vertexShader, `${name}: a shader material`);
    const rev = preprocess(mat.vertexShader, { USE_REVERSED_DEPTH_BUFFER: '' }), std = preprocess(mat.vertexShader, {});
    assert.match(std, /gl_Position\s*=\s*p\.xyww/, `${name}: far plane (standard depth)`);
    assert.match(rev, /gl_Position\.z\s*=\s*0\./, `${name}: far plane (reversed depth: z = 0)`);
    assert.doesNotMatch(std, /gl_Position\.z\s*=\s*0\./, `${name}: standard depth untouched`);
  }
});
