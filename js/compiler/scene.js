// The scene for a compiled route: a region row's base (plants, houses, colours) plus what this line's own survey asks for: road zones by the map's tags, tunnels and
// bridges, lakes, the light, and the dressing (town boards from the map's names, sights from its peaks, climbs, race day at start, finish and tops).
// Everything placed comes from the toolbox; nothing here knows a route id.
import { hv } from './geo.js';
import { roadKind } from './survey.js';
import { mouths } from './osm.js';

export const WORLD_V = 2;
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
// Race-day words and flags by country, for a place whose houses come from a neighbour's set or the floor: the donor route's words are its own country's
// (a Moroccan donor must not write ARRIVÉE over a finish in Rajasthan). A region with its own set keeps its donor's words, which are richer.
const L = (finish, flamme, km, start, ...words) => ({ labels: { finish, flamme, km, start }, paintWords: words });
const WORDS = {
  en: L('FINISH', 'LAST KM', '{n} KM TO GO', 'START', 'GO GO GO!', 'YOU GOT THIS', 'DIG DEEP', 'ALMOST THERE', 'KEEP GOING', 'NICE ONE', 'UP UP UP'),
  de: L('ZIEL', 'LETZTER KM', 'NOCH {n} KM', 'START', 'HOPP HOPP!', 'AUF GEHT’S', 'WEITER SO', 'GLEICH DA', 'SUPER!', 'QUÄL DICH', 'KETTE RECHTS'),
  pl: L('META', 'OSTATNI KM', 'DO METY {n} KM', 'START', 'DAWAJ!', 'DALEJ DALEJ', 'BRAWO', 'JESZCZE TROCHĘ', 'DASZ RADĘ', 'GAZU!'),
  es: L('META', 'ÚLTIMO KM', '{n} KM A META', 'SALIDA', '¡VAMOS!', '¡DALE!', 'FUERZA', '¡ARRIBA!', 'SÍ SE PUEDE', '¡ÓRALE!', 'YA FALTA POCO'),
  tr: L('FİNİŞ', 'SON KM', 'SON {n} KM', 'START', 'HAYDİ!', 'BASTIR', 'HADİ HADİ', 'AZ KALDI', 'BRAVO', 'DEVAM'),
  ko: L('FINISH', 'LAST KM', '{n} KM', 'START', '화이팅!', '힘내라', '가자 가자', '조금만 더', '파이팅', '달려라'),
  zh: L('终点', '最后一公里', '还有 {n} 公里', '起点', '加油!', '加油加油', '坚持住', '快到了', '冲啊'),
  ja: L('FINISH', 'LAST KM', 'あと {n} KM', 'START', 'がんばれ!', 'ファイト', 'もう少し', 'いけいけ'),
  id: L('FINIS', 'KM TERAKHIR', '{n} KM LAGI', 'START', 'AYO AYO!', 'SEMANGAT', 'TERUS!', 'SEDIKIT LAGI', 'HEBAT', 'GAS!'),
  th: L('FINISH', 'LAST KM', '{n} KM', 'START', 'สู้ ๆ!', 'ไปเลย', 'อีกนิดเดียว', 'GO GO GO'),
  hi: L('FINISH', 'LAST KM', '{n} KM TO GO', 'START', 'CHALO CHALO!', 'SHABASH', 'AUR TEZ', 'BAS THODA AUR', 'GO GO GO', 'JEETEGA'),
  fr: L('ARRIVÉE', 'FLAMME ROUGE', 'ARRIVÉE {n} KM', 'DÉPART', 'ALLEZ !', 'ALLEZ ALLEZ', 'COURAGE', 'HOP HOP HOP', 'VAS-Y !', 'À FOND'),
  it: L('ARRIVO', 'ULTIMO KM', '{n} KM', 'PARTENZA', 'FORZA!', 'DAI DAI DAI', 'VAI VAI', 'GRINTA', 'BRAVO', 'TIENI DURO'),
  pt: L('META', 'ÚLTIMO KM', 'FALTAM {n} KM', 'PARTIDA', 'FORÇA!', 'VAI VAI', 'BORA!', 'FALTA POUCO', 'BOA!'),
  nl: L('FINISH', 'LAATSTE KM', 'NOG {n} KM', 'START', 'HUP HUP!', 'KOM OP', 'ZET ’M OP', 'BIJNA', 'DOORGAAN', 'KOPPIE ERBIJ'),
  sv: L('MÅL', 'SISTA KM', '{n} KM KVAR', 'START', 'HEJA HEJA!', 'KOM IGEN', 'KÄMPA', 'SNART FRAMME', 'BRA JOBBAT'),
};
const TONGUE = { de: 'DE AT CH LI', pl: 'PL', es: 'ES MX GT HN SV NI CR PA CO PE BO EC VE AR CL UY PY CU DO', tr: 'TR', ko: 'KR', zh: 'CN TW HK', ja: 'JP', id: 'ID MY', th: 'TH', hi: 'IN', fr: 'FR BE MC MA DZ TN', it: 'IT SM', pt: 'PT BR', nl: 'NL', sv: 'SE NO DK FI' };
const STRIPES = { DE: ['h', '#000000', '#dd0000', '#ffce00'], PL: ['h', '#f4f5f0', '#dc143c'], ID: ['h', '#ce1126', '#f4f5f0'], IN: ['h', '#ff9933', '#f4f5f0', '#138808'], MX: ['v', '#006847', '#f4f5f0', '#ce1126'], NL: ['h', '#ae1c28', '#f4f5f0', '#21468b'], AT: ['h', '#ed2939', '#f4f5f0', '#ed2939'],
  TH: ['h', '#a51931', '#f4f5f0', '#2d2a4a', '#f4f5f0', '#a51931'], TR: ['h', '#e30a17'], CN: ['h', '#de2910'], IE: ['v', '#169b62', '#f4f5f0', '#ff883e'], IT: ['v', '#009246', '#f4f5f0', '#ce2b37'], FR: ['v', '#22408c', '#f4f5f0', '#c8283a'], ES: ['h', '#aa151b', '#f1bf00', '#aa151b'], CO: ['h', '#fcd116', '#fcd116', '#003893', '#ce1126'], HU: ['h', '#ce2939', '#f4f5f0', '#477050'], CZ: ['h', '#f4f5f0', '#d7141a'], RO: ['v', '#002b7f', '#fcd116', '#ce1126'], US: ['us'] };
const pick_ = (o, keys) => Object.fromEntries(keys.filter((k) => o[k] !== undefined).map((k) => [k, o[k]]));
/** race words and flags for a country, or null where the table has neither (the donor's stand) */
export function wordsOf(country) {
  const t = Object.entries(TONGUE).find(([, c]) => c.split(' ').includes(country))?.[0] || (/^(US|GB|IE|AU|NZ|CA|ZA|KE|SG|PH)$/.test(country) ? 'en' : null);
  return t || STRIPES[country] ? { ...(WORDS[t] || WORDS.en), flags: STRIPES[country] ? [STRIPES[country]] : [], tongue: t || 'en' } : null;
}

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
  // (dropM: a building of the map that no model of the set fits is left out near the road, where its plain block would show; far off it stays and fills the town)
  if (ctx.seaCells > 150) sc.sea = true;   // (a coast road: the sea is drawn, whatever the donor route had; 150 cells are 6 hectares of it)
  if (sc.homes) sc.homes = { ...sc.homes, map: true, dropM: 55, seed: seed % 1000 };
  // ---- the everyday parts, each from the map's own tags (and only where the toolbox has the part: ctx.parts)
  const parts = ctx.parts || {}, LEFT = /^(GB|IE|IM|JP|AU|NZ|IN|PK|LK|BD|NP|ZA|KE|TZ|UG|NA|BW|TH|ID|MY|SG|HK|CY|MT|JM)$/.test(country), widthAt = (s) => (zones.find((z) => s >= z.fromM && s <= z.toM)?.pavedM ?? 6);
  const runs = (test, minM, joinM = 0) => { const out = []; for (let i = 0; i < n; i++) { if (!test(S.tags[i], i)) continue; let j = i; while (j + 1 < n && test(S.tags[j + 1], j + 1)) j++; const last = out[out.length - 1]; if (last && i * 10 - last[1] <= joinM) last[1] = j * 10 + 10; else out.push([i * 10, Math.min(END, j * 10 + 10)]); i = j; } return out.filter(([a, b]) => b - a >= minM); };
  const onDeck = (t) => !!t && ((t.bridge && t.bridge !== 'no') || (t.tunnel && t.tunnel !== 'no'));
  // our road on a bridge (20 m and more): the toolbox's own span
  sc.bridges = runs((t) => !!t?.bridge && t.bridge !== 'no', 20, 10).map(([a, b]) => ({ fromM: Math.max(10, a - 4), toM: Math.min(END - 10, b + 4), ...(S.tags[Math.round((a + b) / 20)]?.name ? { name: S.tags[Math.round((a + b) / 20)].name } : {}), joined: true }));
  if (parts.median) sc.median = runs((t) => roadKind(t) === 'dual' && !onDeck(t), 200, 80).map(([a, b]) => { const t = S.tags[Math.round((a + b) / 20)] || {}; return { fromM: a, toM: b, side: LEFT ? 'right' : 'left', edgeM: +(Math.max(widthAt(a), widthAt((a + b) / 2), widthAt(b)) / 2 + .15).toFixed(2), kind: /^(motorway|trunk)/.test(t.highway) ? 'barrier' : 'grass', widthM: /^(motorway|trunk)/.test(t.highway) ? 3 : 2.4 }; });
  if (parts.bikePath) { const spans = runs((t) => roadKind(t) === 'cyclepath', 200, 60).map(([a, b]) => ({ fromM: a, toM: b, widthM: 3.2 })); if (spans.length) { sc.bikePath = { spans, gatesAt: (S.gates || []).filter((g) => g > 30 && g < END - 30), everyM: 1000, benchM: 1400 }; const keep = []; let at = 0; for (const p of spans) { if (p.fromM > at) keep.push([at, p.fromM]); at = p.toM; } if (at < END) keep.push([at, END]); sc.road.narrow = { k: .52, keep, easeM: 40 }; } }   // (a path is one lane wide: the toolbox's own narrow road)
  const free = (s, m) => s > m && s < END - m && !sc.bridges.some((b) => s > b.fromM - 30 && s < b.toM + 30) && !tunnels.some((t) => s > t.fromM - 30 && s < t.toM + 30);
  if (parts.underpass) sc.underpasses = (S.marks || []).filter((m) => m.kind === 'underpass' && free(m.s, 40)).map((m) => ({ atM: m.s, angleDeg: Math.max(-40, Math.min(40, m.deg)), kind: m.tags.railway ? 'rail' : 'road', openM: +(widthAt(m.s) + 4.5).toFixed(1), ...(m.tags.railway ? {} : { widthM: /^(motorway|trunk)/.test(m.tags.highway || '') ? 14 : 9 }) }));
  if (parts.levelCrossing) sc.levelCrossings = (S.marks || []).filter((m) => m.kind === 'levelCrossing' && free(m.s, 40)).map((m) => ({ atM: m.s, angleDeg: Math.max(-50, Math.min(50, m.deg)), tracks: Math.min(2, parseInt(m.tags.tracks) || 1), edgeM: +(widthAt(m.s) / 2).toFixed(2), gates: m.tags.railway !== 'tram' }));
  // marsh the map names, by 100 m of road and side: where two thirds of the ground 20 to 80 m out is wetland
  if (parts.wetland && P.extra) {
    const L = P.landcover, wet = P.extra.otherNames.indexOf('wetland'), spans = [];
    if (wet > 0) for (const sd of [-1, 1]) { let open = null; for (let i = 0; i + 10 <= n; i += 10) { let hit = 0, all = 0; for (let k = i; k < i + 10; k += 2) { const a = line[Math.max(0, k - 1)], b = line[Math.min(n - 1, k + 1)], hx = (b[1] - a[1]) * L.mlon, hy = (b[0] - a[0]) * L.mlat, hl = Math.hypot(hx, hy) || 1; for (const off of [20, 40, 60, 80]) { const x = Math.floor((line[k][1] - L.west) * L.mlon / L.cellM + sd * (hy / hl) * off / L.cellM), y = Math.floor((L.north - line[k][0]) * L.mlat / L.cellM + sd * (hx / hl) * off / L.cellM); all++; if (x >= 0 && y >= 0 && x < L.nx && y < L.ny && P.extra.other[y * L.nx + x] === wet) hit++; } } const on = hit / all > .6; if (on && !open) open = { fromM: i * 10, toM: i * 10 + 100, side: sd < 0 ? 'left' : 'right', offM: [+(widthAt(i * 10) / 2 + 5).toFixed(1), 85] }; else if (on) open.toM = i * 10 + 100; else if (open) { spans.push(open); open = null; } } if (open) { open.toM = Math.min(END, open.toM); spans.push(open); } }
    if (spans.length) sc.wetland = { spans, pools: .3, reeds: 3, seed: seed % 997 };
  }
  // farmland beside the road, where the map has it: the set's own fields, by 100 m and side, on the longest few stretches (fields are many pieces: at most 5 km of them)
  if (P.extra && sc.homes) {
    const L = P.landcover, spans = [];
    for (const sd of [-1, 1]) { let open = null; for (let i = 0; i + 10 <= n; i += 10) { let hit = 0, all = 0; for (let k = i; k < i + 10; k += 3) { const a = line[Math.max(0, k - 1)], b = line[Math.min(n - 1, k + 1)], hx = (b[1] - a[1]) * L.mlon, hy = (b[0] - a[0]) * L.mlat, hl = Math.hypot(hx, hy) || 1; for (const off of [20, 40, 60]) { const x = Math.floor((line[k][1] - L.west) * L.mlon / L.cellM + sd * (hy / hl) * off / L.cellM), y = Math.floor((L.north - line[k][0]) * L.mlat / L.cellM + sd * (hx / hl) * off / L.cellM); all++; const c = x >= 0 && y >= 0 && x < L.nx && y < L.ny ? L.h[y * L.nx + x] : 0; if ((c === 5 || c === 12) && !P.extra.other[y * L.nx + x]) hit++; } } const on = hit / all > .75 && Math.abs(ele[Math.min(n - 1, i + 10)] - ele[i]) < 6; if (on && !open) open = { fromM: i * 10 + 10, toM: i * 10 + 100, side: sd < 0 ? 'left' : 'right' }; else if (on) open.toM = i * 10 + 100; else if (open) { spans.push(open); open = null; } } if (open) spans.push(open); }
    let budget = 5000; const fields = [];
    for (const f of spans.filter((f) => f.toM - f.fromM >= 200 && f.fromM > 300 && f.toM < END - 300).sort((a, b) => (b.toM - b.fromM) - (a.toM - a.fromM))) { const len = Math.min(f.toM - f.fromM, 600, budget); if (len < 200) break; budget -= len; fields.push({ fromM: f.fromM, toM: f.fromM + len, side: f.side, offM: [+(widthAt(f.fromM) / 2 + 6).toFixed(1), 46] }); }
    if (fields.length) sc.homes = { ...sc.homes, fields: fields.sort((a, b) => a.fromM - b.fromM) };
  }
  // the edge of a town: works, depots and shops of the map take the everyday kit's halls
  if (parts.edge && S.km.some((k) => k.settlement === 'edge' || k.settlement === 'industrial')) sc.homes = { ...sc.homes, halls: true };
  // side-road mouths: the junctions the map has on our road (not on decks, medians or paths, not at the start and finish, and not a field track every few metres: 40 a route at most, the larger roads first)
  if (parts.sideRoads && F.roads) {
    const rank = (t) => ['primary', 'secondary', 'tertiary', 'unclassified', 'residential', 'living_street', 'service', 'track'].indexOf((t.highway || '').replace('_link', '')), busy = (a) => (sc.median || []).some((m) => a > m.fromM - 20 && a < m.toM + 20) || (sc.bikePath?.spans || []).some((m) => a > m.fromM - 10 && a < m.toM + 10) || (sc.underpasses || []).some((u) => Math.abs(u.atM - a) < 40) || (sc.levelCrossings || []).some((u) => Math.abs(u.atM - a) < 40);
    const all = mouths(line, F.roads).filter((m) => m.s > 180 && m.s < END - 260 && free(m.s, 25) && !onDeck(S.tags[Math.round(m.s / 10)]) && !busy(m.s)).sort((x, y) => rank(x.tags) - rank(y.tags)).slice(0, 40).sort((x, y) => x.s - y.s);
    sc.sideRoads = all.map((m) => { const hw = (m.tags.highway || '').replace('_link', ''), sf = m.tags.surface || '', surface = hw === 'track' || /gravel|unpaved|compacted|fine_gravel|pebble/.test(sf) ? 'gravel' : /dirt|earth|ground|sand|grass|mud/.test(sf) ? 'earth' : 'asphalt';
      return { atM: Math.round(m.s), side: m.side, angleDeg: m.deg, widthM: /primary|secondary/.test(hw) ? 6.5 : hw === 'tertiary' ? 5.6 : /service|track/.test(hw) ? 3.4 : 4.6, reachM: /service|track/.test(hw) ? 26 : 40, edgeM: +(widthAt(m.s) / 2 + .05).toFixed(2), surface }; });
  }
  sc.compiled.parts = Object.fromEntries(['median', 'underpasses', 'levelCrossings', 'bridges', 'sideRoads'].map((k) => [k, (sc[k] || []).length]).concat([['bikePath', sc.bikePath?.spans.length || 0], ['wetland', sc.wetland?.spans.length || 0], ['halls', sc.homes?.halls ? 1 : 0]]));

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
  const top = Math.max(...ele), peaks = F.points.filter((p) => /^(peak|volcano)$/.test(p.tags.natural || '') && p.tags.name && !/^[\d\s.,m]+$/.test(p.tags.name) && parseFloat(p.tags.ele) > 0).map((p) => ({ name: p.tags['name:en'] || p.tags.name, lat: p.lat, lon: p.lon, topM: parseFloat(p.tags.ele) })).filter((p) => p.topM > top - 150 || p.topM > ele[0] + 500).sort((a, b) => b.topM - a.topM).slice(0, 4);
  sc.sights = peaks.map((p) => ({ ...p, wideM: 900 }));
  // a pass or summit on the road itself gets a col board; a climb takes its name
  for (const p of F.points.filter((q) => q.tags.mountain_pass === 'yes' && q.tags.name)) { let best = Infinity, at = 0; for (let i = 0; i < n; i += 3) { const d = hv([p.lat, p.lon], line[i]); if (d < best) { best = d; at = i; } } if (best > 200) continue; const c = climbs.find((q) => Math.abs(q.toM - at * 10) < 800); if (c) c.name = p.tags.name; sc.boards.push({ atM: Math.max(60, Math.min(END - 40, at * 10)), kind: 'col', ...style, title: p.tags.name, alt: Math.round(parseFloat(p.tags.ele) || ele[at]), lines: [], side: 'left', front: true }); }
  sc.verge.markers.climbs = climbs.map((c, i) => ({ name: c.name || (sc.compiled.towns.find((t) => Math.abs(t.atM - c.toM) < 1500)?.name) || `Climb ${i + 1}`, fromM: c.fromM, toM: c.toM }));
  // race day: small crowds at the start, the finish and the tops of climbs; barriers, arches and km-to-go boards
  // (a neighbour's or a plain set: the country's own words and flag, or plain English with no flag, never the donor country's)
  const FIN = END - 60, R = pick.level === 'own' ? base.race || {} : { ...pick_(base.race || {}, ['fanShirts', 'hats', 'trousers']), ...(wordsOf(country) || { ...WORDS.en, flags: [] }) }, crowd = [[0, 164, .5, 2, .85, 'Start'], ...climbs.filter((c) => c.toM > 600 && c.toM < END - 900).map((c, i) => [c.toM - 130, c.toM + 34, .4, 2, .88, sc.verge.markers.climbs[climbs.indexOf(c)]?.name || `Top ${i + 1}`]), [Math.max(170, END - 280), END, 1.1, 3, .96, 'Finish']];
  sc.raceDay = { crowd: crowd.map(([a, b, perM, rows, cheer, nm]) => ({ fromM: Math.round(a), toM: Math.round(b), perM, rows, flags: .1, orange: .12, cheer, name: nm, bankM: 1 })), noCrowd: [], barriers: [{ fromM: 0, toM: Math.min(260, END / 4) }, { fromM: Math.max(END / 2, FIN - 500), toM: END }],
    kom: climbs.filter((c) => c.toM < END - 500).map((c) => ({ atM: c.toM, title: sc.verge.markers.climbs[climbs.indexOf(c)].name })), startM: 30, kmToGo: [10, 5, 4, 3, 2].filter((k) => k * 1000 < END - 500), flammeRouge: END > 2500, finishM: FIN, helicopter: false,
    labels: R.labels || { finish: 'FINISH', flamme: 'LAST KM', km: '{n} KM TO GO', start: 'START' }, flags: R.flags || [], spray: true, paintSeed: seed, paintInks: ['#f4f2ea', '#f4f2ea', '#f2c418', '#f4f2ea'], paintLogos: ['heart', 'star', 'bike', 'hearts'], paintClean: true,
    fanShirts: R.fanShirts || ['#1f5fa8', '#c8102e', '#f2efe6', '#f7d417'], paintWords: (R.paintWords || ['ALLEZ!', 'GO GO GO', 'VAMOS']).filter((w) => !/FORZA ITALIA/i.test(w)).slice(0, 12),
    paint: crowd.map(([a, b]) => ({ fromM: Math.round(a), toM: Math.round(b), perKm: 28, words: .85 })), bankM: 1 };
  // a village the map names but hardly draws (fewer than eight footprints near its name): the set's own houses along the road, its church or hall and a shop in the middle
  const nearCount = (s, r) => (P.buildings || []).reduce((c, b) => c + (Math.abs(b[7] - s) < r ? 1 : 0), 0), villages = [];
  for (const t of idxTown) { if (t.kind === 'suburb' || t.kind === 'neighbourhood' || t.d > 500 || nearCount(t.s, 400) >= 8) continue; const half = t.kind === 'hamlet' ? 110 : t.kind === 'village' ? 190 : 260, a = Math.max(200, t.s - half), b = Math.min(END - 320, t.s + half); if (b - a < 150 || villages.some((v) => a < v.toM + 200 && b > v.fromM - 200)) continue; villages.push({ fromM: Math.round(a), toM: Math.round(b), setbackM: 12, ...(t.kind !== 'hamlet' && base.centre?.length ? { centre: base.centre.slice(0, 2) } : {}) }); }
  if (villages.length && sc.homes) sc.homes = { ...sc.homes, villages };
  sc.compiled.villages = villages.length;
  // An old street: where the map's houses stand thick at the road itself (four and more within 25 m, in each 50 m, for 150 m and more), the row's own street kit closes
  // the road on both sides, as a built-in route's town does. Only for a region with a street kit of its own country (base.street); at most three streets and 1.2 km
  // a route (a street is the dearest thing a scene holds). The map's houses in the street give way to it.
  if (parts.streets && base.street?.kit && ctx.dress !== false) {
    const bins = new Uint16Array(Math.ceil(END / 50) + 1); for (const b of P.buildings || []) if (b[8] <= 25) bins[Math.min(bins.length - 1, Math.floor(b[7] / 50))]++;
    const cand = []; for (let i = 0; i < bins.length; i++) { if (bins[i] < 4) continue; let j = i; while (j + 1 < bins.length && bins[j + 1] >= 4) j++; cand.push([i * 50, (j + 1) * 50, bins.slice(i, j + 1).reduce((x, y) => x + y, 0)]); i = j; }
    const blocked = (a, b) => a < 200 || b > END - 280 || tunnels.some((t) => a < t.toM + 30 && b > t.fromM - 30) || (sc.bridges || []).some((t) => a < t.toM + 30 && b > t.fromM - 30) || (sc.median || []).some((t) => a < t.toM && b > t.fromM) || (sc.bikePath?.spans || []).some((t) => a < t.toM && b > t.fromM) || (sc.levelCrossings || []).some((u) => u.atM > a - 30 && u.atM < b + 30) || (sc.underpasses || []).some((u) => u.atM > a - 40 && u.atM < b + 40);
    const streets = []; let total = 0;
    for (const [a0, b0] of cand.filter(([a, b]) => b - a >= 150).sort((x, y) => y[2] - x[2])) { const a = Math.max(200, a0), b = Math.min(a + 450, b0, END - 280); if (b - a < 150 || blocked(a, b) || streets.length >= 3 || total + b - a > 1200 || streets.some((q) => a < q.toM + 60 && b > q.fromM - 60)) continue; streets.push({ fromM: a, toM: b, ...base.street.stretch }); total += b - a; }
    if (streets.length) {
      streets.sort((x, y) => x.fromM - y.fromM); sc.oldTown = { ...pick_(base.street, ['kit', 'trims', 'wear', 'walls']), seed: seed % 997, stretches: streets, thinShadow: true };
      if (P.buildings) P.buildings = P.buildings.filter((b) => !(b[8] <= 34 && streets.some((q) => b[7] > q.fromM - 12 && b[7] < q.toM + 12)));
      if (sc.sideRoads) sc.sideRoads = sc.sideRoads.filter((m) => !streets.some((q) => m.atM > q.fromM - 15 && m.atM < q.toM + 15));
    }
    sc.compiled.streets = streets.length;
  }
  // A farm on a long empty road: where the map has no building within 400 m for 3 km and more, and the land is open (not forest, bare rock or desert), a house and a barn
  // of the row's set stand back from the road about every 4 km. Not the rider's real farm: something to ride past where the map is blank. Off with dress: false.
  if (sc.homes && ctx.dress !== false && pick.biome !== 'desert') {
    const farms = [], woody = (q) => (q.cover.broadleaf || 0) + (q.cover.conifer || 0) + (q.cover.mixed || 0) + (q.cover.rock || 0) + (q.cover.water || 0), taken = (a) => (sc.homes.villages || []).some((v) => a > v.fromM - 400 && a < v.toM + 400) || tunnels.some((t) => a > t.fromM - 80 && a < t.toM + 80) || (sc.bridges || []).some((t) => a > t.fromM - 80 && a < t.toM + 80) || (sc.wetland?.spans || []).some((t) => a > t.fromM - 40 && a < t.toM + 40) || (sc.median || []).some((t) => a > t.fromM && a < t.toM);
    let run = 0; for (let k = 1; k < S.km.length - 1; k++) { const q = S.km[k]; if (q.buildings > 0 || woody(q) > .45 || q.roadKind === 'dual' || q.roadKind === 'cyclepath') { run = 0; continue; } run++; if (run >= 2 && (run - 2) % 4 === 0) { const a = q.fromM + 420; if (a < END - 500 && !taken(a) && nearCount(a, 400) === 0) farms.push({ fromM: a, toM: a + 70, setbackM: 26, sheds: 1 }); } }
    if (farms.length) { sc.homes = { ...sc.homes, villages: [...(sc.homes.villages || []), ...farms.slice(0, 8)].sort((x, y) => x.fromM - y.fromM) }; }
    sc.compiled.farms = Math.min(8, farms.length);
  }
  // an avenue of the region's trees for 180 m before each town's board, and on open stretches every 3 km or so: something to ride toward where little stands
  if (base.avenue?.length) {
    const rows = [], clear = (a, b) => a > 250 && b < END - 300 && !tunnels.some((t) => a < t.toM + 40 && b > t.fromM - 40) && !(sc.bridges || []).some((t) => a < t.toM + 40 && b > t.fromM - 40) && !(sc.median || []).some((t) => a < t.toM + 20 && b > t.fromM - 20) && !(sc.wetland?.spans || []).some((t) => a < t.toM && b > t.fromM) && !(sc.homes?.fields || []).some((t) => a < t.toM + 20 && b > t.fromM - 20) && !rows.some((r) => a < r.toM + 400 && b > r.fromM - 400);
    const add = (a, b) => { a = Math.round(a); b = Math.round(b); if (clear(a, b) && nearCount((a + b) / 2, (b - a) / 2 + 30) < 6) rows.push({ fromM: a, toM: b, lateralM: +(widthAt((a + b) / 2) / 2 + 3.6).toFixed(1), everyM: 13, species: base.avenue, gap: .06 }); };
    for (const t of sc.compiled.towns) add(t.atM - 230, t.atM - 40);
    for (let k = 1; k < S.km.length - 1; k += 3) { const q = S.km[k]; if (q.buildings < 4 && (q.cover.broadleaf || 0) + (q.cover.conifer || 0) + (q.cover.mixed || 0) < .35 && q.roadKind !== 'dual') add(q.fromM + 300, q.fromM + 620); }
    if (rows.length) sc.treeRows = rows;
  }
  // a minor road is a lane and a half wide, not seven metres: the toolbox's narrow road, where the map's own road is a small one (houses then stand back from it as they do in life)
  if (!sc.road.narrow) { const minor = runs((t) => !!t && /^(unclassified|residential|living_street|track|service|tertiary)$/.test(t.highway) && !(+t.lanes >= 2 && t.highway === 'tertiary'), 300, 100); if (minor.length) { const keep = []; let at = 0; for (const [a, b] of minor) { if (a > at) keep.push([at, a]); at = b; } if (at < END) keep.push([at, END]); sc.road.narrow = { k: .8, keep, easeM: 60 }; } }
  // City streets, the simple kind: where the map's houses stand thick at the road and no old street was laid (a town of a region without a street kit, or beyond
  // a route's three streets), the ground beside the road is a pavement out to the house fronts, with a town's kerbs and edge lines: the houses of the set then
  // stand on a street, not in a meadow. At most 4 km a route, the thickest stretches first.
  const walks = [];
  if (ctx.dress !== false) {
    const bins = new Uint16Array(Math.ceil(END / 50) + 1); for (const b of P.buildings || []) if (b[8] <= 25) bins[Math.min(bins.length - 1, Math.floor(b[7] / 50))]++;
    const cand = []; for (let i = 0; i < bins.length; i++) { if (bins[i] < 4) continue; let j = i; while (j + 1 < bins.length && bins[j + 1] >= 3) j++; cand.push([i * 50, (j + 1) * 50, bins.slice(i, j + 1).reduce((x, y) => x + y, 0) / (j + 1 - i)]); i = j; }
    const off = (a, b) => (sc.oldTown?.stretches || []).some((q) => a < q.toM + 20 && b > q.fromM - 20) || tunnels.some((t) => a < t.toM + 20 && b > t.fromM - 20) || (sc.bridges || []).some((t) => a < t.toM + 20 && b > t.fromM - 20) || (sc.median || []).some((t) => a < t.toM && b > t.fromM) || (sc.bikePath?.spans || []).some((t) => a < t.toM && b > t.fromM) || (sc.wetland?.spans || []).some((t) => a < t.toM && b > t.fromM);
    let total = 0; for (const [a0, b0] of cand.filter(([a, b]) => b - a >= 150).sort((x, y) => y[2] - x[2])) { const a = Math.max(130, a0), b = Math.min(END - 150, b0); if (b - a < 150 || off(a, b) || total + b - a > 4000) continue; walks.push({ fromM: a, toM: b, reachM: 9, color: '#9c968a', pattern: 'slab' }); total += b - a; }
    walks.sort((x, y) => x.fromM - y.fromM); sc.compiled.cityM = total;
  }
  sc.paving = [{ fromM: 0, toM: 120, reachM: 11, color: '#a8a090', pattern: 'slab' }, { fromM: END - 140, toM: END, reachM: 13, color: '#a8a090', pattern: 'slab' }, ...walks].sort((x, y) => x.fromM - y.fromM);
  void ground;
  return sc;
}
