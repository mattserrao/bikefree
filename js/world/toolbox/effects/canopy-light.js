// The canopy sky light effect: the forest floor sees less of the sky the more crowns stand over it
// (toolbox/atmosphere/canopy-light.js — a geometric-optical gap model, exp(−k × crown cover)). It reads the world's tree
// engine(s), redraws its 3.8 km gap map as the camera moves on (or the trees change), and turns the shared uniforms on.
// Drawn by every material the baked lighting patches (a map with baked light: CNY first — user, 3 Dec 2026).
// Options: { k: .9 (how fast the light falls with cover), strength: .85 (0–1), floor: .32 (the least sky light left) }.
import { CanopyLight } from '../atmosphere/canopy-light.js';

const REDRAW_S = 4;   // s: at most one redraw this often for trees that changed (tiles streaming in while riding)

export const canopyLight = {
  install(world, opts = {}) {
    const light = new CanopyLight({ k: opts.k ?? .9, strength: opts.strength ?? .85, floor: opts.floor ?? .32 });
    light.attach();
    const engines = () => {
      const out = [world.city?.forest, world.forest, world.terrain?._te];
      if (world.areas) for (const a of world.areas.values()) out.push(a.terrain?._te);
      return [...new Set(out.filter((e) => e && e.crownDiscs))];
    };
    const crowns = function* (x, z, R) { for (const e of engines()) yield* e.crownDiscs(x, z, R); };
    let version = -1, lastDraw = -1e9;
    world.canopyLight = light;
    return {
      tick(t) {
        if (!world.camera) return;
        const v = engines().reduce((a, e) => a + (e.tileVersion || 0), 0);
        if (v !== version && t - lastDraw > REDRAW_S) { version = v; lastDraw = t; light.dirty = true; }
        light.update(world.camera, crowns, world._preload ? 12 : world.qualityKey === 'low' ? .8 : 1.5);
      },
      prepare() { if (world.camera) light.flush(world.camera, crowns); },
      setVisible(v) { light.setVisible(v); },
      dispose() { light.dispose(); if (world.canopyLight === light) world.canopyLight = null; },
    };
  },
};
