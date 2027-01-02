// The scene for a compiled route: a region row's base (plants, houses, colours) plus what this line's own survey asks for: road zones by the map's tags, tunnels and
// bridges, lakes, the light, and the dressing (town boards from the map's names, sights from its peaks, climbs, race day at start, finish and tops).
// Everything placed comes from the toolbox; nothing here knows a route id.
import { hv } from './geo.js';

export const WORLD_V = 1;
const LINES = { FR: 'france', MC: 'france', IT: 'italy', SM: 'italy', ES: 'spain', PT: 'spain', AD: 'spain', GR: 'greece', CY: 'greece', TR: 'greece', CH: 'switzerland', LI: 'switzerland', AT: 'austria', DE: 'austria', CZ: 'austria', PL: 'austria', SK: 'austria', HU: 'austria', SI: 'austria', HR: 'montenegro', ME: 'montenegro', BA: 'montenegro', AL: 'montenegro', RS: 'romania', BG: 'romania', RO: 'romania', UA: 'romania',
  NO: 'norway', SE: 'iceland', DK: 'iceland', FI: 'iceland', IS: 'iceland', BE: 'belgium', NL: 'belgium', LU: 'belgium', GB: 'britain', IE: 'britain', IM: 'isleofman', US: 'usa', CA: 'canada', MX: 'mexico', GT: 'mexico', CR: 'mexico', CO: 'colombia', VE: 'colombia', EC: 'colombia', PE: 'peru', BO: 'bolivia', CL: 'chile', AR: 'argentina', BR: 'brazil', UY: 'argentina',
  MA: 'morocco', DZ: 'morocco', TN: 'morocco', EG: 'egypt', AE: 'emirates', OM: 'emirates', SA: 'emirates', KE: 'kenya', TZ: 'kenya', UG: 'kenya', RW: 'rwanda', ZA: 'southafrica', NA: 'southafrica', JP: 'japan', KR: 'japan', TW: 'taiwan', CN: 'taiwan', VN: 'vietnam', TH: 'vietnam', PH: 'vietnam', LK: 'srilanka', IN: 'pakistan', PK: 'pakistan', ID: 'srilanka', MY: 'srilanka', KG: 'kyrgyzstan', KZ: 'kyrgyzstan', AU: 'australia', NZ: 'newzealand' };
const MILES = /^(US|GB|IM)$/;
const WIDTH = { motorway: 7.4, trunk: 7.2, primary: 7, secondary: 6.6, tertiary: 6, unclassified: 5.2, residential: 5.4, living_street: 4.6, service: 4, track: 3.6, cycleway: 3, path: 2.6, footway: 2.6, pedestrian: 4 };
const ang = (a, b) => Math.abs(((a - b + 540) % 360) - 180);

/** Climbs worth a name on a board: at least 1 km at 3 % or more and 60 m of height. ele: metres per 10 m sample → [{ fromM, toM, gainM, grade }] */
export function findClimbs(ele) {
  const out = [], n = ele.length; let i = 0;
  while (i < n - 100) {
    if (ele[Math.min(n - 1, i + 50)] - ele[i] < 12) { i += 10; continue; }          // (not rising 2.4 % over the next 500 m)
    let top = i, j = i;
    while (j + 30 < n && ele[j + 30] - ele[j] > 4) { j += 10; if (ele[j] > ele[top]) top = j; }   // (goes on while 300 m ahead is 4 m higher)
    for (let q = j; q < Math.min(n, j + 40); q++) if (ele[q] > ele[top]) top = q;
    const gain = ele[top] - ele[i], len = (top - i) * 10;
    if (len >= 1000 && gain >= 60 && gain / len >= .03) out.push({ fromM: i * 10, toM: top * 10, gainM: Math.round(gain), grade: +(gain / len * 100).toFixed(1) });
    i = Math.max(top, i + 10);
  }
  return out;
}

/**
 * makeScene(base, ctx) → the scene (JSON; ground, places and far land are attached when it is handed to the engine)
 * base: a region row's file (js/compiler/regions/<row>.json) · ctx: { name, line, ele, survey, F, P, ground, pick: chooseRegion's answer, seed, dress: true, parts }
 */
export function makeScene(base, ctx) {
  const { name, line, ele, survey: S, F, P, ground, pick, seed = 1, dress = true } = ctx, n = line.length, END = (n - 1) * 10, country = F.admin.country || '', km = END / 1000;
  const names = F.admin.names || [], countryName = names.find((x) => x[0] === 2)?.[1] || '', stateName = names.find((x) => x[0] === 4)?.[1] || names.find((x) => x[0] === 3)?.[1] || '';
  const sc = structuredClone(base.scene), south = line[0][0] < 0;
  // the light: mid-morning, the sun well to one side of the way most of the ride goes, in the half of the sky it can stand in
  let hx = 0, hy = 0; for (let i = 0; i + 10 < n; i += 10) { const d = hv(line[i], line[i + 10]) || 1; hx += (line[i + 10][1] - line[i][1]) * Math.cos(line[i][0] * Math.PI / 180) * 111320 / d; hy += (line[i + 10][0] - line[i][0]) * 111320 / d; }
  const heading = (Math.atan2(hx, hy) * 180 / Math.PI + 360) % 360, sunAz = (south ? [70, 40, 0, 320, 290] : [110, 140, 180, 220, 250]).map((a) => [Math.abs(ang(a, heading) - 115), a]).sort((a, b) => a[0] - b[0])[0][1];
  const elev = Math.max(24, Math.min(46, 62 - Math.abs(line[0][0]) * .55)), time = sunAz > 180 || (south && sunAz > 270) ? 'afternoon' : 'morning';
  // road zones: one for each run of kilometres with the same kind of road
  const z0 = base.road.zone || {}, zones = [];
  S.km.forEach((k, i) => {
    const w = WIDTH[k.highwayMain] || 5.6, kind = k.roadKind, last = zones[zones.length - 1];
    const z = kind === 'gravel' || kind === 'dirt' ? { surface: 'tierra', edges: false, centre: 0, tone: kind === 'dirt' ? .9 : .98, warm: .04, pavedM: Math.min(5.6, Math.max(3.6, w)) }
      : kind === 'cyclepath' ? { surface: z0.surface || 'worn', tone: (z0.tone || 1.05) * 1.04, warm: z0.warm ?? .02, pavedM: 3.2, centre: 0, edges: false, patches: .05 }
        : { surface: z0.surface || 'worn', tone: z0.tone ?? 1.08, warm: z0.warm ?? .02, pavedM: +Math.min(7.2, Math.max(4.6, w)).toFixed(1), centre: w >= 5.6 ? .95 : 0, patches: z0.patches ?? .12 };
    const key = JSON.stringify(z);
    if (last && last.key === key) last.toM = Math.min(END, (i + 1) * 1000); else zones.push({ key, fromM: i * 1000, toM: Math.min(END, (i + 1) * 1000), ...z });
  });
  zones.forEach((z) => delete z.key); if (zones.length) zones[zones.length - 1].toM = END;
  // tunnels the map marks on our road (30 m and more)
  const tunnels = []; for (let i = 0; i < n; i++) { const t = S.tags[i]; if (!(t?.tunnel && t.tunnel !== 'no')) continue; let j = i; while (j + 1 < n && S.tags[j + 1]?.tunnel && S.tags[j + 1].tunnel !== 'no') j++; if ((j - i) * 10 >= 30) tunnels.push({ ...(t.name ? { name: t.name } : {}), fromM: i * 10, toM: j * 10 + 10 }); i = j; }
  const climbs = findClimbs(ele), units = MILES.test(country) ? 'mi' : base.units === 'mi' ? 'km' : base.units || 'km';
  const towns = F.points.filter((p) => p.tags.place && p.tags.name).map((p) => ({ name: p.tags['name:en'] && !/[a-z]/i.test(p.tags.name) ? p.tags['name:en'] : p.tags.name, kind: p.tags.place, lat: p.lat, lon: p.lon }));
  const here = towns.length ? towns.map((t) => [Math.min(hv([t.lat, t.lon], line[0]), hv([t.lat, t.lon], line[n >> 1])), t]).sort((a, b) => a[0] - b[0])[0][1].name : '';
  Object.assign(sc, {
    format: 'bikefree-scene-1', title: name, region: [stateName || here, countryName].filter(Boolean).join(', ') || 'Your own route', seed,
    description: `Built from your GPX: ${km.toFixed(1)} km${here ? ' near ' + here : ''}. Houses, trees and road from the ${pick.row?.id || 'plain'} set (${pick.level === 'own' ? 'made for this region' : pick.level === 'family' ? 'a neighbouring region of the same family' : 'the plain set for this kind of country'}).`,
    terrain: 'real-mountain', sea: false, realHorizon: false, reflectorPosts: false, switchbacks: false, placeTrim: true, coastRocks: false,
    groundMesh: { fineCells: 32, easeM: [8, 28], fineRoad: true }, roadAlign: { turns: { minRadiusM: 11, maxShiftM: 5, marginM: 25 } }, roadStub: { lengthM: 4, markings: 'none' },
    places: { trimM: 5.6, buildingsM: 250 },
    timeOfDay: time, lighting: { baked: time, sun: { elev: Math.round(elev), az: sunAz }, windowM: 5000, tune: { exposure: 1.1, top: '#2468bc', horizon: '#d3e3f0', sun: '#fff4e2', hemiSky: '#eceff4', hemiGround: '#a39c8c', hemiI: 1.3, sunI: 1.2 } },
    effects: { canopyShade: {}, grade: { saturation: 1.1, contrast: .08, warm: .05, lift: .02, sun: 1.1, sky: 1.02 } },
    weather: { presets: ['clear', 'clouds', 'rain'], labels: { clear: 'Clear', clouds: 'Clouds', rain: 'Rain' } },
    verge: { markers: { units, climbs: climbs.map((c, i) => ({ name: c.name || `Climb ${i + 1}`, fromM: c.fromM, toM: c.toM })) }, poles: [], posts: [], debris: [], reachM: 1300, rails: false },
    mountainRoad: { tunnels, waterfalls: [], guardwalls: [] }, bridges: [], signs: [], lookouts: [], place: [], boards: [], paving: [], frontRow: { sets: [] },
    cables: { lifts: false, power: (P.power || []).length > 0, reachM: 4000 }, farLand: { nearM: 8200, holeM: 5200, visibilityM: 120000 }, water: { lakeReachM: 6000 },
    road: { markings: base.road.markings || 'fr', surface: zones[0]?.surface || 'worn', ...(base.road.soil ? { soil: base.road.soil } : {}), ...(LINES[country] ? { country: LINES[country] } : {}), zones },
    finishView: { coastM: 24, brakeMps2: 3.4, side: 'left', pushM: 9, liftM: 9, pitchDeg: 2, arcM: 8, arcUpM: 4 }, preview: { positionM: Math.round(END / 2), camera: 'chase' },
    engine: { ...base.engine, cardsM: base.engine.cardsM ?? 800 },
    compiled: { worldV: WORLD_V, region: pick.row?.id || null, level: pick.level, family: pick.family || null, biome: pick.biome, credit: 'Map data © OpenStreetMap contributors (ODbL). Heights: AWS Terrain Tiles.' },
  });
  if (sc.homes) sc.homes = { ...sc.homes, map: true, seed: seed % 1000 };
  sc.life = { kit: 'wildlife', ravens: 2, eagles: 1, ...(sc.life || {}) };
  if (!dress) return sc;

  // ---- the dressing ----
  const board = base.board, style = { style: board };
  const idxTown = towns.map((t) => { let best = Infinity, at = 0; for (let i = 0; i < n; i += 5) { const d = hv([t.lat, t.lon], line[i]); if (d < best) { best = d; at = i; } } return { ...t, d: best, s: at * 10 }; }).filter((t) => t.d < (t.kind === 'hamlet' ? 250 : /village|suburb|neighbourhood/.test(t.kind) ? 600 : 1200));
  // a town's board where its houses begin: the first kilometre-stretch with buildings before its centre
  const used = []; sc.compiled.towns = [];
  for (const t of idxTown.sort((a, b) => a.s - b.s)) {
    let s = t.s; const from = Math.max(0, t.s - 900); const firsts = (P.buildings || []).filter((b) => b[7] >= from && b[7] <= t.s && b[8] < 60).map((b) => b[7]); if (firsts.length >= 4) s = Math.max(from, firsts.sort((a, b) => a - b)[Math.min(2, firsts.length - 1)] - 40);
    s = Math.max(40, Math.min(END - 40, Math.round(s / 10) * 10)); if (used.some((u) => Math.abs(u - s) < 400)) continue; used.push(s);
    sc.boards.push({ atM: s, kind: 'town', ...style, title: t.name, lines: [], front: true }); sc.compiled.towns.push({ name: t.name, atM: s, kind: t.kind });
  }
  sc.boards.unshift({ atM: 60, kind: 'info', ...style, title: name.slice(0, 28), lines: [`${units === 'mi' ? (km * .621).toFixed(1) + ' mi' : km.toFixed(1) + ' km'}`], side: 'right', front: true });
  // sights: the map's named peaks that stand well above the road, the highest first
  const top = Math.max(...ele), peaks = F.points.filter((p) => /^(peak|volcano)$/.test(p.tags.natural || '') && p.tags.name && parseFloat(p.tags.ele) > 0).map((p) => ({ name: p.tags['name:en'] || p.tags.name, lat: p.lat, lon: p.lon, topM: parseFloat(p.tags.ele) })).filter((p) => p.topM > top - 150 || p.topM > ele[0] + 500).sort((a, b) => b.topM - a.topM).slice(0, 4);
  sc.sights = peaks.map((p) => ({ ...p, wideM: 900 }));
  // a pass or summit on the road itself gets a col board; a climb takes its name
  for (const p of F.points.filter((q) => q.tags.mountain_pass === 'yes' && q.tags.name)) { let best = Infinity, at = 0; for (let i = 0; i < n; i += 3) { const d = hv([p.lat, p.lon], line[i]); if (d < best) { best = d; at = i; } } if (best > 200) continue; const c = climbs.find((q) => Math.abs(q.toM - at * 10) < 800); if (c) c.name = p.tags.name; sc.boards.push({ atM: Math.max(60, Math.min(END - 40, at * 10)), kind: 'col', ...style, title: p.tags.name, alt: Math.round(parseFloat(p.tags.ele) || ele[at]), lines: [], side: 'left', front: true }); }
  sc.verge.markers.climbs = climbs.map((c, i) => ({ name: c.name || (sc.compiled.towns.find((t) => Math.abs(t.atM - c.toM) < 1500)?.name) || `Climb ${i + 1}`, fromM: c.fromM, toM: c.toM }));
  // race day: small crowds at the start, the finish and the tops of climbs; barriers, arches and km-to-go boards
  const FIN = END - 60, R = base.race || {}, crowd = [[0, 164, .5, 2, .85, 'Start'], ...climbs.filter((c) => c.toM > 600 && c.toM < END - 900).map((c, i) => [c.toM - 130, c.toM + 34, .4, 2, .88, sc.verge.markers.climbs[climbs.indexOf(c)]?.name || `Top ${i + 1}`]), [Math.max(170, END - 280), END, 1.1, 3, .96, 'Finish']];
  sc.raceDay = { crowd: crowd.map(([a, b, perM, rows, cheer, nm]) => ({ fromM: Math.round(a), toM: Math.round(b), perM, rows, flags: .1, orange: .12, cheer, name: nm, bankM: 1 })), noCrowd: [], barriers: [{ fromM: 0, toM: Math.min(260, END / 4) }, { fromM: Math.max(END / 2, FIN - 500), toM: END }],
    kom: climbs.filter((c) => c.toM < END - 500).map((c) => ({ atM: c.toM, title: sc.verge.markers.climbs[climbs.indexOf(c)].name })), startM: 30, kmToGo: [10, 5, 4, 3, 2].filter((k) => k * 1000 < END - 500), flammeRouge: END > 2500, finishM: FIN, helicopter: false,
    labels: R.labels || { finish: 'FINISH', flamme: 'LAST KM', km: '{n} KM TO GO', start: 'START' }, flags: R.flags || [], spray: true, paintSeed: seed, paintInks: ['#f4f2ea', '#f4f2ea', '#f2c418', '#f4f2ea'], paintLogos: ['heart', 'star', 'bike', 'hearts'], paintClean: true,
    fanShirts: R.fanShirts || ['#1f5fa8', '#c8102e', '#f2efe6', '#f7d417'], paintWords: (R.paintWords || ['ALLEZ!', 'GO GO GO', 'VAMOS']).filter((w) => !/FORZA ITALIA/i.test(w)).slice(0, 12),
    paint: crowd.map(([a, b]) => ({ fromM: Math.round(a), toM: Math.round(b), perKm: 28, words: .85 })), bankM: 1 };
  sc.paving = [{ fromM: 0, toM: 120, reachM: 11, color: '#a8a090', pattern: 'slab' }, { fromM: END - 140, toM: END, reachM: 13, color: '#a8a090', pattern: 'slab' }];
  void ground;
  return sc;
}
