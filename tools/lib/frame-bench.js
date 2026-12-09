// [shader plan P0, 9 Dec] A frame's real cost on the machine running the page (the user's Mac: Apple M4, ANGLE Metal),
// where the GPU timer can't be used — it spans the CPU's recording gaps. N frames drawn back to back, then a GPU fence
// waited on (polled with setTimeout(0): a busy wait on clientWaitSync hangs the page); the median of several rounds.
// From the preview page (tools/pgh-preview.html exposes it as window.bfBench):
//   await bfBench()                          → { ms, spread, tris, calls, programs, size }
//   await bfBench({ ab: [on, off] })          → the saving (ms) of switching something on, A/B alternated
//   await bfBench({ fn: () => …, ab })        → the same for a draw of your own (e.g. the scene alone)
// The world is stopped while it runs (renderOnce drives every frame); call world.start() after if you want it moving.

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

export async function benchFrame(world, { frames = 40, rounds = 7, size = [1600, 1200], settle = 0, ab = null, fn = null } = {}) {
  const R = world.renderer, gl = R.getContext(), P = world.post;
  if (world.governor) world.governor.enabled = false;
  if (settle) await sleep(settle);
  world.stop();
  if (P && size) P.setSize(size[0], size[1]);
  const draw = fn || (() => world.renderOnce());
  for (let k = 0; k < 10; k++) draw();
  const fence = async () => { const f = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0); gl.flush(); while (gl.getSyncParameter(f, gl.SYNC_STATUS) !== gl.SIGNALED) await sleep(0); gl.deleteSync(f); };
  const thru = async () => { await fence(); const t0 = performance.now(); for (let k = 0; k < frames; k++) draw(); await fence(); return (performance.now() - t0) / frames; };
  const med = (v) => { const s = [...v].sort((a, b) => a - b); return (s[(s.length - 1) >> 1] + s[s.length >> 1]) / 2; };
  if (ab) {
    const [on, off] = ab, a = [], b = [];
    for (let r = 0; r < Math.max(3, rounds >> 1); r++) { off(); draw(); a.push(await thru()); on(); draw(); b.push(await thru()); }
    off();
    return { saves: +(med(a) - med(b)).toFixed(2), off: +med(a).toFixed(2), on: +med(b).toFixed(2) };
  }
  const v = [];
  for (let r = 0; r < rounds; r++) { await sleep(100); v.push(await thru()); }
  R.info.autoReset = false; R.info.reset(); draw(); const tris = R.info.render.triangles, calls = R.info.render.calls; R.info.autoReset = true;
  const s = [...v].sort((x, y) => x - y);
  return { ms: +med(v).toFixed(2), spread: [+s[0].toFixed(1), +s.at(-1).toFixed(1)], tris, calls, programs: R.info.programs?.length, size };
}

/** The scene's lights and, per lit program, how many of each three.js compiled in (from its active uniforms). */
export function lightReport(world) {
  const R = world.renderer, gl = R.getContext(), lights = [];
  world.scene.traverse((o) => { if (o.isLight) lights.push({ type: o.type, name: o.name || '', intensity: +o.intensity.toFixed(3), shadow: !!o.castShadow, visible: o.visible }); });
  const counts = {};
  for (const p of R.info.programs || []) {
    const n = gl.getProgramParameter(p.program, gl.ACTIVE_UNIFORMS), idx = { dir: new Set(), point: new Set(), spot: new Set(), dirShadow: new Set() };
    for (let i = 0; i < n; i++) {
      const u = gl.getActiveUniform(p.program, i).name;
      let m;
      if ((m = /^directionalLights\[(\d+)\]/.exec(u))) idx.dir.add(m[1]);
      if ((m = /^pointLights\[(\d+)\]/.exec(u))) idx.point.add(m[1]);
      if ((m = /^spotLights\[(\d+)\]/.exec(u))) idx.spot.add(m[1]);
      if ((m = /^directionalShadowMap\[(\d+)\]/.exec(u))) { const c = gl.getActiveUniform(p.program, i).size; for (let k = 0; k < c; k++) idx.dirShadow.add(String(+m[1] + k)); }
    }
    const k = `dir ${idx.dir.size} · point ${idx.point.size} · spot ${idx.spot.size} · dir shadow maps ${idx.dirShadow.size}`;
    if (idx.dir.size + idx.point.size + idx.spot.size) counts[k] = (counts[k] || 0) + 1;
  }
  return { lights, programsByLights: counts };
}
