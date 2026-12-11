// Long Valley — moments (11 Dec 2026, Project doc claude/long-valley-variety-next-ideas.md; user chose "Ferry leaving
// port", "Paraglider + balloons", "Sheepdog herding"): things that happen while you ride by. Placed by
// tools/longvalley/placements/moments.py:
//
//   lv_moments   ferry      Port Lantern's island ferry casts off when you come within ~2 km of the harbour and heads
//                           out to sea (its course: the most open water from the berth, found here), then is gone —
//                           back at its berth, unseen, some minutes later
//                paraglide  two wings circling in the thermals off the Pic des Brumes' summit, by day
//                balloons   three hot-air balloons drifting over the vineyards with the wind, in the morning
//                flock      the Lande's flock moving along the loop, a border collie working round it
//
// The Blender kit's pieces (models/longvalley/country-life.json: lv_lferry, lv_lparaglider, lv_lballoon_a/b) as their own
// meshes, LOD0/LOD1/LOD2 picked here by distance each frame (they move: no fixed distance bands); the sheep and the
// collie are the animals kit's (instanced, their legs walking in the shader).
import * as THREE from '../../../../../vendor/three.js';
import { appendKit } from '../../city/kit-loader.js';
import { MeshBuilder } from '../../core/mesh-builder.js';
import { animalGeometry, animalMaterial } from '../../life/figures/animals.js';
import { WIND } from '../../atmosphere/wind.js';

/** LOD switch distances (m) for the moving pieces: [LOD0 to, LOD1 to, LOD2 to]. */
const BANDS = { ferry: [300, 1200, 3500], glider: [250, 900, 4000], balloon: [400, 1500, 6000] };
const FLOCK_N = 24, FLOCK_M = 700;   // sheep; drawn within this

export function momentsModels(ctx) {
  const { local, L, host } = ctx;
  const H = (x, z) => L.heightAt(x, z);
  const wet = (x, z) => (L.waterAt ? L.waterAt(x, z) : 0);
  const kitGeo = (name, lv = 0) => (lv ? host.kits?.get(`${name}-lod${lv}`) : null) || host.kits?.get(name) || null;
  const movers = [];   // { group, lods: [mesh ×3], bands, kind }
  const owned = [];
  let ferry = null, gliders = [], balloons = [], flock = null;

  /** A kit piece as a group of its three LOD meshes (one shown at a time). */
  function mover(name, bands, kind) {
    if (!kitGeo(name)) return null;
    const group = new THREE.Group(); group.name = `Long Valley ${kind}`;
    const lods = [0, 1, 2].map((lv) => {
      const B = new MeshBuilder({ aTrim: 2 }); B.cur.aTrim = [0, -1000]; appendKit(B, kitGeo(name, lv), new THREE.Matrix4());
      const m = new THREE.Mesh(B.geometry(), host.lvTrimMaterial || host.solidMaterial); m.castShadow = lv === 0; m.visible = false;
      m.name = `Long Valley ${kind}${lv ? ` lod${lv}` : ''}`; owned.push(m.geometry); group.add(m); return m;
    });
    host.group.add(group);
    const o = { group, lods, bands, kind, on: true };
    movers.push(o); return o;
  }
  const showLod = (o, cam) => {
    const d = o.on ? Math.hypot(o.group.position.x - cam.x, o.group.position.y - cam.y, o.group.position.z - cam.z) : Infinity;
    const lv = d < o.bands[0] ? 0 : d < o.bands[1] ? 1 : d < o.bands[2] ? 2 : -1;
    o.lods.forEach((m, i) => { m.visible = i === lv; });
  };

  function lv_moments(l) {
    // ---- the ferry: from the water by its berth, out along the most open bearing
    if (l.ferry) {
      const b = local(l.ferry.berth[0], l.ferry.berth[1]);
      let start = null;
      for (let r = 0; r < 400 && !start; r += 10) for (let a = 0; a < 6.283 && !start; a += .26) { const x = b.x + Math.cos(a) * r, z = b.z + Math.sin(a) * r; if (wet(x, z) && wet(x + 12, z) && wet(x - 12, z) && wet(x, z + 12) && wet(x, z - 12)) start = { x, z }; }
      if (start) {
        let best = null;
        for (let a = 0; a < 6.283; a += .131) {
          const dx = Math.cos(a), dz = Math.sin(a); let run = 0;
          for (let s = 20; s < 3200; s += 20) { if (!wet(start.x + dx * s, start.z + dz * s) || !wet(start.x + dx * s - dz * 25, start.z + dz * s + dx * 25) || !wet(start.x + dx * s + dz * 25, start.z + dz * s - dx * 25)) break; run = s; }
          if (!best || run > best.run) best = { run, dx, dz };
        }
        const o = best && best.run > 900 ? mover('lv_lferry', BANDS.ferry, 'ferry') : null;
        if (o) ferry = { o, start, dx: best.dx, dz: best.dz, run: Math.min(best.run, 2800), s: 0, v: 0, state: 'berth', wait: 0, gone: 0, y: L.poolAt ? L.poolAt(start.x, start.z) : 0 };
      }
    }
    // ---- the paragliders over the summit
    if (l.paraglide) {
      const c = local(l.paraglide.summit[0], l.paraglide.summit[1]), top = H(c.x, c.z);
      for (let k = 0; k < 2; k++) {
        const o = mover('lv_lparaglider', BANDS.glider, 'paraglider'); if (!o) break;
        gliders.push({ o, cx: c.x + (k ? 160 : -90), cz: c.z + (k ? -120 : 140), r: k ? 190 : 140, w: (k ? -1 : 1) * 9 / (k ? 190 : 140), y0: top + (k ? 210 : 150), ph: k * 2.1 });
      }
    }
    // ---- the balloons over the vineyards
    if (l.balloons) {
      const c = local(l.balloons.center[0], l.balloons.center[1]);
      [['lv_lballoon_a', -260, 120, 230], ['lv_lballoon_b', 140, -180, 330], ['lv_lballoon_a', 420, 260, 410]].forEach(([nm, ox, oz, alt], k) => {
        const o = mover(nm, BANDS.balloon, 'balloon'); if (o) balloons.push({ o, x0: c.x + ox, z0: c.z + oz, alt, ph: k * 1.7, cx: c.x, cz: c.z });
      });
    }
    // ---- the flock and its dog
    if (l.flock?.path?.length > 3) {
      const P = l.flock.path.map(([la, lo]) => local(la, lo)), cum = [0];
      for (let i = 1; i < P.length; i++) cum.push(cum[i - 1] + Math.hypot(P[i].x - P[i - 1].x, P[i].z - P[i - 1].z));
      const uT = host.uniforms.uTime;
      const sheep = new THREE.InstancedMesh(animalGeometry('sheep'), animalMaterial('sheep', uT), FLOCK_N);
      const dog = new THREE.InstancedMesh(animalGeometry('collie'), animalMaterial('collie', uT), 1);
      const col = new THREE.Color();
      for (let i = 0; i < FLOCK_N; i++) sheep.setColorAt(i, col.setRGB((i * .37) % 1, 1, 0));
      dog.setColorAt(0, col.setRGB(.3, 1, 0));
      for (const m of [sheep, dog]) { m.customDepthMaterial = m.material.userData.depth; m.castShadow = true; m.frustumCulled = false; m.name = 'Long Valley flock'; host.group.add(m); }
      // each sheep's place in the flock (an oval, ~16 × 9 m, its long axis along the way they go) and its own wander
      const slots = Array.from({ length: FLOCK_N }, (_, i) => { const a = i * 2.39996, r = Math.sqrt((i + .5) / FLOCK_N); return { u: Math.cos(a) * r * 8, v: Math.sin(a) * r * 4.5, ph: i * 1.31 }; });
      flock = { P, cum, sheep, dog, slots, m4: new THREE.Matrix4() };
    }
  }

  const at = (F, s) => {   // the flock's path at s m: its point and heading
    const { P, cum } = F; let i = 1; while (i < P.length - 1 && cum[i] < s) i++;
    const f = (s - cum[i - 1]) / Math.max(1e-3, cum[i] - cum[i - 1]), dx = P[i].x - P[i - 1].x, dz = P[i].z - P[i - 1].z, dl = Math.hypot(dx, dz) || 1;
    return { x: P[i - 1].x + dx * f, z: P[i - 1].z + dz * f, tx: dx / dl, tz: dz / dl };
  };

  let lastT = null;
  return {
    models: { lv_moments },
    finish() { for (const g of owned) host.own(g); host.lvMoments = { ferry: !!ferry, gliders: gliders.length, balloons: balloons.length, flock: !!flock }; },
    tick(time) {
      const dt = lastT == null ? 0 : Math.min(.25, Math.max(0, time - lastT)); lastT = time;
      const cam = host.camera?.position || host.world?.camera?.position; if (!cam) return;
      const key = host.world?.timeKey || 'midday', night = key === 'night';
      // the ferry: waits at its berth; casts off ~20 s after you come within 2 km; out at up to 6 m/s; gone past its run,
      // and back at the berth (unseen: you're over 700 m off) after six minutes
      if (ferry) {
        const F = ferry, dB = Math.hypot(cam.x - F.start.x, cam.z - F.start.z);
        if (F.state === 'berth') { F.wait = dB < 2000 ? F.wait + dt : 0; if (F.wait > 20) F.state = 'out'; }
        else if (F.state === 'out') { F.v = Math.min(6, F.v + dt * .25); F.s += F.v * dt; if (F.s >= F.run) { F.state = 'gone'; F.gone = 0; } }
        else { F.gone += dt; if (F.gone > 360 && dB > 700) { F.state = 'berth'; F.s = 0; F.v = 0; F.wait = 0; } }
        const g = F.o.group; F.o.on = F.state !== 'gone';
        g.position.set(F.start.x + F.dx * F.s, F.y + Math.sin(time * .9) * .12, F.start.z + F.dz * F.s);
        g.rotation.set(0, 0, 0); g.rotation.y = Math.atan2(-F.dz, F.dx);   // (the kit's bow, +X, along the course)
        g.rotateX(Math.sin(time * .7) * .02); g.rotateZ(Math.sin(time * .53 + 1) * .012);
        showLod(F.o, cam);
      }
      // the paragliders: circling, banked into the turn, rising and sinking with the thermal (by day)
      for (const G of gliders) {
        const a = G.ph + time * G.w, g = G.o.group; G.o.on = !night;
        g.position.set(G.cx + Math.cos(a) * G.r, G.y0 + Math.sin(time * .05 + G.ph) * 35, G.cz + Math.sin(a) * G.r);
        const tx = -Math.sin(a) * Math.sign(G.w), tz = Math.cos(a) * Math.sign(G.w);
        g.rotation.set(0, Math.atan2(tx, tz), 0); g.rotateZ(-Math.sign(G.w) * .28);   // (its front, the kit's −Y = the scene's +Z, along its path)
        showLod(G.o, cam);
      }
      // the balloons: in the morning, drifting downwind a few hundred metres and round again, rising and settling
      const wd = WIND.uWindDir.value;
      for (const B of balloons) {
        const s = ((time * .9 + B.ph * 300) % 1400) - 700, g = B.o.group; B.o.on = key === 'morning';
        const x = B.x0 + wd.x * s, z = B.z0 + wd.y * s;
        g.position.set(x, H(x, z) + B.alt + Math.sin(time * .03 + B.ph) * 25, z); g.rotation.y = time * .01 + B.ph;
        showLod(B.o, cam);
      }
      // the flock: along its path and back (~0.5 m/s), each sheep at its place with its own wander; the collie sweeping
      // round behind them
      if (flock) {
        const F = flock, Lp = F.cum[F.cum.length - 1], near = Math.hypot(cam.x - F.P[0].x, cam.z - F.P[0].z) < Lp + FLOCK_M;
        F.sheep.visible = F.dog.visible = near;
        if (near) {
          const c = (time * .5) % (2 * Lp), s = c < Lp ? c : 2 * Lp - c, dir = c < Lp ? 1 : -1;
          const p = at(F, s), hx = p.tx * dir, hz = p.tz * dir, yaw = Math.atan2(hx, hz);
          F.slots.forEach((q, i) => {
            const u = q.u + Math.sin(time * .3 + q.ph) * 1.2, v = q.v + Math.cos(time * .23 + q.ph) * .9;
            const x = p.x + hx * u - hz * v, z = p.z + hz * u + hx * v;
            F.m4.makeRotationY(yaw + Math.sin(time * .4 + q.ph) * .4).setPosition(x, H(x, z), z); F.sheep.setMatrixAt(i, F.m4);
          });
          // the dog: an arc behind and round the flock's sides, 13–17 m out
          const a = Math.PI + Math.sin(time * .35) * 1.9, r = 15 + Math.sin(time * .9) * 2;
          const du = Math.cos(a) * r, dv = Math.sin(a) * r, x = p.x + hx * du - hz * dv, z = p.z + hz * du + hx * dv;
          const da = Math.cos(time * .35) * 1.9 * .35, tu = -Math.sin(a) * da, tv = Math.cos(a) * da;
          F.m4.makeRotationY(Math.atan2(hx * tu - hz * tv, hz * tu + hx * tv)).setPosition(x, H(x, z), z); F.dog.setMatrixAt(0, F.m4);
          F.sheep.instanceMatrix.needsUpdate = F.dog.instanceMatrix.needsUpdate = true;
        }
      }
    },
  };
}
