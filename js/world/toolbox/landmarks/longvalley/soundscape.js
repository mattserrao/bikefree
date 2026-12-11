// Long Valley — the soundscape (11 Dec 2026; owner: "all four families, synthesized, positional … sparse and tasteful").
// Everything synthesised with Web Audio through the world-sound mixer (core/sound.js: quiet, Settings → World sounds); no
// audio files. Louder the nearer the source, panned to its side (the camera's right).
//
//   farm and animals   cowbells near the herds (soft random clanks), a sheep's or a goat's bleat now and then, a rooster
//                      near the farmsteads in the morning — the gorge's cows and the moor's flocks from the hero data, and
//                      the barns the city streams in round the rider (graph-city.js _animals keeps its herds near them)
//   coast and water    the surf under the cliffs and along the shores (a slow, uneven swell), gulls over the harbour and
//                      the headlands, water lapping in the harbour, at the locks and along the lake, the oasis and the
//                      tarn; the rush of the lock sluices and the falls
//   villages           the church bells on the hour (the ride's clock: its day runs dawn to night, 6:00 → 22:00; struck
//                      7 to 21), a fountain's trickle, a café's murmur in the village centres by day (the night market's
//                      in the evening), a cup's clink now and then
//   wind and nature    a wind bed that follows the shared gusts (atmosphere/wind.js bfWindAt at the camera; more on the
//                      heights), cicadas in the desert and the vineyards by day, birdsong in the woods by day (a dawn
//                      chorus), crickets in the fields and an owl in the woods at night
//
// The sources ({ kind, x, z, r, gain }) are built once in finish() into a coarse grid (SOUND_CELL_M): each frame reads the
// camera's one cell, keeps the loudest per kind and sets the loops; the land round the rider (woods, pasture, desert)
// and the nearby barns are sampled twice a second. Nothing plays while the ride is paused (the app's source: paused) —
// without worldSound.touch() the mixer fades out and suspends — nor once the map is gone (dispose: the loops stopped).
//
// [11 Dec, the other maps] The mixer loop, the synthesis and the pure parts are the toolbox's now (core/soundscape.js); the
// land round the rider and its barns are sampled as on every graph map (toolbox/life/sound-sources.js graphSampler). This
// file keeps Long Valley's own sources (build) and its rules (bells on the ride's clock, cowbells).
import { SourceGrid, resample, Soundscape, BASE_LOOPS, clockHour, KEY_HOUR } from '../../core/soundscape.js';
import { graphSampler } from '../../life/sound-sources.js';

export { SOUND_CELL_M, fall, windPush, windBedLevel, clockHour, KEY_HOUR, bellCount, bellsAt, hours, panOf, SourceGrid, resample } from '../../core/soundscape.js';

export function soundscapeModels(ctx) {
  const { local, host } = ctx;
  const grid = new SourceGrid();
  let ready = false, S = null;
  const W = () => host.world || null;
  function build() {
    const J = host.heroJson?.landmarks || [], P = (a) => local(a[0], a[1]);
    const of = (model) => J.filter((l) => l.model === model);
    const line = (pts, step, kind, r, gain = 1) => { for (const q of resample(pts, step)) grid.add(kind, q.x, q.z, r, gain); };
    // ---- coast and water
    for (const l of of('lv_coastcliffs')) {
      const coast = (l.coast || []).map(P); line(coast, 40, 'surf', 320);
      line(coast, 450, 'gulls', 380, .55);
      for (const f of l.fall || []) { const q = P(f); grid.add('sluice', q.x, q.z, 180, .8); }
    }
    for (const l of of('lv_desert')) {
      line((l.seaCliff || []).map((s) => P(s)), 40, 'surf', 300, .9);
      for (const b of l.basin || []) { const q = P(b); grid.add('lap', q.x, q.z, 50, .55); }
    }
    for (const l of of('lv_braise')) {
      const ring = (l.island || []).map(P); if (ring.length) ring.push(ring[0]);
      line(ring, 40, 'surf', 300, .9);
      for (const b of l.birds || []) { const q = P(b); grid.add('gulls', q.x, q.z, 350, .7); }
    }
    for (const l of of('lv_harbour')) {
      const c = P(l.center); grid.add('gulls', c.x, c.z, 700, 1);
      line((l.shore || []).map(P), 40, 'lap', 70, .85);
    }
    for (const l of of('lv_lighthouse')) { const c = P(l.center); grid.add('gulls', c.x, c.z, 500, .7); }
    for (const g of host.world?.json?.effects?.coastLife?.gulls || []) { const q = P(g); grid.add('gulls', q.x, q.z, 400, .8); }
    for (const l of of('lv_lake')) {
      for (const r of l.reeds || []) { const q = P(r); grid.add('lap', q.x, q.z, 80, .7); }
      for (const k of ['jetty', 'boathouse']) if (l[k]?.p) { const q = P(l[k].p); grid.add('lap', q.x, q.z, 60, .8); }
    }
    for (const l of of('lv_locks')) for (const lk of l.locks || []) {
      const pts = (lk.line || []).map(P); if (pts.length < 2) continue;
      const a = pts[0], b = pts[pts.length - 1];
      grid.add('sluice', (a.x + b.x) / 2, (a.z + b.z) / 2, 70, lk.keeper ? 1 : .8);
      for (const q of [a, b]) grid.add('lap', q.x, q.z, 55, .7);
    }
    for (const l of of('lv_gorge')) {
      for (const f of l.falls || []) { const q = P(f); grid.add('sluice', q.x, q.z, 140, .9); }
      if (l.tarn) { const q = P(l.tarn); grid.add('lap', q.x, q.z, 200, .45); }
      for (const c of l.cows || []) { const q = P(c); grid.add('cows', q.x, q.z, 260, Math.min(1, .5 + (c[2] || 6) / 18)); }
    }
    for (const l of of('lv_wall')) { const f = (l.fall || []).map(P); for (const q of [f[0], f[f.length - 1]]) if (q) grid.add('sluice', q.x, q.z, 160, .8); }
    // ---- farm and animals
    for (const l of of('lv_moor')) {
      for (const f of l.flocks || []) { if (!/sheep/i.test(f[2] || '')) continue; const q = P(f); grid.add('sheep', q.x, q.z, 260, Math.min(1, .5 + (f[3] || 8) / 20)); }
      if (l.farm) { const q = P(l.farm); grid.add('farm', q.x, q.z, 350); }
    }
    const placed = host.lvCountryPlaced || [];
    for (const [a, x, z] of placed) {
      if (/lv_cfarmbarn|lv_clongere|lv_cciderpress/.test(a)) grid.add('farm', x, z, 350);
      else if (a === 'lv_cvines') grid.add('vines', x, z, 120);
      else if (a === 'lv_clavoir') grid.add('fountain', x, z, 40, .8);
    }
    // ---- villages: the bells, the fountains, the cafés
    const bells = [];
    const bell = (x, z, f, gain = 1) => { if (bells.some((b) => Math.hypot(b.x - x, b.z - z) < 300)) return; bells.push({ x, z }); grid.add('bell', x, z, 1600, gain, { f }); };
    for (const l of of('lv_kerbrume')) {
      for (const p of l.pieces || []) {
        const q = P(p.p);
        if (/marien/.test(p.k)) bell(q.x, q.z, 262, 1);
        else if (/kirche/.test(p.k)) bell(q.x, q.z, 349, .8);
        else if (/brunnen/.test(p.k)) grid.add('fountain', q.x, q.z, 45);
      }
      for (const k of ['cafe', 'terraces']) for (const c of l[k] || []) { const q = P(c.p); grid.add('cafe', q.x, q.z, 70); }
      const c = P(l.center); grid.add('cafe', c.x, c.z, 220, .6);
    }
    for (const l of of('lv_village')) {
      const c = P(l.center); bell(c.x, c.z, 330, .9); grid.add('cafe', c.x, c.z, 110, .6);
      if (l.fountain?.p) { const q = P(l.fountain.p); grid.add('fountain', q.x, q.z, 45); grid.add('cafe', q.x, q.z, 90, .7); }   // (the square: its fountain)
    }
    for (const l of of('lv_pic')) for (const p of l.props || []) {
      if (p.k === 'fountain' || p.k === 'trough') { const q = P(p.at); grid.add('fountain', q.x, q.z, p.k === 'fountain' ? 45 : 30, p.k === 'fountain' ? 1 : .6); }
    }
    for (const l of of('lv_market')) { const c = P(l.center); grid.add('market', c.x, c.z, 150); }
    // the villages named on their entry boards: the middle of a name's boards
    const named = new Map();
    for (const l of of('lv_country')) for (const sg of l.signs || []) {
      if (sg.kind !== 'village' || !sg.p) continue;
      const q = P(sg.p), k = sg.lines?.[0] || '?', v = named.get(k) || { x: 0, z: 0, n: 0 };
      v.x += q.x; v.z += q.z; v.n++; named.set(k, v);
    }
    for (const v of named.values()) { const x = v.x / v.n, z = v.z / v.n; bell(x, z, 330, .9); grid.add('cafe', x, z, 110, .5); }
    for (const [a, x, z] of placed) {
      if (/lv_cchapel|lv_csailors_chapel/.test(a)) bell(x, z, 440, .7);
      else if (a === 'lv_cabbey') bell(x, z, 294, .9);
    }
    // ---- nature: the vineyards (the desert and the woods: sampled from the land as you ride)
    for (const l of of('lv_vineyards')) for (const p of l.plots || []) { const q = P(p.c); grid.add('vines', q.x, q.z, Math.max(p.w || 40, p.d || 40) / 2 + 100); }
    host.lvSoundStats = { sources: grid.count, cells: grid.cells.size, bells: bells.length }; host.lvSoundGrid = grid;   // (QC, tests)
  }

  return {
    models: {},
    finish() {
      if (!(host.heroJson?.landmarks || []).some((l) => /^lv_/.test(l.model))) return;   // (the other graph maps: their own, toolbox/life/map-life.js)
      try { build(); ready = true; } catch (err) { console.warn(`Long Valley soundscape: ${err.message}`); }
      S = new Soundscape({ grid, prefix: 'lv', loops: BASE_LOOPS, sample: graphSampler(host),
        hour: () => { const w = W(); return w?.rideDay?.f != null ? clockHour(w.rideDay.f) : KEY_HOUR[w?.timeKey] ?? 12.5; },
        paused: () => !!W()?.source?.()?.paused });
      host.own?.({ dispose: () => S?.dispose() });
    },
    setNight(v) { S?.setNight(v); },
    tick(time) { if (ready && host.camera) S.tick(time, host.camera); },
  };
}
