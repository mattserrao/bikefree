// Each map's timed segments and achievements (tools/segments/build_segments.mjs; 11 Dec 2026, map review): the climbs and
// sprints by road name (graph maps) or by outbound metres (scene routes), checked against the map's own heights by the
// generator (a climb that doesn't climb is dropped, with its reason), and the achievements from the map's own landmark data.
//
// Graph climb:  { name, roads: [regex…], near?: [lat, lon], radiusM?, foot?: [lat, lon] (which climb on the road: the one
//                 whose foot is nearest), minGain?, minAvg? }
// Graph sprint: { name, roads, lengthM, near?, radiusM? }   (the flattest, straightest window of that length on the road)
// Scene climb:  { name, fromM, toM, slackM? }   (outbound metres, rough: the foot and the top are found within slackM;
//                 fromM > toM: climbed on the way back)
// Scene sprint: { name, a, b, lengthM } | { name, near: [lat, lon], spanM, lengthM }
// Achievements: achievements(ctx) → [{ id, name, description, icon, criteria }], ctx.sets filled with the visit points.

const US = { kom: 'KOM', summit: 'SUMMIT', sprint: 'SPRINT', finish: 'FINISH' };
const FR = { kom: 'KOM', summit: 'SOMMET', sprint: 'SPRINT', finish: 'ARRIVÉE' };
const DE = { kom: 'KOM', summit: 'GIPFEL', sprint: 'SPRINT', finish: 'ZIEL' };
const EL = { kom: 'KOM', summit: 'ΚΟΡΥΦΗ', sprint: 'ΣΠΡΙΝΤ', finish: 'ΤΕΡΜΑ' };
const NZL = { kom: 'KOM', summit: 'SUMMIT', sprint: 'SPRINT', finish: 'FINISH' };
const NOR = { kom: 'KOM', summit: 'TOPPEN', sprint: 'SPURT', finish: 'MÅL' };
const CAPE = { kom: 'KOM', summit: 'SUMMIT', sprint: 'SPRINT', finish: 'FINISH' };
const ATLAS = { kom: 'GPM', summit: 'COL', sprint: 'SPRINT', finish: 'ARRIVÉE' };
const DACH = { kom: 'KOM', summit: 'GIPFEL', sprint: 'SPRINT', finish: 'ZIEL' };
const LEMAN = { kom: 'KOM', summit: 'SOMMET', sprint: 'SPRINT', finish: 'ARRIVÉE' };
const JA = { kom: '山岳賞', summit: '頂上', sprint: 'スプリント', finish: 'フィニッシュ' };
const ES = { kom: 'GPM', summit: 'CUMBRE', sprint: 'EMBALAJE', finish: 'META' };
const MISR = { kom: 'ملك الجبل', summit: 'القمة', sprint: 'سباق السرعة', finish: 'النهاية' };   // [cairo, 25 Dec 2026] king of the mountain, the summit, sprint, the finish
const NLB = { kom: 'KOM', summit: 'TOP', sprint: 'SPRINT', finish: 'AANKOMST' };   // [new routes] Flanders
const ROB = { kom: 'KOM', summit: 'VÂRF', sprint: 'SPRINT', finish: 'SOSIRE' };   // [new routes] Romania
const IT = { kom: 'GPM', summit: 'CIMA', sprint: 'VOLATA', finish: 'ARRIVO' };   // [italy] (GPM: gran premio della montagna)   // [km18, 12 Dec] (GPM: gran premio de montaña)

/** The achievements every map gets: segments (first KOM, all KOMs, all sprints) and distance (one ride, in total).
 *  rideKm: the one ride's distance where it isn't its id's (ids are kept: [1.28.1] no longer than the map's longest route). */
export function standardAchievements(ctx, { name, ride = 40, rideKm = ride, total = [100, 500], firstKom = 'First climb', allKoms = null, allSprints = null }) {
  const out = [];
  const climbs = ctx.segments.filter((s) => s.kind === 'climb'), sprints = ctx.segments.filter((s) => s.kind === 'sprint');
  if (climbs.length) out.push({ id: 'first-kom', name: firstKom, description: `Complete any timed climb in ${name}`, icon: 'kom', criteria: { type: 'segments', kind: 'climb', count: 1 } });
  if (climbs.length > 1) out.push({ id: 'all-koms', name: allKoms || `King of ${name}`, description: `Complete every timed climb in ${name} (${climbs.length})`, icon: 'kom', criteria: { type: 'segments', kind: 'climb', all: true } });
  if (sprints.length > 1) out.push({ id: 'all-sprints', name: allSprints || 'Sprinter', description: `Complete every sprint in ${name} (${sprints.length})`, icon: 'sprint', criteria: { type: 'segments', kind: 'sprint', all: true } });
  else if (sprints.length === 1) out.push({ id: 'sprint', name: allSprints || 'Sprinter', description: `Complete the ${sprints[0].name}${/TT$|trial/i.test(sprints[0].name) ? '' : ' sprint'}`, icon: 'sprint', criteria: { type: 'segments', ids: [sprints[0].id] } });
  out.push({ id: `ride-${ride}`, name: 'Big day out', description: `Ride ${rideKm} km in ${name} in one ride`, icon: 'distance', criteria: { type: 'distance', km: rideKm, scope: 'ride' } });
  for (const km of total) out.push({ id: `total-${km}`, name: km >= 500 ? 'Regular' : `${km} km`, description: `Ride ${km} km in ${name}`, icon: 'distance', criteria: { type: 'distance', km, scope: 'total' } });
  return out;
}

const visit = (...sets) => ({ type: 'visit', sets });
const visitAny = (...sets) => ({ type: 'visit', sets, any: true });
const oneRide = (criteria) => ({ ...criteria, scope: 'ride' });   // (11 Dec, owner: "in-one-ride achievements")
const seg = (ctx, name) => { const s = ctx.segments.find((x) => x.name === name); return s ? { type: 'segments', ids: [s.id] } : null; };

/** [italy] The line of a one-way stage: reaching it is the stage done (its jersey's unlock). */
function italianStage(ctx, where, description, word = 'Arrivo') {
  const fin = ctx.scene.raceDay?.finishM; if (!fin) return [];
  ctx.sets.finish = [ctx.atPoint('finish', `${word}, ${where}`, Math.min(fin, ctx.outM - 5), 40)];
  return [{ id: 'stage', name: 'Arrivo!', description, icon: 'distance', criteria: visit('finish') }];
}

/** [peru-bolivia] The same for the Peru and Bolivia row's. */
function andeanStage(ctx, where, description) { return italianStage(ctx, where, description, 'Meta').map((a) => ({ ...a, name: '¡Meta!' })); }
/** [japan] The same for the Japan row's. */
function japanStage(ctx, where, description) { return italianStage(ctx, where, description, 'Finish').map((a) => ({ ...a, name: 'Finish!' })); }
/** [france] The same for the France row's stages. */
function frenchStage(ctx, where, description) { return italianStage(ctx, where, description).map((a) => ({ ...a, name: 'Arrivée !' })); }

// [1.28.0] (owner: achievements reviewed — "Big day out" was on 71 maps, "Regular" and "100 km" on 64) a template's name says
// where: AT (how you say you're there; not listed: "in <name>"), and the race whose line it is.
const THE = { 'The Atlantic Road': 'the Atlantic Road', "the Alpe d'Huez stage": "Alpe d'Huez", 'Crown Range': 'the Crown Range', 'Milford Road': 'the Milford Road', 'Furka Pass': 'the Furka Pass',
  'Franschhoek Pass': 'the Franschhoek Pass', 'Swartberg Pass': 'the Swartberg Pass', 'Twelve Apostles': 'the Twelve Apostles', Stelvio: 'the Stelvio', Tremola: 'the Tremola', Angliru: 'the Angliru', Grossglockner: 'the Grossglockner', 'Salar de Uyuni': 'the Salar de Uyuni' };
const ON = new Set(["the Alpe d'Huez stage", 'KM18', 'Alto de Letras', 'Pico de Águila', 'Death Road', 'Salar de Uyuni', 'Shimanami Kaidō', 'Mount Fuji', 'Jaizkibel', 'Angliru', 'Mont Ventoux', 'Cipressa e Poggio', 'Ghisallo', 'Santorini', 'Mount Olympus',
  'Crown Range', 'Milford Road', 'The Atlantic Road', 'Trollstigen', 'Dalsnibba', 'Tremola', 'Furka Pass', 'Grossglockner', 'Franschhoek Pass', 'Swartberg Pass', 'Chapman’s Peak', 'Stelvio', 'Haleakalā', 'Wuling Pass', 'Snaefell Mountain', 'Tizi n’Tichka']);
const BY = new Set(['Aoraki / Mount Cook', 'Machu Picchu', 'Tre Cime', 'Twelve Apostles', 'Cape Point', 'Meteora', 'Falls Creek', 'Fitz Roy', 'Cerro Castillo', 'Sa Calobra']);
const FINISH = new Set(['Finish!', 'Arrivo!', '¡Meta!', 'Arrivée !']), PRIZE = new Set(['First climb', 'First summit prize', 'First climber’s prize']);
const OWN_WORD = new Set(['Primer premio de montaña', 'Primo gran premio della montagna', 'Premier col', 'Embalador', 'Esprínter', 'Velocista']);
/** A map's achievements with the shared names made its own (the ids, and so what's earned, unchanged). */
export function ownNames(list) {
  const where = list.map((a) => /^Ride \d+ km in (.+) in one ride$/.exec(a.description)?.[1]).find(Boolean);
  if (!where) return list;
  const label = (THE[where] || where).replace(/^the /, ''), at = `${ON.has(where) ? 'on' : BY.has(where) ? 'at' : 'in'} ${THE[where] || where}`;
  return list.map((a) => {
    const n = a.name;
    if (n === 'Big day out' || PRIZE.has(n) || /^\d+ km$/.test(n)) return { ...a, name: `${n} ${at}` };
    if (n === 'Regular') return { ...a, name: `${label} regular` };
    if (n === 'Sprinter') return { ...a, name: `${label} sprinter` };
    if (n === 'Thin air') return { ...a, name: `Thin air ${at}` };
    if (n === 'King of the mountain') return { ...a, name: `King of ${label}` };
    if (OWN_WORD.has(n)) return { ...a, name: `${n}: ${label}` };
    if (!FINISH.has(n)) return a;
    const race = /^Ride (?:the )?([A-ZÀ-Þ].*?)(?: finale)?(?: to the line|: |, out to)/.exec(a.description)?.[1];
    return { ...a, name: `${race || label} finisher` };
  });
}

export const MAPS = {
  // ---------- Graph maps ----------
  // [pittsburgh showcase, 22 Dec 2026] the second lap, out to Oakland and through Phipps: the way up Forbes, Carson Street flat out, two campuses, the glass rooms, four bridges
  pghoakland: {
    kind: 'scene', name: 'Pittsburgh: Oakland', banner: US, retired: 'retired-pgh.json',
    climbs: [{ name: 'Forbes Avenue', sub: 'up to Oakland', fromM: 5650, toM: 6720, slackM: 80, minGain: 28, minAvg: 2.5 }],
    sprints: [{ name: 'East Carson Street', sub: 'the South Side', a: 15300, b: 16300, lengthM: 500, maxAvg: 2 },
      // (arch: false: timed, with no gantry of its own over the road — the glass rooms' doors and the bridge's portals stand there)
      { name: 'Phipps Conservatory', sub: 'through the glass rooms', a: 10260, b: 11300, lengthM: 1000, maxAvg: 2.5, arch: false }, { name: 'Smithfield Street Bridge', sub: 'over the Monongahela', a: 18050, b: 18540, lengthM: 480, maxAvg: 2.5, arch: false }],
    achievements(ctx) {
      const A = [], { sets } = ctx, at = (list, r) => list.map(([id, name, m]) => ctx.atPoint(id, name, m, r));
      sets.bridges = at([['clemente', 'Roberto Clemente Bridge', 1300], ['warhol', 'Andy Warhol Bridge', 2045], ['hotmetal', 'Hot Metal Bridge', 14050], ['smithfield', 'Smithfield Street Bridge', 18350]], 60);
      sets.campuses = at([['pitt', 'The Cathedral of Learning', 8050], ['cmu', 'Carnegie Mellon', 9400]], 90); sets.phipps = [ctx.atPoint('phipps', 'Phipps Conservatory', 10900, 70)];
      sets.finish = [ctx.atPoint('finish', 'The line under the great tree', 60, 45)];
      A.push({ id: 'stage', name: 'Blue Hour', description: 'Ride the whole Oakland lap of Pittsburgh in one ride (19 km)', icon: 'distance', criteria: { type: 'distance', km: 19, scope: 'ride' } });
      A.push({ id: 'phipps', name: 'Under Glass', description: 'Ride through Phipps Conservatory', icon: 'landmark', criteria: visit('phipps') });
      A.push({ id: 'campuses', name: 'Two campuses', description: 'Ride past the Cathedral of Learning and through Carnegie Mellon in one ride', icon: 'landmark', criteria: oneRide(visit('campuses')) });
      A.push({ id: 'bridges', name: 'Two rivers, four bridges', description: 'Cross the Clemente, Warhol, Hot Metal and Smithfield Street bridges in one ride', icon: 'bridge', criteria: oneRide(visit('bridges')) });
      return [...A, ...standardAchievements(ctx, { name: 'Pittsburgh: Oakland', ride: 38, total: [100, 500], firstKom: 'Up to Oakland' })];
    },
  },



  // [central park, 19 Dec 2026] the route that took the free-ride NYC map's place: its two hills and the straight by Sheep Meadow again, the park's sights as one passes them
  centralpark: {
    kind: 'scene', name: 'Central Park', banner: US, retired: 'retired-nyc.json',
    climbs: [{ name: 'Harlem Hill', sub: 'West Drive', fromM: 5480, toM: 5960, slackM: 60, minGain: 18, minAvg: 3 }, { name: 'Cat Hill', sub: 'East Drive', fromM: 2130, toM: 2960, slackM: 0, minGain: 12, minAvg: 1.5 }],
    sprints: [{ name: 'West Drive', sub: 'along the Lake', a: 9120, b: 9540, lengthM: 400, maxAvg: 2.5 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, P = [['tavern', 'Tavern on the Green', 110], ['columbus', 'Columbus Circle', 550], ['pond', 'The Pond', 980], ['carousel', 'The Carousel', 1200], ['bethesda', 'Bethesda Terrace', 2045], ['met', 'The Met', 2850], ['engineers', "Engineers' Gate", 3610], ['reservoir', 'The Reservoir', 7900], ['meer', 'Harlem Meer', 5090], ['harlem', 'Harlem Hill', 5790], ['belvedere', 'Belvedere Castle', 8640], ['lake', 'The Lake', 9330]];
      sets.park = P.map(([id, name, m]) => ctx.atPoint(id, name, m, 80));
      A.push({ id: 'park', name: 'Once round the park', description: `Ride past ${P.length} sights of Central Park, from Tavern on the Green to the Lake`, icon: 'landmark', criteria: visit('park') });
      A.push({ id: 'stage', name: 'Park Circuit finisher', description: 'Ride the Park Circuit: three laps of the drive (29 km in one ride)', icon: 'distance', criteria: { type: 'distance', km: 29, scope: 'ride' } });
      return [...A, ...standardAchievements(ctx, { name: 'Central Park', ride: 44, rideKm: 39, total: [100, 500], allKoms: 'Both Hills', allSprints: 'Central Park sprinter' })];
    },
  },

  // ---------- Scene routes ----------
  alpedhuez: {
    kind: 'scene', name: "Alpe d'Huez", banner: FR,
    climbs: [
      { name: 'Col Bayard', fromM: 0, toM: 5061, slackM: 200 },
      { name: 'Col du Noyer', fromM: 17000, toM: 24901, slackM: 400 },
      { name: "Col d'Ornon", fromM: 89500, toM: 98593, slackM: 600 },
      { name: "Alpe d'Huez", sub: '21 virages', fromM: 113600, toM: 126940, slackM: 300 },
    ],
    sprints: [{ name: "Sprint du Bourg-d'Oisans", sub: 'Sprint', a: 109800, b: 113500, lengthM: 1000 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, sc = ctx.scene;
      const bends = (sc.boards || []).filter((b) => b.kind === 'bend').sort((a, b) => b.number - a.number);
      sets.virages = bends.map((b) => ctx.atPoint(`virage-${b.number}`, `Virage ${b.number}${b.title ? ` · ${b.title.replace(/^Virage (de la |du |des |de l’|de )?/, '')}` : ''}`, b.atM, 45));
      if (sets.virages.length) A.push({ id: 'virages', name: 'Les 21 Virages', description: `Ride round all ${sets.virages.length} numbered hairpins of the Alpe`, icon: 'kom', criteria: visit('virages') });
      const dutch = bends.find((b) => b.number === 7);
      if (dutch) { sets['dutch-corner'] = [ctx.atPoint('dutch-corner', 'Dutch Corner', dutch.atM, 45)]; A.push({ id: 'dutch-corner', name: 'Dutch Corner', description: 'Ride through the orange wall at virage 7', icon: 'landmark', criteria: visit('dutch-corner') }); }
      sets.cols = (sc.boards || []).filter((b) => b.kind === 'col').map((b) => ctx.atPoint(ctx.slug(b.title), b.title, b.atM, 60));
      if (sets.cols.length === 3) A.push({ id: 'three-cols', name: 'Trois Cols', description: 'Reach the tops of the Col Bayard, the Col du Noyer and the Col d’Ornon', icon: 'kom', criteria: visit('cols') });
      if (sets.cols.length === 3) A.push({ id: 'three-cols-ride', name: 'Trois Cols en un jour', description: 'Reach the tops of the Col Bayard, the Col du Noyer and the Col d’Ornon in one ride', icon: 'kom', criteria: oneRide(visit('cols')) });
      const alpe = seg(ctx, "Alpe d'Huez"); if (alpe) A.push({ id: 'alpe', name: "L'Alpe", description: "Climb Alpe d'Huez from Le Bourg-d'Oisans to the finish", icon: 'kom', criteria: alpe });
      const fin = sc.raceDay?.finishM; if (fin) { sets.finish = [ctx.atPoint('finish', "Alpe d'Huez finish", Math.min(fin, ctx.outM - 5), 40)]; A.push({ id: 'stage', name: 'Stage Finisher', description: "Ride stage 19 to the finish line at Alpe d'Huez", icon: 'distance', criteria: visit('finish') }); }
      return [...A, ...standardAchievements(ctx, { name: "the Alpe d'Huez stage", ride: 60, total: [127, 500], firstKom: 'Premier col', allKoms: 'Roi de la Montagne' })];
    },
  },

  goingtothesun: {
    // [goingtothesun treatment, 24 Dec 2026] the shorter road: new names, so that no time on the old one stands beside it
    kind: 'scene', name: 'Going-to-the-Sun Road', banner: US, retired: 'retired-goingtothesun.json',
    climbs: [
      { name: 'Logan Pass from the west', sub: 'from the valley floor', fromM: 11500, toM: 20620, slackM: 150 },
      { name: 'Logan Pass from the east', sub: 'from Rising Sun', fromM: 28400, toM: 20620, slackM: 150, arch: false },
    ],
    sprints: [{ name: 'McDonald shore', sub: 'Time trial', a: 600, b: 4000, lengthM: 2000 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, sc = ctx.scene;
      const wall = (sc.mountainRoad?.waterfalls || []).find((w) => w.name === 'Weeping Wall');
      if (wall) { sets['weeping-wall'] = [ctx.atPoint('weeping-wall', 'Weeping Wall', (wall.fromM + wall.toM) / 2, 60)]; A.push({ id: 'weeping-wall', name: 'Weeping Wall', description: 'Ride under the Weeping Wall', icon: 'river', criteria: visit('weeping-wall') }); }
      const pass = ctx.stop('Logan Pass');
      if (pass) { sets['logan-pass'] = [ctx.atPoint('logan-pass', 'Logan Pass', pass.atM, 80)]; A.push({ id: 'logan-pass', name: 'Continental Divide', description: 'Reach Logan Pass on the Continental Divide', icon: 'kom', criteria: visit('logan-pass') }); }
      sets.tunnels = (sc.mountainRoad?.tunnels || []).map((t) => ctx.atPoint(ctx.slug(t.name), t.name, (t.fromM + t.toM) / 2, 40));
      if (sets.tunnels.length >= 2) A.push({ id: 'tunnels', name: 'Both Tunnels', description: 'Ride through the West Side and East Side tunnels', icon: 'landmark', criteria: visit('tunnels') });
      const arches = (sc.bridges || []).find((b) => /Triple Arches/.test(b.name || ''));
      if (arches) { sets['triple-arches'] = [ctx.atPoint('triple-arches', 'Triple Arches', arches.fromM + 30, 50)]; A.push({ id: 'triple-arches', name: 'Triple Arches', description: 'Cross the Triple Arches below the Garden Wall', icon: 'bridge', criteria: visit('triple-arches') }); }
      const sm = ctx.stop('St. Mary');
      if (sm) { sets['st-mary'] = [ctx.atPoint('st-mary', 'St. Mary', Math.min(sm.atM, ctx.outM - 20), 120)]; A.push({ id: 'crossing', name: 'Sun Road Crossing', description: 'Ride over the pass, all the way to St. Mary', icon: 'distance', criteria: visit('st-mary') }); }
      const both = ['Logan Pass from the west', 'Logan Pass from the east'].map((n) => ctx.segments.find((s) => s.name === n)?.id).filter(Boolean);
      if (both.length === 2) A.push({ id: 'logan-both', name: 'Both Sides of the Divide', description: 'Climb Logan Pass from the west and from the east', icon: 'kom', criteria: { type: 'segments', ids: both } });
      if (both.length === 2) A.push({ id: 'logan-both-ride', name: 'Over and Back', description: 'Climb Logan Pass from the west and from the east in one ride', icon: 'kom', criteria: oneRide({ type: 'segments', ids: both }) });
      return [...A, ...standardAchievements(ctx, { name: 'Glacier', ride: 33, total: [100, 500], allKoms: null })].filter((a) => a.id !== 'all-koms');
    },
  },

  bigsur: {
    kind: 'scene', name: 'Big Sur', banner: US,
    climbs: [
      { name: 'Hurricane Point (south)', sub: 'from Bixby Bridge', fromM: 15900, toM: 17450, slackM: 150 },
      { name: 'Hurricane Point (north)', sub: 'from the Little Sur', fromM: 21000, toM: 17450, slackM: 200 },
    ],
    sprints: [],
    achievements(ctx) {
      const A = [], { sets } = ctx, sc = ctx.scene;
      const bixby = (sc.bridges || []).find((b) => /Bixby/.test(b.name || ''));
      if (bixby) { sets.bixby = [ctx.atPoint('bixby', 'Bixby Creek Bridge', bixby.fromM + 100, 40)]; A.push({ id: 'bixby', name: 'Bixby Bridge', description: 'Ride across Bixby Creek Bridge', icon: 'bridge', criteria: visit('bixby') }); }
      sets.bridges = (sc.bridges || []).filter((b) => b.name).map((b) => ctx.atPoint(ctx.slug(b.name), b.name, b.fromM + 30, 50));
      if (sets.bridges.length >= 3) A.push({ id: 'bridges', name: 'Highway 1 Bridges', description: `Cross all ${sets.bridges.length} named bridges on the coast road`, icon: 'bridge', criteria: visit('bridges') });
      const hp = ctx.stop('Hurricane Point');
      if (hp) { sets['hurricane-point'] = [ctx.atPoint('hurricane-point', 'Hurricane Point', hp.atM, 80)]; A.push({ id: 'hurricane-point', name: 'Hurricane Point', description: 'Reach the top of Hurricane Point', icon: 'view', criteria: visit('hurricane-point') }); }
      const v = ctx.stop('Big Sur village');
      if (v) { sets.village = [ctx.atPoint('village', 'Big Sur village', Math.min(v.atM, ctx.outM - 20), 150)]; A.push({ id: 'village', name: 'Big Sur Village', description: 'Ride the coast road all the way to Big Sur village', icon: 'distance', criteria: visit('village') }); }
      const both = ctx.segments.filter((s) => s.kind === 'climb').map((s) => s.id);
      if (both.length === 2) A.push({ id: 'hurricane-both', name: 'Both Ways', description: 'Climb Hurricane Point from the south and from the north', icon: 'kom', criteria: { type: 'segments', ids: both } });
      if (both.length === 2) A.push({ id: 'hurricane-both-ride', name: 'There and Back', description: 'Climb Hurricane Point from the south and from the north in one ride', icon: 'kom', criteria: oneRide({ type: 'segments', ids: both }) });
      return [...A, ...standardAchievements(ctx, { name: 'Big Sur', ride: 66, total: [100, 500] })].filter((a) => a.id !== 'all-koms');
    },
  },

  hetchhetchy: {
    kind: 'scene', name: 'Hetch Hetchy', banner: US,
    climbs: [{ name: 'Tunnel Ramp', sub: "from O'Shaughnessy Dam", fromM: 830, toM: 1680, slackM: 250, minGain: 30 }],
    sprints: [],
    achievements(ctx) {
      const A = [], { sets } = ctx, sc = ctx.scene;
      const dam = ctx.stop("O'Shaughnessy Dam");
      if (dam) { sets.dam = [ctx.atPoint('dam', "O'Shaughnessy Dam", dam.atM, 60)]; A.push({ id: 'dam', name: "O'Shaughnessy Dam", description: "Ride across O'Shaughnessy Dam", icon: 'landmark', criteria: visit('dam') }); }
      sets.falls = ['Tueeulala Falls', 'Wapama Falls'].map((n) => ctx.stop(n)).filter(Boolean).map((s) => ctx.atPoint(ctx.slug(s.name), s.name, s.atM, 80));
      if (sets.falls.length === 2) A.push({ id: 'falls', name: 'Two Falls', description: 'Ride past Tueeulala Falls and Wapama Falls', icon: 'river', criteria: visit('falls') });
      const head = ctx.stop('Head of the reservoir');
      if (head) { sets.head = [ctx.atPoint('head', 'Head of the reservoir', head.atM, 100)]; A.push({ id: 'head', name: 'Round the Reservoir', description: 'Ride to the head of the reservoir', icon: 'map', criteria: visit('head') }); }
      return [...A, ...standardAchievements(ctx, { name: 'Hetch Hetchy', ride: 29, total: [100, 300] })];
    },
  },

  // [km18, 12 Dec] KM18 (Cali): the whole climb, its three parts, the sprint for the line; the barrios, the hairpin, the
  // mirador and the top as places to reach; under the hour and under 45 minutes (timed: criteria.maxS)
  km18: {
    kind: 'scene', name: 'KM18', banner: ES,   // ([ascenso polish] the route's name; the climb keeps its own, KM 18)
    climbs: [
      { name: 'KM 18', sub: 'Santa Rita → Kilómetro 18', fromM: 0, toM: 16770, slackM: 150 },
      // [km18 feel, 13 Dec] the segments Cali's riders use (the public Strava segment list, bikeclimbs.com), cut where theirs
      // start and end, in place of the invented Terrón Colorado / Los Cerros / La Elvira split
      { name: 'Iglesia – El Saladito', sub: 'San Ignacio de Loyola → El Saladito', fromM: 3357, toM: 11547, slackM: 20 },
      { name: 'Saladito – KM 18', sub: 'Desde adelantico del CAI', fromM: 11310, toM: 16770, slackM: 20 },
      { name: 'Los Pinos – KM 18', sub: 'Hasta el puente peatonal', fromM: 13560, toM: 16770, slackM: 20 },
    ],
    // [km18 feel, 13 Dec] the riders' "sprint 500 m desde la zebra amarilla": the last 500 m to the footbridge, on its 2–3 % ramp
    sprints: [{ name: 'Zebra amarilla', sub: 'Sprint 500 m al puente', a: 16240, b: 16770, lengthM: 500, maxAvg: 3.5 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, sc = ctx.scene;
      sets.barrios = (sc.boards || []).filter((b) => b.kind === 'town').map((b) => ctx.atPoint(ctx.slug(b.title), b.title, b.atM + 40, 45));
      if (sets.barrios.length) A.push({ id: 'barrios', name: 'De barrio en barrio', description: `Ride through all ${sets.barrios.length} barrios and veredas on the way up`, icon: 'distance', criteria: visit('barrios') });
      sets.curva = [ctx.atPoint('curva-san-ignacio', 'La curva de San Ignacio', 2929, 40)];
      A.push({ id: 'curva', name: 'La curva de San Ignacio', description: 'Ride round the hairpin under the San Ignacio church, through the loudest crowd on the climb', icon: 'kom', criteria: visit('curva') });
      sets.mirador = [ctx.atPoint('mirador', 'Mirador de Cali', 8240, 45)];
      A.push({ id: 'mirador', name: 'Cali a tus pies', description: 'Reach the Mirador de Cali, the city spread out below', icon: 'distance', criteria: visit('mirador') });
      const km18 = seg(ctx, 'KM 18');
      if (km18) {
        A.push({ id: 'km18', name: 'Subí al 18', description: 'Climb KM 18 from Santa Rita to the top', icon: 'kom', criteria: km18 });
        A.push({ id: 'km18-hour', name: 'KM 18 en menos de una hora', description: 'Climb KM 18 in under an hour', icon: 'kom', criteria: { ...km18, maxS: 3600 } });
        A.push({ id: 'km18-45', name: 'Escarabajo', description: 'Climb KM 18 in under 45 minutes, like the climbers of the Clásica', icon: 'kom', criteria: { ...km18, maxS: 2700 } });
      }
      const fin = sc.raceDay?.finishM; if (fin) { sets.finish = [ctx.atPoint('finish', 'Meta, KM 18', Math.min(fin, ctx.outM - 5), 40)]; A.push({ id: 'stage', name: 'Etapa reina', description: 'Ride the Clásica Farallones queen stage to the line at KM 18', icon: 'distance', criteria: visit('finish') }); }
      return [...A, ...standardAchievements(ctx, { name: 'KM18', ride: 17, total: [100, 500], firstKom: 'Primer premio de montaña', allKoms: 'Rey de la montaña', allSprints: 'Embalador' })];
    },
  },

  // [colombia, 13 Dec] Pico de Águila (Cali → Pance → La Vorágine → the hamlet under the peak): the whole climb, the riders'
  // La Vorágine – Pico de Águila (from the Club de Departamento crossing, as their Strava segment), the wall up to El Banqueo,
  // and a sprint on the Pance road; places to reach and two timed climbs
  // [colombia 2, 17 Dec] the Vuelta de los Cóndores (the kit hangs on -stage, -climb, -miradores, -murallas: js/kit/catalog.js)
  chicamocha: {
    kind: 'scene', name: 'Chicamocha', banner: ES,
    climbs: [{ name: 'Subida del Chicamocha', sub: 'Pescadero → El Mirador', fromM: 800, toM: 13200, slackM: 300 }],
    sprints: [{ name: 'La meseta', sub: 'Over the plateau', a: 16420, b: 25380, lengthM: 800, maxAvg: 2.5 }, { name: 'Aratoca', sub: 'Into the town', a: 25090, b: 27020, lengthM: 600, maxAvg: 6 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'Subida del Chicamocha');
      sets.miradores = [['parque', 'El Mirador', 13240], ['panoramica', 'Panorámica', 15410], ['canon', 'Mirador del Cañón', 17340]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: 'miradores', name: 'Two kilometres down', description: 'Ride past the three viewpoints over the Chicamocha', icon: 'landmark', criteria: visit('miradores') });
      if (c) { A.push({ id: 'climb', name: 'Out of the oven', description: 'Climb the wall of the Chicamocha from Pescadero to the viewpoint', icon: 'kom', criteria: c }); A.push({ id: 'climb-60', name: 'Like a goat', description: 'Climb the wall of the Chicamocha in under an hour', icon: 'kom', criteria: { ...c, maxS: 3600 } }); }
      return [...A, ...andeanStage(ctx, 'Aratoca', 'Ride the Clásica del Cañón to the line in Aratoca'), ...standardAchievements(ctx, { name: 'Chicamocha', ride: 27, total: [100, 500], firstKom: 'First climber’s prize', allKoms: 'King of the canyon', allSprints: 'Canyon sprinter' })];
    },
  },
  // [new regions, 22 Dec 2026] Arizona, Vietnam, Iceland, East Africa, California, Brazil, Britain
  lemmon: {
    kind: 'scene', name: "Mount Lemmon", banner: { kom: 'KOM', summit: 'SUMMIT', sprint: 'SPRINT', finish: 'FINISH' }, retired: 'retired-lemmon.json',
    climbs: [{ name: "To Windy Point", sub: "Tucson → the hoodoos", fromM: 3500, toM: 16380, slackM: 300 }, { name: "Mount Lemmon", sub: "The base → Summerhaven", fromM: 3500, toM: 23950, slackM: 300 }],
    achievements(ctx) {
      const A = [], { sets } = ctx;
      sets.islands = [["molino", "Molino Canyon", 5000], ["windy", "Windy Point", 16320], ["palisades", "Palisades", 21500], ["summerhaven", "Summerhaven", 26200]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: "islands", name: "Mexico to Canada", description: "Ride from the cactus past Windy Point to Summerhaven", icon: 'landmark', criteria: visit("islands") });
      { const c = seg(ctx, "To Windy Point"); if (c) A.push({ id: "windy", name: "Halfway to Canada", description: "Climb Mount Lemmon as far as Windy Point", icon: 'kom', criteria: c }); }
      { const c = seg(ctx, "Mount Lemmon"); if (c) A.push({ id: "climb", name: "Sky island", description: "Climb Mount Lemmon from the base", icon: 'kom', criteria: c }); }
      return [...A, ...japanStage(ctx, "Mount Lemmon", "Ride the Catalina Highway to the line in Summerhaven"), ...standardAchievements(ctx, { name: "Mount Lemmon", ride: 26, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of Mount Lemmon' })];
    },
  },
  windypoint: {
    kind: 'scene', name: "Mount Lemmon · Windy Point", banner: { kom: 'KOM', summit: 'SUMMIT', sprint: 'SPRINT', finish: 'FINISH' },
    climbs: [{ name: "To Windy Point", sub: "Tucson → the hoodoos", fromM: 6200, toM: 23750, slackM: 300 }],
    achievements(ctx) {
      const A = [], { sets } = ctx;
      sets.canyons = [["molino", "Molino Canyon", 10310], ["bear", "Bear Canyon", 19690], ["windy", "Windy Point", 23700]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: "canyons", name: "Golden canyons", description: "Ride through Molino and Bear Canyon to Windy Point", icon: 'landmark', criteria: visit("canyons") });
      { const c = seg(ctx, "To Windy Point"); if (c) A.push({ id: "climb", name: "Everybody stops here", description: "Climb from the base to Windy Point", icon: 'kom', criteria: c }); }
      return [...A, ...japanStage(ctx, "Windy Point", "Finish at Windy Point"), ...standardAchievements(ctx, { name: "Windy Point", ride: 24, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of Windy Point' })];
    },
  },
  ninhbinh: {      // [ninhbinh treatment, 25 Dec 2026] the redrawn loop (tools/ninhbinh/plan.py)
    kind: 'scene', name: "Ninh Bình", banner: { kom: 'ĐÈO', summit: 'ĐỈNH', sprint: 'NƯỚC RÚT', finish: 'ĐÍCH' }, retired: 'retired-ninhbinh.json',
    climbs: [{ name: "Núi Rồng", sub: "The rice → the stone dragon", fromM: 16150, toM: 17926, slackM: 20 }],
    achievements(ctx) {
      const A = [], { sets } = ctx;
      sets.loop = [["trangan", "Tràng An", 7658], ["hoalu", "Hoa Lư", 11116]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: "loop", name: "Towers in the rice", description: "Ride past the lakes of Tràng An and through the gates of Hoa Lư", icon: 'landmark', criteria: visit("loop") });
      sets.water = [["causeway", "The causeway", 4394], ["cave", "The river cave", 6440], ["lotus", "The lotus valley", 14382]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: "water", name: "By lantern light", description: "Ride the causeway, the river cave and the lotus valley", icon: 'landmark', criteria: visit("water") });
      { const c = seg(ctx, "Núi Rồng"); if (c) A.push({ id: "dragon", name: "The dragon’s ridge", description: "Climb Núi Rồng to the stone dragon", icon: 'kom', criteria: c }); }
      return [...A, ...japanStage(ctx, "Ninh Bình", "Finish the loop at Tam Cốc"), ...standardAchievements(ctx, { name: "Ninh Bình", ride: 22, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of Ninh Bình' })];
    },
  },
  haivan: {
    kind: 'scene', name: "Hải Vân Pass", banner: { kom: 'ĐÈO', summit: 'ĐỈNH', sprint: 'NƯỚC RÚT', finish: 'ĐÍCH' },
    climbs: [{ name: "Hải Vân", sub: "The lagoon → the gate", fromM: 3200, toM: 12600, slackM: 300 }],
    achievements(ctx) {
      const A = [], { sets } = ctx;
      sets.coast = [["langco", "Lăng Cô", 980], ["gate", "Hải Vân Gate", 12640], ["namo", "Nam Ô", 24900]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: "coast", name: "The Ocean Cloud", description: "Ride from Lăng Cô over the gate to Nam Ô", icon: 'landmark', criteria: visit("coast") });
      { const c = seg(ctx, "Hải Vân"); if (c) A.push({ id: "climb", name: "Above the clouds", description: "Climb the Hải Vân pass from the lagoon", icon: 'kom', criteria: c }); }
      return [...A, ...japanStage(ctx, "Hải Vân Pass", "Finish at Nam Ô"), ...standardAchievements(ctx, { name: "Hải Vân Pass", ride: 25, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of Hải Vân Pass' })];
    },
  },
  mapileng: {
    kind: 'scene', name: "Mã Pí Lèng", banner: { kom: 'ĐÈO', summit: 'ĐỈNH', sprint: 'NƯỚC RÚT', finish: 'ĐÍCH' },
    climbs: [{ name: "Mã Pí Lèng", sub: "Up to the ledge", fromM: 4900, toM: 8080, slackM: 300 }],
    achievements(ctx) {
      const A = [], { sets } = ctx;
      sets.happiness = [["dongvan", "Đồng Văn", 150], ["pass", "Mã Pí Lèng", 11050], ["meovac", "Mèo Vạc", 21500]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: "happiness", name: "The road of happiness", description: "Ride from Đồng Văn over Mã Pí Lèng to Mèo Vạc", icon: 'landmark', criteria: visit("happiness") });
      { const c = seg(ctx, "Mã Pí Lèng"); if (c) A.push({ id: "climb", name: "Eight hundred metres of air", description: "Climb to the ledge at Mã Pí Lèng", icon: 'kom', criteria: c }); }
      return [...A, ...japanStage(ctx, "Mã Pí Lèng", "Finish in Mèo Vạc"), ...standardAchievements(ctx, { name: "Mã Pí Lèng", ride: 22, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of Mã Pí Lèng' })];
    },
  },
  hanoi: {
    kind: 'scene', name: "Hanoi", banner: { kom: 'ĐÈO', summit: 'ĐỈNH', sprint: 'NƯỚC RÚT', finish: 'ĐÍCH' },
    climbs: [],
    achievements(ctx) {
      const A = [], { sets } = ctx;
      sets.loop = [["quarter", "The Old Quarter", 1000], ["tranquoc", "Trấn Quốc", 3090], ["north", "The north shore", 7030], ["flag", "The flag tower", 17310]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: "loop", name: "Round West Lake", description: "Ride through the Old Quarter and round West Lake", icon: 'landmark', criteria: visit("loop") });
      return [...A, ...japanStage(ctx, "Hanoi", "Finish by Hoàn Kiếm lake"), ...standardAchievements(ctx, { name: "Hanoi", ride: 19, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of Hanoi' })];
    },
  },
  vik: {
    kind: 'scene', name: "Vík", banner: { kom: 'KOM', summit: 'TOPPUR', sprint: 'SPRETTUR', finish: 'MARK' }, retired: 'retired-vik.json',
    climbs: [{ name: "Reynisfjall", sub: "Over the shoulder", fromM: 13570, toM: 15288, slackM: 300 }],
    achievements(ctx) {
      const A = [], { sets } = ctx;
      sets.road = [["skogar", "Skógafoss", 500], ["dyrholaey", "Dyrhólaey", 11000], ["vik", "Vík", 19900]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: "road", name: "The Ring Road", description: "Ride from Skógafoss past Dyrhólaey to Vík", icon: 'landmark', criteria: visit("road") });
      sets.finds = [["fall", "The road behind the fall", 2120], ["wreck", "The lost aeroplane", 6250], ["columns", "The columns by the shore", 11200]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: "finds", name: "Behind the water", description: "Ride behind the waterfall, past the lost aeroplane and under the basalt columns", icon: 'landmark', criteria: visit("finds") });
      { const c = seg(ctx, "Reynisfjall"); if (c) A.push({ id: "climb", name: "Into the wind", description: "Climb over Reynisfjall", icon: 'kom', criteria: c }); }
      return [...A, ...japanStage(ctx, "Vík", "Finish in Vík"), ...standardAchievements(ctx, { name: "Vík", ride: 20, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of Vík' })];
    },
  },
  dynjandi: {
    kind: 'scene', name: "Dynjandi", banner: { kom: 'KOM', summit: 'TOPPUR', sprint: 'SPRETTUR', finish: 'MARK' }, retired: 'retired-dynjandi.json',
    climbs: [{ name: "Dynjandisheiði", sub: "The shore → the heath", fromM: 300, toM: 10250, slackM: 300 }, { name: "The second summit", sub: "Up again", fromM: 12600, toM: 14700, slackM: 300 }],
    achievements(ctx) {
      const A = [], { sets } = ctx;
      sets.heath = [["shore", "Flókalundur", 150], ["heath", "Dynjandisheiði", 10250], ["fall", "Dynjandi", 22250]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: "heath", name: "No night", description: "Ride from Flókalundur over the heath to the fall", icon: 'landmark', criteria: visit("heath") });
      { const c = seg(ctx, "Dynjandisheiði"); if (c) A.push({ id: "climb", name: "The empty road", description: "Climb the Dynjandisheiði from the shore", icon: 'kom', criteria: c }); }
      return [...A, ...japanStage(ctx, "Dynjandi", "Finish under Dynjandi"), ...standardAchievements(ctx, { name: "Dynjandi", ride: 22, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of Dynjandi' })];
    },
  },
  jokulsarlon: {
    kind: 'scene', name: "Jökulsárlón", banner: { kom: 'KOM', summit: 'TOPPUR', sprint: 'SPRETTUR', finish: 'MARK' }, retired: 'retired-jokulsarlon.json',
    climbs: [],
    achievements(ctx) {
      const A = [], { sets } = ctx;
      sets.road = [["hof", "Hof", 200], ["fjallsarlon", "Fjallsárlón", 11600], ["lagoon", "The lagoon bridge", 18480]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: "road", name: "Under the ice cap", description: "Ride past Fjallsárlón to the lagoon bridge", icon: 'landmark', criteria: visit("road") });
      sets.ice = [["svartifoss", "Svartifoss", 4190], ["tunnel", "The ice tunnel", 6070], ["wreck", "The wreck", 9400]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: "ice", name: "Into the blue", description: "Ride past Svartifoss, through the ice tunnel and on to the wreck", icon: 'landmark', criteria: visit("ice") });
      return [...A, ...japanStage(ctx, "Jökulsárlón", "Finish at Jökulsárlón"), ...standardAchievements(ctx, { name: "Jökulsárlón", ride: 19, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of Jökulsárlón' })];
    },
  },
  hellsgate: {
    kind: 'scene', name: "Hell’s Gate", banner: { kom: 'KOM', summit: 'SUMMIT', sprint: 'SPRINT', finish: 'FINISH' },
    climbs: [{ name: "Buffalo Circuit", sub: "The gorge → the rim", fromM: 9800, toM: 14300, slackM: 300 }],
    achievements(ctx) {
      const A = [], { sets } = ctx;
      sets.safari = [["fischer", "Fischer’s Tower", 990], ["central", "Central Tower", 7670], ["rim", "The rim", 14300]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: "safari", name: "On safari", description: "Ride past both towers and up to the rim", icon: 'landmark', criteria: visit("safari") });
      { const c = seg(ctx, "Buffalo Circuit"); if (c) A.push({ id: "climb", name: "Steam on the hill", description: "Climb the Buffalo Circuit", icon: 'kom', criteria: c }); }
      return [...A, ...japanStage(ctx, "Hell’s Gate", "Finish at Elsa Gate"), ...standardAchievements(ctx, { name: "Hell’s Gate", ride: 23, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of Hell’s Gate' })];
    },
  },
  iten: {
    kind: 'scene', name: "Iten", banner: { kom: 'KOM', summit: 'SUMMIT', sprint: 'SPRINT', finish: 'FINISH' },
    climbs: [{ name: "Kerio to Iten", sub: "The valley floor → the arch", fromM: 1500, toM: 27700, slackM: 300 }, { name: "The last wall", sub: "Tambach → Iten", fromM: 21500, toM: 27700, slackM: 300 }],
    achievements(ctx) {
      const A = [], { sets } = ctx;
      sets.escarpment = [["kerio", "The Kerio Valley", 150], ["tambach", "Tambach", 15030], ["view", "The view point", 24660], ["arch", "Iten", 27500]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: "escarpment", name: "Thin air, red dirt", description: "Ride from the Kerio through Tambach to the arch at Iten", icon: 'landmark', criteria: visit("escarpment") });
      { const c = seg(ctx, "Kerio to Iten"); if (c) A.push({ id: "climb", name: "Out of the Rift", description: "Climb from the Kerio Valley to Iten", icon: 'kom', criteria: c }); }
      return [...A, ...japanStage(ctx, "Iten", "Finish in Iten"), ...standardAchievements(ctx, { name: "Iten", ride: 28, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of Iten' })];
    },
  },
  kigali: {
    kind: 'scene', name: "Kigali", banner: { kom: 'KOM', summit: 'SUMMIT', sprint: 'SPRINT', finish: 'FINISH' },
    climbs: [{ name: "Kigali Golf", sub: "Out of the valley", fromM: 6000, toM: 7500, slackM: 300 }, { name: "Kimihurura", sub: "The cobbles", fromM: 12740, toM: 13980, slackM: 60 }],      // [kigali treatment, 25 Dec 2026] (the owner: the whole real climb; what was called Kacyiru is the golf climb)
    achievements(ctx) {
      const A = [], { sets } = ctx;
      sets.circuit = [["golf", "Kigali Golf", 7250], ["kimihurura", "Kimihurura", 13900]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: "circuit", name: "The Worlds circuit", description: "Ride over the golf climb and the cobbles", icon: 'landmark', criteria: visit("circuit") });
      { const c = seg(ctx, "Kigali Golf"); if (c) A.push({ id: "climb", name: "Out of the valley", description: "Climb from the valley floor up past the golf course", icon: 'kom', criteria: c }); }
      { const c = seg(ctx, "Kimihurura"); if (c) A.push({ id: "cobbles", name: "Ten deep", description: "Climb the cobbles of Kimihurura", icon: 'kom', criteria: c }); }
      return [...A, ...japanStage(ctx, "Kigali", "Finish by the Convention Centre"), ...standardAchievements(ctx, { name: "Kigali", ride: 15, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of Kigali' })];
    },
  },
  giants: {      // [giants treatment, 25 Dec 2026] the road redrawn: CA 254 itself, 19.9 km
    kind: 'scene', name: "Avenue of the Giants", banner: { kom: 'KOM', summit: 'SUMMIT', sprint: 'SPRINT', finish: 'FINISH' },
    climbs: [{ name: 'Myers Flat', sub: 'Up through the fog', fromM: 60, toM: 760, slackM: 120, minGain: 18 }, { name: 'The last rise', sub: 'Up into the dusk', fromM: 17550, toM: 18250, slackM: 120, minGain: 13, minAvg: 1.8 }],
    sprints: [{ name: 'The river bar', sub: 'Flat out along the South Fork', a: 3500, b: 4460, lengthM: 600, maxAvg: 2 }, { name: 'The elk run', sub: 'Race the herd', a: 12500, b: 13500, lengthM: 640, maxAvg: 2 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, at = (key, list) => { sets[key] = list.map(([i, n, m, r]) => ctx.atPoint(i, n, m, r || 60)); };
      at('tree', [['tree', 'The Drive-Through Tree', 2990, 30]]); at('bridges', [['truss', 'The truss bridge', 4517], ['covered', 'The covered bridge', 5336], ['dyerville', 'Dyerville Bridge', 15700]]); at('fallen', [['root', 'The root of the fallen giant', 6620], ['crown', 'Its crown', 6724]]);
      at('elk', [['elk', 'The elk meadow', 12950, 200]]); at('ferns', [['ferns', 'The fern canyon', 17130]]); at('road', [['weott', 'Weott', 11600, 80], ['founders', 'Founders Grove', 15310], ['last', 'The lantern grove', 18900, 80]]);
      A.push({ id: 'tree', name: 'Through the tree', description: 'Ride straight through a living redwood', icon: 'landmark', criteria: visit('tree') });
      A.push({ id: 'fallen', name: 'Root to crown', description: 'Ride the whole length of the fallen giant', icon: 'map', criteria: visit('fallen') });
      A.push({ id: 'bridges', name: 'Three ways over the Eel', description: 'Cross the truss bridge, the covered bridge and Dyerville Bridge', icon: 'river', criteria: visit('bridges') });
      A.push({ id: 'elk', name: 'Run with the elk', description: 'Ride past the herd in the elk meadow', icon: 'landmark', criteria: visit('elk') });
      A.push({ id: 'ferns', name: 'Walls of fern', description: 'Ride through the fern canyon', icon: 'river', criteria: visit('ferns') });
      A.push({ id: "road", name: "The big trees", description: "Ride through Weott, Founders Grove and the lantern grove", icon: 'landmark', criteria: visit("road") });
      return [...A, ...japanStage(ctx, "Avenue of the Giants", "Finish in the lantern grove"), ...standardAchievements(ctx, { name: "Avenue of the Giants", ride: 20, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of Avenue of the Giants', allSprints: 'Faster than the elk' })];
    },
  },
  rio: {
    kind: 'scene', name: "Rio de Janeiro", banner: { kom: 'KOM', summit: 'CUME', sprint: 'SPRINT', finish: 'CHEGADA' },
    climbs: [{ name: "Vista Chinesa", sub: "Horto → the pavilion", fromM: 10711, toM: 15011, slackM: 300 }],
    achievements(ctx) {
      const A = [], { sets } = ctx;
      sets.praias = [["arpoador", "Arpoador", 2530], ["ipanema", "Ipanema", 3640], ["leblon", "Leblon", 5410], ["vista", "Vista Chinesa", 14910]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: "praias", name: "Three beaches", description: "Ride Copacabana, Ipanema and Leblon and up to the Vista Chinesa", icon: 'landmark', criteria: visit("praias") });
      { const c = seg(ctx, "Vista Chinesa"); if (c) A.push({ id: "climb", name: "Wet green wall", description: "Climb through Tijuca to the Vista Chinesa", icon: 'kom', criteria: c }); }
      return [...A, ...japanStage(ctx, "Rio de Janeiro", "Finish at the Vista Chinesa"), ...standardAchievements(ctx, { name: "Rio de Janeiro", ride: 14, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of Rio de Janeiro' })];
    },
  },
  rastro: {
    kind: 'scene', name: "Serra do Rio do Rastro", banner: { kom: 'KOM', summit: 'CUME', sprint: 'SPRINT', finish: 'CHEGADA' },
    climbs: [{ name: "The Serra", sub: "The foot → the lookout", fromM: 15500, toM: 23900, slackM: 300, arch: false }],
    achievements(ctx) {
      const A = [], { sets } = ctx;
      sets.serra = [["lauro", "Lauro Müller", 150], ["foot", "The foot of the Serra", 16300], ["mirante", "The lookout", 23800]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: "serra", name: "Two hundred and fifty bends", description: "Ride from Lauro Müller up the Serra to the lookout", icon: 'landmark', criteria: visit("serra") });
      { const c = seg(ctx, "The Serra"); if (c) A.push({ id: "climb", name: "The folded wall", description: "Climb the Serra do Rio do Rastro", icon: 'kom', criteria: c }); }
      return [...A, ...japanStage(ctx, "Serra do Rio do Rastro", "Finish at the Mirante da Serra"), ...standardAchievements(ctx, { name: "Serra do Rio do Rastro", ride: 24, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of Serra do Rio do Rastro' })];
    },
  },
  buttertubs: {
    kind: 'scene', name: "Buttertubs", banner: { kom: 'KOM', summit: 'SUMMIT', sprint: 'SPRINT', finish: 'FINISH' },
    climbs: [{ name: "Buttertubs", sub: "Hardraw → the top", fromM: 2300, toM: 6400, slackM: 300 }],
    achievements(ctx) {
      const A = [], { sets } = ctx;
      sets.swaledale = [["hawes", "Hawes", 150], ["tubs", "The Buttertubs", 8070], ["muker", "Muker", 12510], ["reeth", "Reeth", 26500]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: "swaledale", name: "Swaledale", description: "Ride over the Buttertubs and down through Muker to Reeth", icon: 'landmark', criteria: visit("swaledale") });
      { const c = seg(ctx, "Buttertubs"); if (c) A.push({ id: "climb", name: "Grand départ", description: "Climb the Buttertubs from Hardraw", icon: 'kom', criteria: c }); }
      return [...A, ...japanStage(ctx, "Buttertubs", "Finish on Reeth’s green"), ...standardAchievements(ctx, { name: "Buttertubs", ride: 27, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of Buttertubs' })];
    },
  },
  hardknott: {
    kind: 'scene', name: "Hardknott", banner: { kom: 'KOM', summit: 'SUMMIT', sprint: 'SPRINT', finish: 'FINISH' },
    climbs: [{ name: "Wrynose", sub: "Little Langdale → the pass", fromM: 9570, toM: 12360, slackM: 300 }, { name: "Hardknott", sub: "Cockley Beck → the pass", fromM: 16200, toM: 17950, slackM: 300 }],
    achievements(ctx) {
      const A = [], { sets } = ctx;
      sets.passes = [["ambleside", "Ambleside", 150], ["wrynose", "Wrynose Pass", 12430], ["fort", "The Roman fort", 19400], ["boot", "Boot", 24050]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: "passes", name: "Both passes", description: "Ride over the Wrynose and the Hardknott to Boot", icon: 'landmark', criteria: visit("passes") });
      { const c = seg(ctx, "Hardknott"); if (c) A.push({ id: "climb", name: "Do not get off", description: "Climb the Hardknott from Cockley Beck", icon: 'kom', criteria: c }); }
      return [...A, ...japanStage(ctx, "Hardknott", "Finish in Boot"), ...standardAchievements(ctx, { name: "Hardknott", ride: 24, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of Hardknott' })];
    },
  },
  bealach: {
    kind: 'scene', name: "Bealach na Bà", banner: { kom: 'KOM', summit: 'SUMMIT', sprint: 'SPRINT', finish: 'FINISH' },
    climbs: [{ name: "Bealach na Bà", sub: "The loch → the summit", fromM: 1500, toM: 11180, slackM: 300 }],
    achievements(ctx) {
      const A = [], { sets } = ctx;
      sets.drove = [["kishorn", "Loch Kishorn", 150], ["hairpins", "The hairpins", 10530], ["summit", "The summit", 11220], ["applecross", "Applecross", 19200]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: "drove", name: "The drove road", description: "Ride from Loch Kishorn over the pass to Applecross", icon: 'landmark', criteria: visit("drove") });
      { const c = seg(ctx, "Bealach na Bà"); if (c) A.push({ id: "climb", name: "Pass of the cattle", description: "Climb the Bealach na Bà from the shore", icon: 'kom', criteria: c }); }
      return [...A, ...japanStage(ctx, "Bealach na Bà", "Finish in Applecross"), ...standardAchievements(ctx, { name: "Bealach na Bà", ride: 19, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of Bealach na Bà' })];
    },
  },
  london: {
    kind: 'scene', name: "London", banner: { kom: 'KOM', summit: 'SUMMIT', sprint: 'SPRINT', finish: 'FINISH' },
    climbs: [],
    achievements(ctx) {
      const A = [], { sets } = ctx;
      sets.road = [["bigben", "Big Ben", 1780], ["monument", "The Monument", 5200], ["tower", "The Tower", 5900], ["arch", "Admiralty Arch", 10400]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: "road", name: "The whole postcard", description: "Ride past Big Ben, the Monument, the Tower and under Admiralty Arch", icon: 'landmark', criteria: visit("road") });
      return [...A, ...japanStage(ctx, "London", "Sprint on the Mall"), ...standardAchievements(ctx, { name: "London", ride: 12, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of London' })];
    },
  },
  // [new regions, 22 Dec 2026] the Canary Islands
  teide: {
    kind: 'scene', name: 'Teide', banner: ES,
    climbs: [{ name: 'Through the pines', sub: 'Vilaflor → El Retamar', fromM: 100, toM: 11900, slackM: 300 }, { name: 'To the cable car', sub: 'Across the crater', fromM: 18690, toM: 24905, slackM: 0 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'Through the pines'), h = seg(ctx, 'To the cable car');
      sets.caldera = [['vilaflor', 'Vilaflor', 150], ['tauce', 'Boca Tauce', 14890], ['roques', 'Roques de García', 21540], ['teleferico', 'The cable car', 24800]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: 'caldera', name: 'Another planet', description: 'Ride from Vilaflor across the crater to the cable car', icon: 'landmark', criteria: visit('caldera') });
      if (c) { A.push({ id: 'pinar', name: 'El pinar', description: 'Climb through the pines from Vilaflor to El Retamar', icon: 'kom', criteria: c }); A.push({ id: 'pinar-60', name: 'Winter training', description: 'Climb from Vilaflor to El Retamar in under an hour', icon: 'kom', criteria: { ...c, maxS: 3600 } }); }
      if (h) A.push({ id: 'climb', name: 'Under the cone', description: 'Climb the last kilometres to the cable car', icon: 'kom', criteria: h });
      return [...A, ...andeanStage(ctx, 'Teide', 'Ride the Vuelta al Volcán to the line at the cable car'), ...standardAchievements(ctx, { name: 'Teide', ride: 25, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of the Volcano' })];
    },
  },
  masca: {
    kind: 'scene', name: 'Masca', banner: ES,
    climbs: [{ name: 'Out of Masca', sub: 'The ravine → the ridge', fromM: 5300, toM: 11150, slackM: 300 }, { name: 'Cherfe', sub: 'Santiago → the windy col', fromM: 80, toM: 1430, slackM: 150 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'Out of Masca');
      sets.teno = [['santiago', 'Santiago del Teide', 120], ['cherfe', 'Cherfe', 1430], ['masca', 'Masca', 5100], ['portelas', 'Las Portelas', 13000], ['buenavista', 'Buenavista', 21600]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: 'teno', name: 'The road that should not be there', description: 'Ride from Santiago over Cherfe and through Masca to Buenavista', icon: 'landmark', criteria: visit('teno') });
      if (c) A.push({ id: 'climb', name: 'Out of the ravine', description: 'Climb out of Masca to the ridge', icon: 'kom', criteria: c });
      return [...A, ...andeanStage(ctx, 'Masca', 'Ride the Clásica de Teno to the line by the sea below Buenavista'), ...standardAchievements(ctx, { name: 'Masca', ride: 22, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of Teno' })];
    },
  },
  timanfaya: {      // [timanfaya treatment, 25 Dec 2026] the new road: Yaiza → La Geria → the lava → El Golfo → the Fire Mountains
    kind: 'scene', name: 'Lanzarote', banner: ES, retired: 'retired-timanfaya.json',
    climbs: [{ name: 'Into the fire', sub: 'El Golfo → the burning crater', fromM: 14700, toM: 20130, slackM: 300 }, { name: 'La Geria', sub: 'Yaiza → the last wine pits', fromM: 2000, toM: 4600, slackM: 300, minAvg: 1.2 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'Into the fire');
      sets.vuelta = [['yaiza', 'Yaiza', 731], ['geria', 'La Geria', 3330], ['rojo', 'Caldera Roja', 8600], ['golfo', 'El Golfo', 13940]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80)); sets.lago = [ctx.atPoint('lago', 'The lake in the lava tube', 10800, 60)];
      A.push({ id: 'vuelta', name: 'Island of fire', description: 'Ride through Yaiza, La Geria, the red craters and El Golfo', icon: 'landmark', criteria: visit('vuelta') });
      A.push({ id: 'lago', name: 'No bottom', description: 'Pass the lake inside the lava tube', icon: 'landmark', criteria: visit('lago') });
      if (c) A.push({ id: 'climb', name: 'Hot tarmac', description: 'Climb from the sea to the burning crater', icon: 'kom', criteria: c });
      return [...A, ...andeanStage(ctx, 'Lanzarote', 'Finish the Vuelta de Fuego below the burning crater'), ...standardAchievements(ctx, { name: 'Lanzarote', ride: 20, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of the Fire Mountains' })];
    },
  },
  // [new regions, 22 Dec 2026] Bogotá's own climb
  patios: {
    kind: 'scene', name: 'Alto de Patios', banner: ES,
    climbs: [{ name: 'Alto de Patios', sub: 'Calle 85 → the toll', fromM: 860, toM: 7420, slackM: 200 }, { name: 'The eastern hills', sub: 'Carrera 2 → San Luis', fromM: 2140, toM: 6880, slackM: 200 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'Alto de Patios'), h = seg(ctx, 'The eastern hills');
      sets.domingo = [['septima', 'Carrera Séptima', 120], ['mirador', 'The look-out', 3310], ['sanluis', 'San Luis', 6900], ['cafes', 'The cafés', 7300]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: 'domingo', name: 'Sunday in Bogotá', description: 'Ride from the Séptima past the look-out and San Luis to the cafés at the top', icon: 'landmark', criteria: visit('domingo') });
      if (c) { A.push({ id: 'climb', name: 'Rolo', description: 'Climb the Alto de Patios from Calle 85', icon: 'kom', criteria: c }); A.push({ id: 'climb-30', name: 'Before work', description: 'Climb the Alto de Patios in under 30 minutes', icon: 'kom', criteria: { ...c, maxS: 1800 } }); }
      if (h) A.push({ id: 'cerros', name: 'Los cerros', description: 'Climb the eastern hills from Carrera 2 to San Luis', icon: 'kom', criteria: h });
      return [...A, ...andeanStage(ctx, 'Alto de Patios', 'Ride the Clásica de los Cerros to the line before the toll'), ...standardAchievements(ctx, { name: 'Alto de Patios', ride: 8, total: [50, 250], firstKom: 'First summit prize', allKoms: 'King of Patios' })];
    },
  },
  // [new regions 2, 22 Dec 2026] six far places
  hunza: {
    kind: 'scene', name: 'Hunza', banner: US,
    climbs: [{ name: "Borith", sub: 'Hussaini → over the glacier’s foot', fromM: 12000, toM: 17200, slackM: 300 }, { name: "Under the cones", sub: 'Passu → the finish', fromM: 24000, toM: 29430, slackM: 300, minAvg: 1.2 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, "Borith");
      sets.valley = [['lake', "Attabad Lake", 200], ['gulmit', "Gulmit", 7969], ['hussaini', "Hussaini", 13173], ['passu', "Passu", 25077]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: 'valley', name: "Apricot country", description: 'Ride from the lake through Gulmit and Hussaini to Passu', icon: 'landmark', criteria: visit('valley') });
      if (c) { A.push({ id: 'climb', name: "Glacier road", description: 'Climb from Hussaini past Borith', icon: 'kom', criteria: c }); }
      return [...A, ...japanStage(ctx, 'the Passu Cones', 'Ride the Karakoram Highway to the line under the Passu Cones'), ...standardAchievements(ctx, { name: 'Hunza', ride: 29, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of Gojal' })];
    },
  },
  songkul: {
    kind: 'scene', name: 'Song-Kul', banner: US,
    climbs: [{ name: "Moldo-Ashuu", sub: 'The whole climb from the valley', fromM: 2000, toM: 17700, slackM: 300 }, { name: "The hairpins", sub: 'The ladder up the Moldo-Ashuu wall', fromM: 7200, toM: 17700, slackM: 300 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, "Moldo-Ashuu");
      sets.jailoo = [['bridge', "The bridge", 100], ['hairpins', "The first hairpins", 7198], ['pass', "Moldo-Ashuu", 17700], ['lake', "Song-Kul", 30850]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: 'jailoo', name: "To the summer pasture", description: 'Ride from the valley over the pass and across the high steppe to the shore of Song-Kul', icon: 'landmark', criteria: visit('jailoo') });
      if (c) { A.push({ id: 'climb', name: "Three thousand metres", description: 'Climb the Moldo-Ashuu from the valley', icon: 'kom', criteria: c }); A.push({ id: 'climb-75', name: "Before the storm", description: 'Climb the Moldo-Ashuu from the valley in under 75 minutes', icon: 'kom', criteria: { ...c, maxS: 4500 } }); }
      return [...A, ...japanStage(ctx, 'Song-Kul', 'Ride over the Moldo-Ashuu to the line by the yurts on the lake’s shore'), ...standardAchievements(ctx, { name: 'Song-Kul', ride: 31, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of the Tian Shan' })];
    },
  },
  nuwaraeliya: {
    kind: 'scene', name: 'Tea Country', banner: US,
    climbs: [{ name: "Ramboda", sub: 'The falls to the top of the road', fromM: 800, toM: 17690, slackM: 300 }, { name: "Labookellie", sub: 'Through the tea to the top', fromM: 9450, toM: 17690, slackM: 300 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, "Ramboda");
      sets.tea = [['ramboda', "Ramboda", 100], ['labookellie', "Labookellie", 9450], ['top', "The top of the road", 17692]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: 'tea', name: "High grown", description: 'Ride past Ramboda and Labookellie to the top of the road', icon: 'landmark', criteria: visit('tea') });
      if (c) { A.push({ id: 'climb', name: "First flush", description: 'Climb from Ramboda to the top of the road', icon: 'kom', criteria: c }); A.push({ id: 'climb-70', name: "Hill train", description: 'Climb from Ramboda to the top of the road in under 70 minutes', icon: 'kom', criteria: { ...c, maxS: 4200 } }); }
      return [...A, ...japanStage(ctx, 'Nuwara Eliya', 'Ride through the tea to the line in Nuwara Eliya'), ...standardAchievements(ctx, { name: 'Tea Country', ride: 20, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of the hill country' })];
    },
  },
  jebeljais: {
    kind: 'scene', name: 'Jebel Jais', banner: US,
    climbs: [{ name: "Jebel Jais", sub: 'The first hairpin to the top', fromM: 5100, toM: 26830, slackM: 300 }, { name: "The upper bends", sub: 'The last seven kilometres', fromM: 19500, toM: 26830, slackM: 300 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, "Jebel Jais");
      sets.wadi = [['wadi', "The wadi", 200], ['hairpins', "The first hairpins", 5115], ['top', "The top", 26780]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: 'wadi', name: "Out of the wadi", description: 'Ride from the wadi through the hairpins to the top', icon: 'landmark', criteria: visit('wadi') });
      if (c) { A.push({ id: 'climb', name: "Roof of the Emirates", description: 'Climb Jebel Jais from the first hairpin', icon: 'kom', criteria: c }); A.push({ id: 'climb-90', name: "Up with the sun", description: 'Climb Jebel Jais from the first hairpin in under 90 minutes', icon: 'kom', criteria: { ...c, maxS: 5400 } }); }
      return [...A, ...japanStage(ctx, 'Jebel Jais', 'Ride to the line at the top of the Jebel Jais road'), ...standardAchievements(ctx, { name: 'Jebel Jais', ride: 26, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of the Hajar' })];
    },
  },
  denali: {
    kind: 'scene', name: 'Denali Park Road', banner: US,
    climbs: [{ name: "Sable Pass", sub: 'Over the pass from the Teklanika', fromM: 5000, toM: 15970, slackM: 300 }, { name: "Polychrome", sub: 'East Fork → the overlook', fromM: 22800, toM: 26740, slackM: 300 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, "Sable Pass");
      sets.road = [['tek', "Teklanika", 200], ['sable', "Sable Pass", 15973], ['eastfork', "East Fork", 22718], ['pretty', "Pretty Rocks", 25979]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: 'road', name: "The road is open", description: 'Ride over Sable Pass, the East Fork and the Pretty Rocks bridge', icon: 'landmark', criteria: visit('road') });
      if (c) { A.push({ id: 'climb', name: "Bear country", description: 'Climb Sable Pass from the Teklanika', icon: 'kom', criteria: c }); }
      return [...A, ...japanStage(ctx, 'Polychrome Overlook', 'Ride the park road to the line at Polychrome Overlook'), ...standardAchievements(ctx, { name: 'Denali Park Road', ride: 26, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of the park road' })];
    },
  },
  // [linncove, 24 Dec 2026]
  linncove: {
    kind: 'scene', name: 'Linn Cove Viaduct', banner: US,
    climbs: [{ name: 'Cone\u2019s meadows', sub: 'US 321 \u2192 above the manor', fromM: 2420, toM: 5560, slackM: 200 }, { name: 'Grandfather Mountain', sub: 'Price Lake \u2192 out of the fog', fromM: 9600, toM: 19050, slackM: 300 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'Grandfather Mountain');
      sets.parkway = [['thunder', 'Thunder Hill', 200], ['cone', 'Moses Cone', 5600], ['price', 'Price Lake', 10300], ['rough', 'Rough Ridge', 20683], ['linn', 'Linn Cove Viaduct', 23100]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: 'parkway', name: 'Peak week', description: 'Ride past the manor, Price Lake and Rough Ridge to the viaduct', icon: 'landmark', criteria: visit('parkway') });
      if (c) A.push({ id: 'climb', name: 'Over the fog', description: 'Climb from Price Lake to the shoulder of Grandfather Mountain', icon: 'kom', criteria: c });
      return [...A, ...japanStage(ctx, 'the Linn Cove Viaduct', 'Ride the Blue Ridge Parkway to the line past the viaduct'), ...standardAchievements(ctx, { name: 'Linn Cove Viaduct', ride: 23, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of the parkway' })];
    },
  },
  kotor: {
    kind: 'scene', name: 'Kotor', banner: US,
    climbs: [{ name: "Kotor serpentine", sub: 'From the bay to the edge of the plateau', fromM: 400, toM: 14500, slackM: 300 }, { name: "The twenty-five", sub: 'The numbered hairpins', fromM: 760, toM: 14000, slackM: 300 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, "Kotor serpentine");
      sets.boka = [['kotor', "Kotor", 100], ['first', "The first hairpin", 780], ['krstac', "Krstac", 17770]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: 'boka', name: "Up from the bay", description: 'Ride from Kotor through the hairpins to Krstac', icon: 'landmark', criteria: visit('boka') });
      if (c) { A.push({ id: 'climb', name: "Twenty-five", description: 'Climb the twenty-five hairpins from Kotor to the edge of the plateau', icon: 'kom', criteria: c }); A.push({ id: 'climb-60', name: "Before the buses", description: 'Climb the twenty-five hairpins from Kotor to the edge of the plateau in under 60 minutes', icon: 'kom', criteria: { ...c, maxS: 3600 } }); }
      return [...A, ...japanStage(ctx, 'Njeguši', 'Ride up the hairpins to the line in Njeguši'), ...standardAchievements(ctx, { name: 'Kotor', ride: 20, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of the Boka' })];
    },
  },
  // [grid replacements, 24 Dec 2026] the road that takes the SKAN map's place
  skaneateles: {
    kind: 'scene', name: 'Skaneateles Lake', banner: US, retired: 'retired-skan.json',
    climbs: [{ name: "Nunnery Road", sub: 'Up through the hemlocks, away from the shore', fromM: 9550, toM: 10400, slackM: 150 }, { name: "The ridge", sub: 'From Borodino to the overlook', fromM: 13950, toM: 15050, slackM: 200 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, "Nunnery Road");
      sets.shore = [['pier', "The pier at Clift Park", 190], ['shore', "East Lake Road", 6200], ['borodino', "Borodino", 13260], ['overlook', "The overlook", 15000]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: 'shore', name: "Round the lake's shoulder", description: 'Ride past the pier, along East Lake Road, through Borodino and up to the overlook', icon: 'landmark', criteria: visit('shore') });
      if (c) { A.push({ id: 'climb', name: "Out of the trees", description: 'Climb Nunnery Road from the shore road', icon: 'kom', criteria: c }); A.push({ id: 'climb-3', name: "Eyes on the road, lake behind", description: 'Climb Nunnery Road from the shore road in under 3 minutes', icon: 'kom', criteria: { ...c, maxS: 180 } }); }
      return [...A, ...japanStage(ctx, 'Bacon Hill', 'Ride from the village to the line on Bacon Hill'), ...standardAchievements(ctx, { name: 'Skaneateles Lake', ride: 20, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of the Finger Lakes' })];
    },
  },
  eriecanal: {
    kind: 'scene', name: 'Erie Canal', banner: US, retired: 'retired-cny.json',
    climbs: [{ name: "Pottery Hill", sub: 'Up from the canal to the farms', fromM: 9250, toM: 10850, slackM: 200 }, { name: "Camillus Forest", sub: 'Gravel through the old trees to the hilltop', fromM: 22800, toM: 23950, slackM: 200 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, "Camillus Forest");
      sets.canal = [['towpath', "The towpath", 2700], ['warners', "Warners", 6260], ['aqueduct', "Nine Mile Creek Aqueduct", 17130], ['store', "The canal store", 18860]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: 'canal', name: "Low bridge, everybody down", description: 'Ride the towpath, through Warners, over the aqueduct and past the canal store', icon: 'landmark', criteria: visit('canal') });
      if (c) { A.push({ id: 'climb', name: "Peak leaves", description: 'Climb the forest trail to the hilltop', icon: 'kom', criteria: c }); A.push({ id: 'climb-6', name: "Leaf blower", description: 'Climb the forest trail to the hilltop in under 6 minutes', icon: 'kom', criteria: { ...c, maxS: 360 } }); }
      return [...A, ...japanStage(ctx, 'Camillus Forest', 'Ride from Camillus to the line on the hilltop'), ...standardAchievements(ctx, { name: 'Erie Canal', ride: 23, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of the towpath' })];
    },
  },
  // [sleepy hollow, 28 Dec 2026] the harvest party, the mill, the great tree, the chase to the bridge (the kit hangs on -stage, -bridge: js/kit/catalog.js)
  sleepyhollow: {
    kind: 'scene', name: 'Sleepy Hollow', banner: US,
    climbs: [],
    sprints: [{ name: 'The chase', sub: 'From the old walls to the church bridge', a: 8430, b: 9484, lengthM: 1050, maxAvg: 9 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, at = (i, n, m, r = 70) => ctx.atPoint(i, n, m, r);
      sets.bridge = [at('ground', 'The old burying ground', 7710), at('walls', 'The old walls', 8230), at('bridge', 'The church bridge', 9486, 40)];
      sets.master = [at('school', 'The schoolhouse', 5942), at('master', 'The schoolmaster', 6079, 40)];
      sets.evening = [at('party', 'The harvest party', 140), at('street', 'Main Street', 1040), at('bluff', 'The bluff over the Hudson', 2120), at('mill', 'The mill pond', 4120), at('tree', 'The great tree', 6311)];
      sets.hill = [at('gate', 'The cemetery gate', 10240, 50), at('top', 'The top of the hill', 10920), at('church', 'The old church', 11940)];
      A.push({ id: 'hill', name: 'Rest in pace', description: 'Ride quietly through the old hillside cemetery, from its iron gate over the hill to the church', icon: 'landmark', criteria: visit('hill') });
      A.push({ id: 'bridge', name: 'He could not cross', description: 'Reach the church bridge with the Horseman behind you', icon: 'landmark', criteria: visit('bridge') });
      A.push({ id: 'master', name: 'Lanky and late', description: 'Find the schoolmaster on his bony horse, just past the schoolhouse', icon: 'landmark', criteria: visit('master') });
      A.push({ id: 'evening', name: 'Ghost stories by the fire', description: 'Ride past the harvest party, down Main Street, along the bluff, and past the mill pond and the great tree', icon: 'landmark', criteria: visit('evening') });
      return [...A, ...japanStage(ctx, 'the church door', 'Ride The Lantern Run from the harvest party to the line below the church'), ...standardAchievements(ctx, { name: 'Sleepy Hollow', ride: 11, total: [50, 250], allSprints: 'Faster than a ghost' })];
    },
  },
  kanab: {
    kind: 'scene', name: 'Kanab Canyon', banner: US,
    climbs: [{ name: "The range", sub: 'Past the great arch and the first ranches', fromM: 3300, toM: 7200, slackM: 250 }, { name: "Kanab Creek Canyon", sub: 'Between the walls to Hoodoo Rim', fromM: 8280, toM: 11950, slackM: 250 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, "Kanab Creek Canyon");
      sets.redrock = [['windows', "The windows", 2790], ['arch', "The great arch", 4150], ['span', "The long arch", 9000], ['rim', "Hoodoo Rim", 11950], ['tunnel', "The Kanab Creek Tunnel", 15660]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: 'redrock', name: "Sermon in stone", description: 'Ride past the three arches, over Hoodoo Rim and through the tunnel', icon: 'landmark', criteria: visit('redrock') });
      if (c) { A.push({ id: 'climb', name: "Rim shot", description: 'Climb Kanab Creek Canyon to Hoodoo Rim', icon: 'kom', criteria: c }); A.push({ id: 'climb-11', name: "Roadrunner", description: 'Climb Kanab Creek Canyon to Hoodoo Rim in under 11 minutes', icon: 'kom', criteria: { ...c, maxS: 660 } }); }
      return [...A, ...japanStage(ctx, 'the tunnel', 'Ride from Kanab to the line beyond the tunnel'), ...standardAchievements(ctx, { name: 'Kanab Canyon', ride: 15, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of the canyon' })];
    },
  },
  buttevalley: {
    kind: 'scene', name: 'Butte Valley', banner: US, retired: 'retired-outwest.json',   // ([retired routes, 26 Dec 2026] Kanab Canyon showed them before)
    climbs: [],
    sprints: [{ name: "Totem Spire", sub: 'Gravel, flat out along the back road', a: 12600, b: 14200, lengthM: 600, maxAvg: 6 }, { name: "Movie street", sub: 'Between the false fronts to the line', a: 19100, b: 19820, lengthM: 500, maxAvg: 6 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, "Totem Spire");
      sets.monuments = [['sisters', "The Three Sisters", 4630], ['west', "West Mitten Butte", 7970], ['east', "East Mitten Butte", 9660], ['merrick', "Merrick Butte", 12510], ['totem', "Totem Spire", 13610], ['set', "The movie set", 19750]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: 'monuments', name: "Hands of the giants", description: 'Ride past the Three Sisters, both Mittens, Merrick Butte and Totem Spire to the movie set', icon: 'landmark', criteria: visit('monuments') });
      if (c) { A.push({ id: 'spire', name: "Outrun the sunset", description: 'Sprint past Totem Spire in under 60 seconds', icon: 'sprint', criteria: { ...c, maxS: 60 } }); }
      return [...A, ...japanStage(ctx, 'the movie set', 'Ride from Kanab to the line on the movie street'), ...standardAchievements(ctx, { name: 'Butte Valley', ride: 19, total: [100, 500], allSprints: 'Fastest hands in the West' })];
    },
  },
  letras: {
    kind: 'scene', name: 'Alto de Letras', banner: ES,
    climbs: [{ name: 'Alto de Letras', sub: 'Delgaditas → the pass', fromM: 19160, toM: 39285, slackM: 300 }, { name: 'Padua – Delgaditas', sub: 'The coffee and the pastures', fromM: 0, toM: 19120, slackM: 300 }, { name: 'El páramo', sub: 'The last bends in the sun', fromM: 32950, toM: 39285, slackM: 300 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'Alto de Letras');
      sets.nubes = [['padua', 'Padua', 120], ['mesones', 'Mesones', 10640], ['delgaditas', 'Delgaditas', 19160], ['cerrobravo', 'Cerro Bravo', 30580], ['letras', 'Letras', 39150]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: 'nubes', name: 'Through the clouds', description: 'Ride from Padua through Mesones, Delgaditas and the cloud to Letras', icon: 'landmark', criteria: visit('nubes') });
      if (c) { A.push({ id: 'climb', name: 'Escarabajo de Letras', description: 'Climb from Delgaditas to the Alto de Letras', icon: 'kom', criteria: c }); A.push({ id: 'climb-90', name: 'Thin air', description: 'Climb from Delgaditas to the Alto de Letras in under 90 minutes', icon: 'kom', criteria: { ...c, maxS: 5400 } }); }
      return [...A, ...andeanStage(ctx, 'Alto de Letras', 'Ride the Clásica de las Nubes to the line on the pass'), ...standardAchievements(ctx, { name: 'Alto de Letras', ride: 39, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of Letras' })];
    },
  },
  cocora: {
    kind: 'scene', name: 'Valle de Cocora', banner: { ...ES, summit: 'COCORA' },   // (a hamlet up its valley, not a summit)
   
    climbs: [{ name: 'Valle de Cocora', sub: 'Río Quindío → Cocora', fromM: 2400, toM: 11040, slackM: 250 }],
    sprints: [{ name: 'Las palmas', sub: 'Under the wax palms', a: 7000, b: 10000, lengthM: 600, maxAvg: 6 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'Valle de Cocora');
      sets.valle = [['salento', 'Salento', 60], ['rio', 'Río Quindío', 2350], ['fonda', 'La fonda', 6980], ['cocora', 'Cocora', 10900]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: 'valle', name: 'Sixty metres tall', description: 'Ride from Salento’s square over the river to the wax palms', icon: 'landmark', criteria: visit('valle') });
      if (c) { A.push({ id: 'climb', name: 'Palm green', description: 'Climb from the Río Quindío to Cocora', icon: 'kom', criteria: c }); A.push({ id: 'climb-32', name: 'Before the jeeps', description: 'Climb from the Río Quindío to Cocora in under 32 minutes', icon: 'kom', criteria: { ...c, maxS: 1920 } }); }
      return [...A, ...andeanStage(ctx, 'Cocora', 'Ride the Clásica de las Palmas to the line at the hamlet'), ...standardAchievements(ctx, { name: 'Valle de Cocora', ride: 11, total: [50, 250], firstKom: 'First climber’s prize', allKoms: 'King of the palms', allSprints: 'Palm sprinter' })];
    },
  },
  cartagena: {
    kind: 'scene', name: 'Cartagena', banner: ES,
    sprints: [{ name: 'Manga', sub: 'Along the bay', a: 3000, b: 4900, lengthM: 600, maxAvg: 2 }, { name: 'Bocagrande', sub: 'Under the towers', a: 7090, b: 9090, lengthM: 1000, maxAvg: 2 }, { name: 'Las murallas', sub: 'The sea wall at sunset', a: 12990, b: 14790, lengthM: 800, maxAvg: 2 }],
    achievements(ctx) {
      const A = [], { sets } = ctx;
      sets.murallas = [['reloj', 'Torre del Reloj', 20], ['felipe', 'Castillo de San Felipe', 1070], ['trinidad', 'La Trinidad', 5400], ['bovedas', 'Las Bóvedas', 14750], ['coches', 'Plaza de los Coches', 16630]].map(([i, n, m]) => ctx.atPoint(i, n, m, 120));
      A.push({ id: 'murallas', name: 'La Heroica', description: 'Ride past the clock tower, San Felipe, La Trinidad and Las Bóvedas to the Plaza de los Coches', icon: 'landmark', criteria: visit('murallas') });
      return [...A, ...andeanStage(ctx, 'Plaza de los Coches', 'Ride the Gran Premio Heroica to the line behind the clock tower'), ...standardAchievements(ctx, { name: 'Cartagena', ride: 17, total: [100, 500], allSprints: 'Sprinter of the walled city' })];
    },
  },
  picodeaguila: {
    kind: 'scene', name: 'Pico de Águila', banner: ES,
    climbs: [
      { name: 'Pico de Águila', sub: 'Alto Pance → Pico de Águila', fromM: 0, toM: 13718, slackM: 150 },
      { name: 'La Vorágine – Pico de Águila', sub: 'Desde el Club de Departamento', fromM: 6854, toM: 13718, slackM: 20 },
      { name: 'El Banqueo', sub: 'La quebrada → El Banqueo', fromM: 10600, toM: 12260, slackM: 40 },
    ],
    sprints: [{ name: 'Vía a Pance', sub: 'Sprint', a: 1200, b: 3800, lengthM: 800, maxAvg: 3 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, sc = ctx.scene;
      sets.pueblos = (sc.boards || []).filter((b) => b.kind === 'town').map((b) => ctx.atPoint(ctx.slug(b.title), b.title, b.atM + 40, 45));
      if (sets.pueblos.length) A.push({ id: 'pueblos', name: 'Por la vía a Pance', description: `Ride through all ${sets.pueblos.length} places on the way up`, icon: 'distance', criteria: visit('pueblos') });
      sets.ecoparque = [ctx.atPoint('ecoparque', 'Ecoparque Río Pance', 5423, 60)];
      A.push({ id: 'ecoparque', name: 'Río Pance', description: 'Cross the Río Pance by the Ecoparque', icon: 'distance', criteria: visit('ecoparque') });
      const top = seg(ctx, 'Pico de Águila');
      if (top) {
        A.push({ id: 'pico', name: 'Subí al Pico', description: 'Climb from Alto Pance to Pico de Águila', icon: 'kom', criteria: top });
        A.push({ id: 'pico-hour', name: 'El Pico en menos de una hora', description: 'Climb Pico de Águila in under an hour', icon: 'kom', criteria: { ...top, maxS: 3600 } });
        A.push({ id: 'pico-45', name: 'Águila', description: 'Climb Pico de Águila in under 45 minutes', icon: 'kom', criteria: { ...top, maxS: 2700 } });
      }
      return [...A, ...standardAchievements(ctx, { name: 'Pico de Águila', ride: 14, total: [100, 500], firstKom: 'Primer premio de montaña', allKoms: 'Rey del Pico', allSprints: 'Embalador' })];
    },
  },

  // [peru-bolivia, 15 Dec] the Peru and Bolivia row: the climbs, a sprint where the road is flat, the places, the line (the kit
  // hangs on -stage, -machu, -yungas, -sanjuan, -monumento: js/kit/catalog.js)
  vallesagrado: {
    kind: 'scene', name: 'Valle Sagrado', banner: ES,
    climbs: [{ name: 'Subida a Ollantaytambo', sub: 'From the river to the old town', fromM: 17400, toM: 18900, slackM: 150, minGainM: 20 }],
    sprints: [{ name: 'Ribera del Urubamba', sub: 'Embalaje', a: 13400, b: 16400, lengthM: 800, maxAvg: 3 }, { name: 'Yanahuara', sub: 'Embalaje', a: 7900, b: 8800, lengthM: 600, maxAvg: 3 }],
    achievements(ctx) {
      const A = [], { sets } = ctx;
      sets.pueblos = (ctx.scene.boards || []).filter((b) => b.kind === 'town').map((b) => ctx.atPoint(ctx.slug(b.title), b.title, b.atM + 40, 50));
      A.push({ id: 'pueblos', name: 'De pueblo en pueblo', description: `Ride through all ${sets.pueblos.length} towns of the valley`, icon: 'distance', criteria: visit('pueblos') });
      return [...A, ...andeanStage(ctx, 'Ollantaytambo', 'Ride the Clásica del Valle to the line under the terraces'), ...standardAchievements(ctx, { name: 'Valle Sagrado', ride: 19, total: [100, 500], firstKom: 'Primer premio de montaña', allKoms: 'Rey del valle', allSprints: 'Embalador' })];
    },
  },
  machupicchu: {
    kind: 'scene', name: 'Machu Picchu', banner: ES,
    climbs: [{ name: 'Hiram Bingham', sub: 'Puente Ruinas → the gate', fromM: 1800, toM: 8500, slackM: 10 }, { name: 'Las catorce curvas', sub: 'The hairpins', fromM: 2500, toM: 6300, slackM: 120 }],
    sprints: [],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'Hiram Bingham');
      sets.puente = [ctx.atPoint('puente-ruinas', 'Puente Ruinas', 1772, 50)];
      A.push({ id: 'puente', name: 'Puente Ruinas', description: 'Cross the Urubamba at Puente Ruinas', icon: 'distance', criteria: visit('puente') });
      if (c) { A.push({ id: 'machu', name: 'Ciudadela', description: 'Climb the Hiram Bingham road to Machu Picchu', icon: 'kom', criteria: c }); A.push({ id: 'machu-30', name: 'Antes del amanecer', description: 'Climb the Hiram Bingham road in under 30 minutes', icon: 'kom', criteria: { ...c, maxS: 1800 } }); }
      return [...A, ...andeanStage(ctx, 'Machu Picchu', 'Ride the Subida Hiram Bingham through the gate to the line in front of the citadel'), ...standardAchievements(ctx, { name: 'Machu Picchu', ride: 8, total: [50, 250], firstKom: 'Primer premio de montaña', allKoms: 'Rey de la ciudadela' })];
    },
  },
  deathroad: {
    kind: 'scene', name: 'Death Road', banner: ES,
    climbs: [{ name: 'Camino de los Yungas', sub: 'Yolosa → Chuspipata', fromM: 100, toM: 27230, slackM: 300 }, { name: 'Hasta Sacramento', sub: 'Yolosa → Sacramento', fromM: 100, toM: 14017, slackM: 200 }, { name: 'Hacia la niebla', sub: 'Sacramento → Chuspipata', fromM: 14060, toM: 27230, slackM: 200 }],
    sprints: [],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'Camino de los Yungas');
      sets.sanjuan = [ctx.atPoint('san-juan', 'San Juan', 17263, 60)];
      A.push({ id: 'sanjuan', name: 'Bosque de nubes', description: 'Ride from Yolosa to the lookout at San Juan', icon: 'distance', criteria: visit('sanjuan') });
      sets.miradores = [['san-jose', 'San José', 6215], ['chicalulo', 'Chicalulo', 9050], ['sacramento', 'Sacramento', 14017], ['san-juan-2', 'San Juan', 17263], ['balconcillo', 'Balconcillo', 26130]].map(([i, n, m]) => ctx.atPoint(i, n, m, 50));
      A.push({ id: 'miradores', name: 'Al borde', description: 'Pass all five lookouts on the ledge', icon: 'landmark', criteria: visit('miradores') });
      if (c) { A.push({ id: 'yungas', name: 'Camino de la Muerte', description: 'Climb the whole Death Road, from Yolosa to Chuspipata', icon: 'kom', criteria: c }); A.push({ id: 'yungas-2h', name: 'Más vivo que nunca', description: 'Climb the Death Road in under two hours', icon: 'kom', criteria: { ...c, maxS: 7200 } }); }
      return [...A, ...andeanStage(ctx, 'Chuspipata', 'Ride the Subida de los Yungas to the line at Chuspipata'), ...standardAchievements(ctx, { name: 'Death Road', ride: 27, total: [100, 500], firstKom: 'Primer premio de montaña', allKoms: 'Rey de los Yungas' })];
    },
  },
  uyuni: {
    kind: 'scene', name: 'Salar de Uyuni', banner: ES,
    climbs: [],
    sprints: [{ name: 'Sal seca', sub: 'On the way out', a: 6500, b: 10500, lengthM: 1000, maxAvg: 2 }, { name: 'El espejo', sub: 'On the way back', a: 15500, b: 18600, lengthM: 1000, maxAvg: 2, back: true }],
    achievements(ctx) {
      const A = [], { sets } = ctx, e = seg(ctx, 'El espejo');
      sets.monumento = [ctx.atPoint('monumento', 'Monumento de sal', 11830, 60)];
      A.push({ id: 'monumento', name: 'Monumento de sal', description: 'Reach the salt monument, 12 km out on the Salar', icon: 'landmark', criteria: visit('monumento') });
      if (e) A.push({ id: 'espejo-fast', name: 'Sobre el cielo', description: 'Ride the mirror kilometre in under 1:45', icon: 'sprint', criteria: { ...e, maxS: 105 } });
      // (the line is where the ride began: the ride's length says it was reached)
      A.push({ id: 'stage', name: '¡Meta!', description: 'Ride the Vuelta al Salar, out to the monument and back to Colchani (23 km in one ride)', icon: 'distance', criteria: { type: 'distance', km: 23, scope: 'ride' } });
      return [...A, ...standardAchievements(ctx, { name: 'Salar de Uyuni', ride: 45, rideKm: 23, total: [100, 500], allSprints: 'Embalador' })];
    },
  },

  // [japan, 16 Dec] the Japan row (the kit hangs on -stage, -kurushima, -chikurin, -gogome, -jukaidai, -meisho: js/kit/catalog.js)
  shimanami: {
    kind: 'scene', name: 'Shimanami Kaidō', banner: JA,
    climbs: [{ name: 'Miyakubo Pass', sub: 'Across Ōshima', fromM: 7050, toM: 7960, slackM: 120, minGain: 40 }, { name: 'Kurushima ramp', sub: 'From the shore to the deck', fromM: 16650, toM: 18150, slackM: 150, minGain: 45 }],
    sprints: [{ name: 'Yoshiumi', sub: 'Along the bay', a: 13400, b: 15400, lengthM: 800, maxAvg: 2 }, { name: 'Imabari', sub: 'Through the town', a: 25600, b: 27700, lengthM: 700, maxAvg: 2 }],
    achievements(ctx) {
      const A = [], { sets } = ctx;
      sets.kurushima = [ctx.atPoint('towers-east', 'Kurushima, first towers', 17830, 60), ctx.atPoint('umashima', 'Over Umashima', 20085, 60), ctx.atPoint('towers-west', 'Kurushima, last tower', 21390, 60)];
      sets.hashi = [ctx.atPoint('hakata-oshima', 'Hakata–Ōshima Bridge', 1790, 60)];
      A.push({ id: 'hashi', name: 'First bridge', description: 'Ride over the Hakata–Ōshima Bridge', icon: 'landmark', criteria: visit('hashi') });
      A.push({ id: 'kurushima', name: 'Sixty-five metres up', description: 'Ride all three Kurushima Kaikyō bridges', icon: 'landmark', criteria: visit('kurushima') });
      return [...A, ...japanStage(ctx, 'Imabari Castle', 'Ride the Harukaze Classic to the line below Imabari Castle'), ...standardAchievements(ctx, { name: 'Shimanami Kaidō', ride: 28, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of the islands', allSprints: 'Sea-road sprinter' })];
    },
  },
  // [kyoto treatment, 25 Dec 2026] the evening ride from the vermilion gates to Arashiyama, 16 km (tools/kyoto/plan.py)
  kyoto: {
    kind: 'scene', name: 'Kyoto', banner: JA, retired: 'retired-kyoto.json',
    climbs: [{ name: 'The Tea Garden Climb', sub: 'Up to the golden pavilion', fromM: 8440, toM: 9560, slackM: 80, minGain: 25, minAvg: 2 }, { name: 'The Pagoda Lane', sub: 'Up the stone lane to the pagoda', fromM: 2264, toM: 2820, slackM: 60, minGain: 12, minAvg: 2 }],
    sprints: [{ name: 'The Palace Wall', sub: 'Along the Imperial Palace', a: 7100, b: 7820, lengthM: 600, maxAvg: 2 }, { name: 'The Farm Road', sub: 'Past the flooded fields by moonlight', a: 12600, b: 13470, lengthM: 800, maxAvg: 2 }],
    achievements(ctx) {
      const A = [], { sets } = ctx;
      sets.chikurin = [ctx.atPoint('chikurin', 'Bamboo Grove', 13970, 60)];
      sets.koto = [ctx.atPoint('inari', 'Fushimi Inari', 300, 70), ctx.atPoint('yasaka', 'Yasaka Pagoda', 2830, 60), ctx.atPoint('gion', 'Gion', 3170, 60), ctx.atPoint('torii', 'The great torii', 4165, 60), ctx.atPoint('kinkaku', 'The golden pavilion', 9925, 80), ctx.atPoint('ninnaji', 'Ninna-ji', 11138, 70), ctx.atPoint('togetsukyo', 'Togetsukyō', 15287, 70)];
      A.push({ id: 'chikurin', name: 'Chikurin', description: 'Ride through the bamboo at Arashiyama', icon: 'landmark', criteria: visit('chikurin') });
      A.push({ id: 'koto', name: 'Seven sights', description: 'Ride past Fushimi Inari, the pagoda, Gion, the great torii, the golden pavilion, Ninna-ji and Togetsukyō', icon: 'landmark', criteria: visit('koto') });
      return [...A, ...japanStage(ctx, 'Arashiyama', 'Ride the Koto Classic to the line at Arashiyama'), ...standardAchievements(ctx, { name: 'Kyoto', ride: 16, total: [100, 500], firstKom: 'First summit prize', allSprints: 'Old-capital sprinter' })];
    },
  },
  fuji: {
    kind: 'scene', name: 'Mount Fuji', banner: JA,
    climbs: [{ name: 'Fuji Subaru Line', sub: 'Fujiyoshida → 5th Station', fromM: 60, toM: 26710, slackM: 300 }, { name: 'Jukaidai to the 5th Station', sub: 'The upper half', fromM: 13460, toM: 26710, slackM: 250 }, { name: 'Ōsawa', sub: '3rd Station → 4th Station', fromM: 13460, toM: 19710, slackM: 200 }],
    sprints: [],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'Fuji Subaru Line'), u = seg(ctx, 'Jukaidai to the 5th Station');
      sets.stations = [['ichigome', '1st Station', 8402], ['jukaidai', 'Jukaidai, 3rd Station', 12619], ['osawa', 'Ōsawa, 4th Station', 19374], ['okuniwa', 'Okuniwa', 23522]].map(([i, n, m]) => ctx.atPoint(i, n, m, 60));
      A.push({ id: 'stations', name: 'Station by station', description: 'Ride past the 1st, 3rd and 4th stations and Okuniwa', icon: 'landmark', criteria: visit('stations') });
      if (u) A.push({ id: 'jukaidai', name: 'Above the trees', description: 'Climb the upper half, from Jukaidai to the Fifth Station', icon: 'kom', criteria: u });
      if (c) { A.push({ id: 'gogome', name: 'Gogōme', description: 'Climb the whole Fuji Subaru Line to the Fifth Station', icon: 'kom', criteria: c }); A.push({ id: 'gogome-100', name: 'Goraikō', description: 'Climb the Fuji Subaru Line in under 100 minutes', icon: 'kom', criteria: { ...c, maxS: 6000 } }); }
      return [...A, ...japanStage(ctx, 'the Fifth Station', 'Ride the Fuji Dawn Climb to the line at the Fifth Station'), ...standardAchievements(ctx, { name: 'Mount Fuji', ride: 26, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of the mountain' })];
    },
  },
  tokyo: {
    kind: 'scene', name: 'Tokyo', banner: JA,
    climbs: [{ name: 'Chidorigafuchi', sub: 'Takebashi → Hanzōmon', fromM: 2780, toM: 4150, slackM: 60, minGain: 18, minAvg: 1.6 }],
    sprints: [{ name: 'Harumi-dōri', sub: 'Hibiya → Ginza', a: 6250, b: 7100, lengthM: 600, maxAvg: 2 }],
    achievements(ctx) {
      const A = [], { sets } = ctx;
      sets.meisho = [ctx.atPoint('ginza', 'Ginza', 120, 80), ctx.atPoint('tokyoeki', 'Tokyo Station', 1290, 80), ctx.atPoint('otemon', 'Ōtemon', 2200, 70), ctx.atPoint('chidorigafuchi', 'Chidorigafuchi', 3650, 80), ctx.atPoint('sakuradamon', 'Sakuradamon', 5760, 70), ctx.atPoint('nijubashi', 'Nijūbashi', 5980, 70)];
      A.push({ id: 'meisho', name: 'Tokyo at dusk', description: 'Ride past Ginza, Tokyo Station, Ōtemon, Chidorigafuchi, Sakuradamon and Nijūbashi', icon: 'landmark', criteria: visit('meisho') });
      A.push({ id: 'stage', name: 'Finish!', description: 'Ride the Kaze Criterium: four laps of the circuit (29 km in one ride)', icon: 'distance', criteria: { type: 'distance', km: 29, scope: 'ride' } });
      return [...A, ...standardAchievements(ctx, { name: 'Tokyo', ride: 44, rideKm: 29, total: [100, 500], firstKom: 'First summit prize', allSprints: 'City sprinter' })];
    },
  },
  // [spain, 16 Dec] the Spain row: the climbs and their named ramps, a sprint where the road is flat, the places, the line (the kit
  // hangs on -stage, -alto, -coll, -cima, -viapara, -cabres, -postales: js/kit/catalog.js)
  jaizkibel: {
    kind: 'scene', name: 'Jaizkibel', banner: ES,
    climbs: [{ name: 'Alto de Jaizkibel', sub: 'From the bay', fromM: 2360, toM: 9770, slackM: 200 }, { name: 'Alto de Miracruz', sub: 'The last rise', fromM: 22250, toM: 23540, slackM: 150, minGain: 20, minAvg: 1.8 }],
    sprints: [{ name: 'Zurriola', sub: 'Along the beach', a: 24500, b: 26100, lengthM: 800, maxAvg: 2 }, { name: 'Pasaia', sub: 'Past the docks', a: 20500, b: 22300, lengthM: 700, maxAvg: 2 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'Alto de Jaizkibel');
      sets.guadalupe = [ctx.atPoint('guadalupe', 'Guadalupe', 4110, 50)];
      A.push({ id: 'guadalupe', name: 'Guadalupe', description: 'Ride up to the sanctuary of Guadalupe', icon: 'landmark', criteria: visit('guadalupe') });
      if (c) { A.push({ id: 'alto', name: 'Alto de Jaizkibel', description: 'Climb Jaizkibel from the bay to the top', icon: 'kom', criteria: c }); A.push({ id: 'alto-25', name: 'Viento a favor', description: 'Climb Jaizkibel in under 25 minutes', icon: 'kom', criteria: { ...c, maxS: 1500 } }); }
      return [...A, ...andeanStage(ctx, 'San Sebastián', 'Ride the Clásica del Cantábrico to the line in San Sebastián'), ...standardAchievements(ctx, { name: 'Jaizkibel', ride: 26, total: [100, 500], firstKom: 'Primer premio de montaña', allKoms: 'Rey de la costa', allSprints: 'Esprínter' })];
    },
  },
  sacalobra: {
    kind: 'scene', name: 'Sa Calobra', banner: ES,
    climbs: [{ name: 'Sa Calobra', sub: 'Port → Coll dels Reis', fromM: 60, toM: 10030, slackM: 150 }, { name: 'Nus de sa Corbata', sub: 'The last hairpins and the knot', fromM: 7900, toM: 10030, slackM: 120 }],
    sprints: [],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'Sa Calobra');
      sets.nus = [ctx.atPoint('nus', 'Nus de sa Corbata', 9480, 60)];
      A.push({ id: 'nus', name: 'Sa Corbata', description: 'Ride round the knot and over your own road', icon: 'landmark', criteria: visit('nus') });
      if (c) { A.push({ id: 'coll', name: 'Coll dels Reis', description: 'Climb Sa Calobra from the port to the pass', icon: 'kom', criteria: c }); A.push({ id: 'coll-40', name: 'Tramuntana', description: 'Climb Sa Calobra in under 40 minutes', icon: 'kom', criteria: { ...c, maxS: 2400 } }); }
      return [...A, ...andeanStage(ctx, 'Coll dels Reis', 'Ride the Pujada de sa Corbata to the line at the pass'), ...standardAchievements(ctx, { name: 'Sa Calobra', ride: 10, total: [50, 250], firstKom: 'Primer premio de montaña', allKoms: 'Rey de los Reyes' })];
    },
  },
  angliru: {
    kind: 'scene', name: 'Angliru', banner: ES,
    climbs: [{ name: 'Alto de L’Angliru', sub: 'La Vega → the top', fromM: 400, toM: 12290, slackM: 250 }, { name: 'El Infierno', sub: 'Viapará → the top', fromM: 6000, toM: 12290, slackM: 200 }, { name: 'Cueña les Cabres', sub: '23.5 %', fromM: 10180, toM: 10620, slackM: 60, minGain: 60 }],
    sprints: [],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'Alto de L’Angliru'), g = seg(ctx, 'Cueña les Cabres');
      sets.viapara = [ctx.atPoint('viapara', 'Viapará', 5520, 60)];
      A.push({ id: 'viapara', name: 'Antes del infierno', description: 'Ride from La Vega to the meadows of Viapará', icon: 'distance', criteria: visit('viapara') });
      sets.ramps = [['les-cabanes', 'Les Cabanes', 6980], ['llagos', 'Llagos', 8360], ['los-picones', 'Los Picones', 9600], ['cobayos', 'Cobayos', 10150], ['cabres', 'Cueña les Cabres', 10550], ['el-aviru', 'El Aviru', 11050], ['les-piedrusines', 'Les Piedrusines', 11950]].map(([i, n, m]) => ctx.atPoint(i, n, m, 40));
      A.push({ id: 'ramps', name: 'Los siete nombres', description: 'Ride every named ramp of the Angliru', icon: 'landmark', criteria: visit('ramps') });
      if (g) A.push({ id: 'cabres', name: 'Cueña les Cabres', description: 'Climb the steepest ramp, 23.5 % at its worst', icon: 'kom', criteria: g });
      if (c) { A.push({ id: 'cima', name: 'El Olimpo', description: 'Climb the Angliru from La Vega to the top', icon: 'kom', criteria: c }); A.push({ id: 'cima-75', name: 'Entre los dioses', description: 'Climb the Angliru in under 75 minutes', icon: 'kom', criteria: { ...c, maxS: 4500 } }); }
      return [...A, ...andeanStage(ctx, 'L’Angliru', 'Ride the Subida al Infierno to the line'), ...standardAchievements(ctx, { name: 'Angliru', ride: 13, total: [50, 250], firstKom: 'Primer premio de montaña', allKoms: 'Rey del infierno' })];
    },
  },
  madrid: {
    kind: 'scene', name: 'Madrid', banner: ES,
    climbs: [{ name: 'Gran Vía', sub: 'From the Metrópolis to the Telefónica tower', fromM: 1750, toM: 2440, slackM: 80, minGain: 12, minAvg: 1.8 }],
    sprints: [{ name: 'Paseo del Prado', sub: 'Atocha → the line', a: 5150, b: 6080, lengthM: 700, maxAvg: 3 }],
    achievements(ctx) {
      const A = [], { sets } = ctx;
      sets.postales = [ctx.atPoint('cibeles', 'Cibeles', 140, 80), ctx.atPoint('colon', 'Plaza de Colón', 890, 70), ctx.atPoint('callao', 'Callao', 2710, 60), ctx.atPoint('metropolis', 'Metrópolis', 3400, 70), ctx.atPoint('atocha', 'Atocha', 4990, 70), ctx.atPoint('prado', 'Museo del Prado', 5600, 80)];
      A.push({ id: 'postales', name: 'Postales de Madrid', description: 'Ride past Cibeles, Colón, Callao, the Metrópolis, Atocha and the Prado', icon: 'landmark', criteria: visit('postales') });
      A.push({ id: 'stage', name: '¡Meta!', description: 'Ride the Critérium de los Vientos: four laps of the circuit (24 km in one ride)', icon: 'distance', criteria: { type: 'distance', km: 24, scope: 'ride' } });
      return [...A, ...standardAchievements(ctx, { name: 'Madrid', ride: 36, rideKm: 24, total: [100, 500], firstKom: 'Primer premio de montaña', allSprints: 'Esprínter' })];
    },
  },

  // [france, 15 Dec] the France row's three new routes (Alpe d'Huez above): the cobbled sectors timed as sprints, the two climbs,
  // the line (the kit hangs on -stage, -secteurs, -ventoux, -reynard, -montmartre: js/kit/catalog.js)
  roubaix: {
    kind: 'scene', name: 'Roubaix', banner: FR,
    climbs: [],
    // [roubaix treatment, 25 Dec 2026] a new road (tools/roubaix/plan.py): five sectors, each under a name of its own, so no time ridden on the old road stands beside a new one; the achievements keep their ids (kit hangs on them)
    sprints: [{ name: 'Pavé d’Haveluy', sub: 'Pavés ★★★', a: 2254, b: 3590, lengthM: 1250, maxAvg: 4 }, { name: 'Trouée d’Arenberg', sub: 'Pavés ★★★★★', a: 4179, b: 6575, lengthM: 2300, maxAvg: 4 }, { name: 'Pavé de Mons-en-Pévèle', sub: 'Pavés ★★★★★', a: 7472, b: 10376, lengthM: 2800, maxAvg: 4 },
      { name: 'Pavé du Carrefour de l’Arbre', sub: 'Pavés ★★★★★', a: 13167, b: 15299, lengthM: 2050, maxAvg: 4 }, { name: 'Pavé de Hem', sub: 'Pavés ★★', a: 15648, b: 17361, lengthM: 1650, maxAvg: 4 }, { name: 'Vélodrome', sub: 'Tour de piste', a: 21640, b: 22146, lengthM: 495, maxAvg: 4 }],
    achievements(ctx) {
      const A = [], { sets } = ctx;
      sets.secteurs = [ctx.atPoint('haveluy', 'Haveluy', 3500, 50), ctx.atPoint('arenberg', 'Trouée d’Arenberg', 6480, 50), ctx.atPoint('mons-en-pevele', 'Mons-en-Pévèle', 10290, 50), ctx.atPoint('carrefour-de-l-arbre', 'Carrefour de l’Arbre', 15220, 50), ctx.atPoint('hem', 'Hem', 17290, 50)];
      A.push({ id: 'secteurs', name: 'Les pavés', description: 'Ride all five cobbled sectors', icon: 'distance', criteria: visit('secteurs') });
      const c = seg(ctx, 'Pavé du Carrefour de l’Arbre');
      if (c) A.push({ id: 'arbre-fast', name: 'Dur au mal', description: 'Ride the Carrefour de l’Arbre in under 4 minutes', icon: 'sprint', criteria: { ...c, maxS: 240 } });
      return [...A, ...frenchStage(ctx, 'Vélodrome', 'Ride the Classique des Pavés to the line in the velodrome'), ...standardAchievements(ctx, { name: 'Roubaix', ride: 22, total: [100, 500], allSprints: 'Flandrien' })];
    },
  },
  ventoux: {
    kind: 'scene', name: 'Mont Ventoux', banner: FR,
    climbs: [
      { name: 'Mont Ventoux', sub: 'Bédoin → the summit', fromM: 200, toM: 21270, slackM: 300 },
      { name: 'La forêt', sub: 'Saint-Estève → Chalet Reynard', fromM: 5700, toM: 15160, slackM: 200 },
      { name: 'Le désert de pierre', sub: 'Chalet Reynard → the summit', fromM: 15160, toM: 21270, slackM: 200 },
    ],
    sprints: [],
    achievements(ctx) {
      const A = [], { sets } = ctx;
      sets.reynard = [ctx.atPoint('reynard', 'Chalet Reynard', 15160, 60)];
      A.push({ id: 'reynard', name: 'Sortie de la forêt', description: 'Ride from Bédoin to Chalet Reynard', icon: 'distance', criteria: visit('reynard') });
      const v = seg(ctx, 'Mont Ventoux');
      if (v) { A.push({ id: 'ventoux', name: 'Le Géant de Provence', description: 'Climb Mont Ventoux from Bédoin', icon: 'kom', criteria: v }); A.push({ id: 'ventoux-90', name: 'Mistral dans le dos', description: 'Climb Mont Ventoux in under 1:30', icon: 'kom', criteria: { ...v, maxS: 5400 } }); }
      return [...A, ...frenchStage(ctx, 'Sommet du Ventoux', 'Ride the Classique du Géant to the line at the summit'), ...standardAchievements(ctx, { name: 'Mont Ventoux', ride: 21, total: [100, 500], firstKom: 'Premier sommet', allKoms: 'Roi du Ventoux', allSprints: 'Sprinteur' })];
    },
  },
  paris: {
    kind: 'scene', name: 'Paris', banner: { ...FR, finish: 'FIN DU SPRINT' },   // (the ride's one ARRIVÉE is at 16,130 m)
    climbs: [{ name: 'Butte Montmartre', sub: 'Rue Lepic → the Sacré-Cœur', fromM: 3640, toM: 4790, slackM: 120 }],
    sprints: [{ name: 'Champs-Élysées', sub: 'Sprint', a: 15000, b: 16130, lengthM: 800, maxAvg: 5 }, { name: 'Boulevard des Batignolles', sub: 'Sprint', a: 7000, b: 9700, lengthM: 800, maxAvg: 3 }],
    achievements(ctx) {
      const A = [], { sets } = ctx;
      sets.montmartre = [ctx.atPoint('montmartre', 'Butte Montmartre', 4790, 50)];
      A.push({ id: 'montmartre', name: 'La Butte', description: 'Climb the Rue Lepic to the top of Montmartre', icon: 'kom', criteria: visit('montmartre') });
      sets.monuments = [ctx.atPoint('arc-de-triomphe', 'Arc de Triomphe', 9900, 70), ctx.atPoint('sacre-coeur', 'Sacré-Cœur', 4900, 60), ctx.atPoint('louvre', 'Louvre', 13430, 70), ctx.atPoint('concorde', 'Place de la Concorde', 14650, 80)];
      A.push({ id: 'monuments', name: 'Carte postale', description: 'Ride past the Arc de Triomphe, the Sacré-Cœur, the Louvre and the Concorde', icon: 'landmark', criteria: visit('monuments') });
      return [...A, ...frenchStage(ctx, 'Champs-Élysées', 'Ride the Critérium du Soir to the line on the Champs-Élysées'), ...standardAchievements(ctx, { name: 'Paris', ride: 16, total: [100, 500], firstKom: 'Première côte', allKoms: 'Roi de la Butte', allSprints: 'Roi des Champs' })];
    },
  },
  // [italy, 15 Dec] the Italy slice's four routes: their climbs as riders know them, a sprint where there is one, the places and
  // the line as things to reach (the kit's jerseys hang on -stage: js/kit/catalog.js)
  cipressapoggio: {
    kind: 'scene', name: 'Cipressa e Poggio', banner: IT,
    climbs: [
      { name: 'La Cipressa', sub: 'From the Aurelia to the village', fromM: 60, toM: 5715, slackM: 120 },
      { name: 'Il Poggio', sub: 'Bussana → Poggio di Sanremo', fromM: 17600, toM: 21303, slackM: 120 },
    ],
    sprints: [{ name: 'Via Roma', sub: 'Volata', a: 25900, b: 26805, lengthM: 700, maxAvg: 3 }],
    achievements(ctx) {
      const A = [], { sets } = ctx;
      sets.capi = [ctx.atPoint('cipressa', 'Cipressa', 5715, 50), ctx.atPoint('poggio', 'Poggio di Sanremo', 21303, 50)];
      A.push({ id: 'capi', name: 'I due capi', description: 'Ride over the Cipressa and the Poggio', icon: 'kom', criteria: visit('capi') });
      const pg = seg(ctx, 'Il Poggio');
      if (pg) A.push({ id: 'poggio-fast', name: 'Scatto sul Poggio', description: 'Climb the Poggio in under 8 minutes', icon: 'kom', criteria: { ...pg, maxS: 480 } });
      return [...A, ...italianStage(ctx, 'Via Roma', 'Ride the Classica dei Fiori finale to the line on Via Roma'), ...standardAchievements(ctx, { name: 'Cipressa e Poggio', ride: 26, total: [100, 500], firstKom: 'Primo gran premio della montagna', allKoms: 'Re dei capi', allSprints: 'Velocista' })];
    },
  },
  siena: {
    kind: 'scene', name: 'Siena', banner: IT,
    climbs: [
      { name: 'Colle Pinzuto', sub: 'Settore 1 · gravel', fromM: 3700, toM: 4534, slackM: 160 },
      { name: 'Le Tolfe', sub: 'Settore 2 · gravel', fromM: 10600, toM: 11143, slackM: 160 },
      { name: 'Via Santa Caterina', sub: 'Porta Fontebranda → the old town', fromM: 20930, toM: 21500, slackM: 120 },
    ],
    sprints: [],
    achievements(ctx) {
      const A = [], { sets } = ctx;
      sets.settori = [ctx.atPoint('pinzuto', 'Colle Pinzuto', 4534, 50), ctx.atPoint('tolfe', 'Le Tolfe', 11143, 50)];
      A.push({ id: 'settori', name: 'Strade di polvere', description: 'Ride both white-road sectors above Siena', icon: 'distance', criteria: visit('settori') });
      sets.porta = [ctx.atPoint('porta-fontebranda', 'Porta Fontebranda', 20930, 45)];
      A.push({ id: 'porta', name: 'Dentro le mura', description: 'Ride in through the Fontebranda gate', icon: 'distance', criteria: visit('porta') });
      return [...A, ...italianStage(ctx, 'Piazza del Campo', 'Ride the Classica del Tufo to the line in the Piazza del Campo'), ...standardAchievements(ctx, { name: 'Siena', ride: 21, total: [100, 500], firstKom: 'Primo muro', allKoms: 'Re dei muri', allSprints: 'Velocista' })];
    },
  },
  ghisallo: {
    kind: 'scene', name: 'Ghisallo', banner: IT,
    climbs: [
      { name: 'Madonna del Ghisallo', sub: 'Bellagio → the chapel', fromM: 4750, toM: 13427, slackM: 150 },
      { name: 'Guello', sub: 'The first ramps', fromM: 4750, toM: 8700, slackM: 150 },
      { name: 'Ultimo tratto', sub: 'Civenna → the chapel', fromM: 12200, toM: 13427, slackM: 150 },
    ],
    sprints: [{ name: 'Lungolago', sub: 'Volata', a: 300, b: 3600, lengthM: 800, maxAvg: 3 }],
    achievements(ctx) {
      const A = [], { sets } = ctx;
      sets.bellagio = [ctx.atPoint('bellagio', 'Bellagio', 4180, 60)];
      A.push({ id: 'bellagio', name: 'La punta del lago', description: 'Ride through Bellagio, where the lake divides', icon: 'distance', criteria: visit('bellagio') });
      const g = seg(ctx, 'Madonna del Ghisallo');
      if (g) {
        A.push({ id: 'ghisallo', name: 'Suona le campane', description: 'Climb the Ghisallo from Bellagio to the chapel', icon: 'kom', criteria: g });
        A.push({ id: 'ghisallo-30', name: 'Scalatore d’autunno', description: 'Climb the Ghisallo in under 30 minutes', icon: 'kom', criteria: { ...g, maxS: 1800 } });
      }
      return [...A, ...italianStage(ctx, 'Madonna del Ghisallo', 'Ride the Classica delle Foglie to the line by the chapel'), ...standardAchievements(ctx, { name: 'Ghisallo', ride: 13, total: [100, 500], firstKom: 'Primo gran premio della montagna', allKoms: 'Re del Lario', allSprints: 'Velocista' })];
    },
  },
  trecime: {
    kind: 'scene', name: 'Tre Cime', banner: IT,
    climbs: [
      { name: 'Tre Cime', sub: 'Misurina → Rifugio Auronzo', fromM: 900, toM: 7523, slackM: 200 },
      { name: 'La rampa finale', sub: 'The last four kilometres', fromM: 3960, toM: 7523, slackM: 150 },
    ],
    sprints: [],
    achievements(ctx) {
      const A = [], { sets } = ctx;
      sets.laghi = [ctx.atPoint('misurina', 'Lago di Misurina', 300, 60), ctx.atPoint('antorno', "Lago d'Antorno", 2260, 60)];
      A.push({ id: 'laghi', name: 'I due laghi', description: 'Ride past Lake Misurina and the little Lago d’Antorno', icon: 'distance', criteria: visit('laghi') });
      const t = seg(ctx, 'Tre Cime'), r = seg(ctx, 'La rampa finale');
      if (t) { A.push({ id: 'trecime', name: 'Sotto le Cime', description: 'Climb from Misurina to the Rifugio Auronzo', icon: 'kom', criteria: t }); A.push({ id: 'trecime-30', name: 'Camoscio', description: 'Climb the Tre Cime in under 30 minutes', icon: 'kom', criteria: { ...t, maxS: 1800 } }); }
      if (r) A.push({ id: 'rampa', name: 'La rampa', description: 'Climb the last four kilometres to the refuge', icon: 'kom', criteria: r });
      return [...A, ...italianStage(ctx, 'Rifugio Auronzo', 'Ride the Arrivo in quota to the line at the refuge'), ...standardAchievements(ctx, { name: 'Tre Cime', ride: 7, total: [50, 250], firstKom: 'Primo gran premio della montagna', allKoms: 'Re delle Dolomiti', allSprints: 'Velocista' })];
    },
  },

  osnabrueck: {
    kind: 'scene', name: 'Osnabrück', banner: DE,
    climbs: [],
    sprints: [
      { name: 'Westerberg', sub: 'Sprint', a: 4200, b: 6450, lengthM: 800 },
      { name: 'Hase-Ufer', sub: 'Sprint', near: [52.27305, 8.0545], spanM: 1200, lengthM: 500 },
      { name: 'Rubbenbruchsee', sub: 'Sprint', near: [52.2875, 7.9885], spanM: 1500, lengthM: 600 },
    ],
    achievements(ctx) {
      const A = [], { sets } = ctx, sc = ctx.scene;
      // the heroes: the city's named buildings and monuments by the route (not the descriptive dressing entries)
      const named = (sc.heroes || []).filter((h) => Number.isFinite(h.lat) && h.name && !/^the |:|dressing|parterres|fountain$|Hofladen|Kaserne|university/i.test(h.name));
      sets.heroes = named.map((h) => ctx.landmark(ctx.slug(h.name.replace(/\s*\(.*\)$/, '')), h.name.replace(/\s*\(.*\)$/, ''), [h.lat, h.lon], { pad: 60, maxRoad: 220 })).filter(Boolean)
        .filter((p, i, all) => all.findIndex((q) => q.id === p.id) === i);
      for (const [sid, re, desc] of [['dom', /^Dom St\. Peter/, 'Ride past the Dom St. Peter'], ['heger-tor', /^Heger Tor/, 'Ride through the Heger Tor'], ['schloss', /^Schloss Osnabrück/, 'Ride past the Schloss'], ['schoeller', /^Schoeller gate/, 'Reach the Felix Schoeller gate']]) {
        const p = sets.heroes.find((x) => re.test(x.name));
        if (p) { sets[sid] = [p]; A.push({ id: sid, name: sid === 'schoeller' ? 'Felix Schoeller' : p.name, description: desc, icon: 'landmark', criteria: visit(sid) }); }
      }
      if (sets.heroes.length >= 5) A.push({ id: 'heroes', name: 'Stadtführer', description: `Ride past all ${sets.heroes.length} landmarks of the Osnabrück route`, icon: 'map', criteria: visit('heroes') });
      return [...A, ...standardAchievements(ctx, { name: 'Osnabrück', ride: 28, total: [100, 300] })];
    },
  },  // [greece, 16 Dec] the Greece row (the kit hangs on -stage, -caldera, -rim, -anavasi, -tymvos, -marathon: js/kit/catalog.js)
  santorini: {
    kind: 'scene', name: 'Santorini', banner: EL,
    climbs: [{ name: 'The caldera wall', sub: 'Athinios → the rim', fromM: 60, toM: 4200, slackM: 150 }, { name: 'Imerovigli', sub: 'Fira → the highest village', fromM: 9400, toM: 11020, slackM: 120, minGain: 50 }],
    sprints: [{ name: 'Finikia', sub: 'Into Oia', a: 18450, b: 19400, lengthM: 500, maxAvg: 2 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'The caldera wall');
      sets.rim = [['fira', 'Fira', 8440], ['firostefani', 'Firostefani', 9930], ['imerovigli', 'Imerovigli', 10990], ['finikia', 'Finikia', 18590]].map(([i, n, m]) => ctx.atPoint(i, n, m, 70));
      A.push({ id: 'rim', name: 'Along the rim', description: 'Ride past Fira, Firostefani, Imerovigli and Finikia', icon: 'landmark', criteria: visit('rim') });
      if (c) A.push({ id: 'caldera', name: 'Out of the volcano', description: 'Climb the caldera wall from Athinios', icon: 'kom', criteria: c });
      return [...A, ...japanStage(ctx, 'Oia', 'Ride the Caldera Classic to the line at Oia'), ...standardAchievements(ctx, { name: 'Santorini', ride: 19, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of the caldera', allSprints: 'Island sprinter' })];
    },
  },
  meteora: {
    kind: 'scene', name: 'Meteora', banner: EL,
    climbs: [{ name: 'Meteora', sub: 'Kastraki → the high road', fromM: 2360, toM: 6700, slackM: 150 }],
    sprints: [{ name: 'Kalambaka', sub: 'Into the town', a: 11300, b: 13300, lengthM: 800, maxAvg: 2 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'Meteora');
      sets.monastiria = [['nikolaos', 'Saint Nicholas', 3330], ['varlaam', 'Varlaam and the Great Meteoron', 3680], ['rousanou', 'Roussanou', 5140], ['triada', 'Holy Trinity', 7670]].map(([i, n, m]) => ctx.atPoint(i, n, m, 70));
      A.push({ id: 'monastiria', name: 'In the air', description: 'Ride past Saint Nicholas, Varlaam, Roussanou and Holy Trinity', icon: 'landmark', criteria: visit('monastiria') });
      if (c) A.push({ id: 'anavasi', name: 'No net needed', description: 'Climb from Kastraki to the high road', icon: 'kom', criteria: c });
      A.push({ id: 'stage', name: 'Finish!', description: 'Ride the Meteora Loop: two laps (26 km in one ride)', icon: 'distance', criteria: { type: 'distance', km: 26, scope: 'ride' } });
      return [...A, ...standardAchievements(ctx, { name: 'Meteora', ride: 40, rideKm: 26, total: [100, 500], firstKom: 'First summit prize', allSprints: 'Plateia sprinter' })];
    },
  },
  olympus: {      // [olympus treatment, 26 Dec 2026] the ride of the myths: every earlier id is kept (records and kit hang on them); the last climb, its finish and the old powers are new
    kind: 'scene', name: 'Mount Olympus', banner: EL,
    climbs: [{ name: 'Mount Olympus', sub: 'From the mortals’ town into the storm', fromM: 900, toM: 13500, slackM: 250 }, { name: 'The upper loops', sub: 'Past the forge, Medusa and Atlas', fromM: 7900, toM: 13500, slackM: 200 }, { name: 'Prionia', sub: 'The wall in the beech wood', fromM: 16220, toM: 17830, slackM: 0, minGain: 35 }, { name: 'The white road', sub: 'The gods’ own marble, up to their gate', fromM: 17850, toM: 20950, slackM: 0 }],
    sprints: [],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'Mount Olympus'), u = seg(ctx, 'The upper loops');
      sets.olympos = [['stavros', 'The nymphs’ spring', 5010], ['dionysios', 'The temple over the clouds', 15790], ['prionia', 'The white road', 17850]].map(([i, n, m]) => ctx.atPoint(i, n, m, 70));
      sets.powers = [['gorgo', 'Medusa', 10420], ['titanas', 'The sleeping Titan', 11600], ['atlas', 'Atlas', 12660]].map(([i, n, m]) => ctx.atPoint(i, n, m, 70)); sets.anaktoro = [ctx.atPoint('anaktoro', 'The gate of the palace', Math.min(ctx.scene.raceDay.finishM, ctx.outM - 5), 40)];
      A.push({ id: 'pantheon', name: 'Pantheon', description: 'Ride past the nymphs’ spring, the temple over the clouds and the first marble of the white road', icon: 'landmark', criteria: visit('olympos') });
      A.push({ id: 'powers', name: 'The old powers', description: 'Ride past Medusa, the sleeping Titan and Atlas', icon: 'landmark', criteria: visit('powers') });
      A.push({ id: 'palace', name: 'Guest of the gods', description: 'Ride to the gate of the gods’ palace: it earns the whole Zeus kit', icon: 'landmark', criteria: visit('anaktoro') });
      if (u) A.push({ id: 'loops', name: 'Among the black pines', description: 'Climb the upper loops to the high bend', icon: 'kom', criteria: u });
      if (c) { A.push({ id: 'anavasi', name: 'The gods’ road', description: 'Climb Mount Olympus from the town to the high bend', icon: 'kom', criteria: c }); A.push({ id: 'anavasi-60', name: 'Winged sandals', description: 'Climb Mount Olympus from the town to the high bend in under 60 minutes', icon: 'kom', criteria: { ...c, maxS: 3600 } }); }
      return [...A, ...japanStage(ctx, 'the palace of the gods', 'Ride the Climb of the Gods to the line at the palace'), ...standardAchievements(ctx, { name: 'Mount Olympus', ride: 17, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of the gods’ mountain' })];
    },
  },
  athens: {
    kind: 'scene', name: 'Athens', banner: EL,
    climbs: [{ name: 'Pikermi', sub: 'Up from Rafina', fromM: 19050, toM: 21650, slackM: 150, minGain: 45, minAvg: 1.7 }, { name: 'Stavros', sub: 'The last hill before the city', fromM: 29950, toM: 31060, slackM: 80, minGain: 25, minAvg: 2 }],
    sprints: [{ name: 'The plain of Marathon', sub: 'Toward the tomb', a: 1400, b: 4200, lengthM: 800, maxAvg: 2 }, { name: 'Nea Makri', sub: 'Along the coast', a: 7400, b: 9900, lengthM: 800, maxAvg: 2 }],
    achievements(ctx) {
      const A = [], { sets } = ctx;
      sets.tymvos = [ctx.atPoint('tymvos', 'Tomb of Marathon', 4650, 70)];
      sets.dromos = [['neamakri', 'Nea Makri', 9440], ['rafina', 'Rafina', 17250], ['pallini', 'Pallini', 26900], ['stavros', 'Stavros', 31050], ['megaro', 'Vasilissis Sofias', 39840]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: 'tymvos', name: 'The hundred and ninety-two', description: 'Ride round the Tomb of Marathon', icon: 'landmark', criteria: visit('tymvos') });
      A.push({ id: 'dromos', name: 'The messenger’s road', description: 'Ride past Nea Makri, Rafina, Pallini, Stavros and Vasilissis Sofias', icon: 'landmark', criteria: visit('dromos') });
      A.push({ id: 'marathon', name: 'Nenikēkamen', description: 'Ride the whole marathon road: 42 km in one ride', icon: 'distance', criteria: { type: 'distance', km: 42, scope: 'ride' } });
      return [...A, ...japanStage(ctx, 'the Panathenaic Stadium', 'Ride the Messenger’s Road to the line in the Panathenaic Stadium'), ...standardAchievements(ctx, { name: 'Athens', ride: 84, rideKm: 42, total: [200, 1000], firstKom: 'First summit prize', allKoms: 'King of Attica', allSprints: 'Attic sprinter' })];
    },
  },

  // [new zealand, 16 Dec] the New Zealand row (the kit hangs on -stage, -crown, -zigzag, -terrace, -homer, -lakes: js/kit/catalog.js)
  aoraki: {
    kind: 'scene', name: 'Aoraki / Mount Cook', banner: NZL,
    climbs: [{ name: 'The moraine', sub: 'Over the terrace above the Tasman', fromM: 10100, toM: 12050, slackM: 200, minGain: 40, minAvg: 1.5 }, { name: 'Mount Cook Village', sub: 'The last rise to the mountain', fromM: 22000, toM: 27900, slackM: 200, minGain: 60, minAvg: 1 }],
    sprints: [{ name: 'Lake Pukaki', sub: 'The head of the lake', a: 1200, b: 4200, lengthM: 800, maxAvg: 2 }, { name: 'Glentanner', sub: 'Past the sheep', a: 6500, b: 9800, lengthM: 800, maxAvg: 2 }],
    achievements(ctx) {
      const A = [], { sets } = ctx;
      sets.valley = [['pukaki', 'Lake Pukaki', 300], ['glentanner', 'Glentanner', 5790], ['park', 'National park', 15770], ['birchhill', 'Birch Hill Flat', 19930], ['village', 'Mount Cook Village', 27700]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: 'valley', name: 'Cloud piercer', description: 'Ride from Lake Pukaki to Mount Cook Village', icon: 'landmark', criteria: visit('valley') });
      return [...A, ...japanStage(ctx, 'Mount Cook Village', 'Ride the Long White Cloud Classic to the line at Mount Cook Village'), ...standardAchievements(ctx, { name: 'Aoraki / Mount Cook', ride: 27, total: [100, 500], firstKom: 'First summit prize', allSprints: 'Lupin sprinter' })];
    },
  },
  crownrange: {
    kind: 'scene', name: 'Crown Range', banner: NZL,
    climbs: [{ name: 'The Zig Zag', sub: 'Six hairpins over the basin', fromM: 5300, toM: 8030, slackM: 120 }, { name: 'The last wall', sub: 'Through the tussock to the summit', fromM: 13000, toM: 16010, slackM: 120 }, { name: 'Crown Range', sub: 'Arrow Junction → the summit', fromM: 5300, toM: 16010, slackM: 200 }],
    sprints: [{ name: 'Crown Terrace', sub: 'Across the sheep country', a: 11050, b: 12900, lengthM: 800, maxAvg: 2.2 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, z = seg(ctx, 'The Zig Zag'), c = seg(ctx, 'Crown Range');
      sets.terrace = [['lookout', 'Zig Zag lookout', 8030], ['terrace', 'Crown Terrace', 10000]].map(([i, n, m]) => ctx.atPoint(i, n, m, 70));
      A.push({ id: 'terrace', name: 'High country', description: 'Ride past the Zig Zag lookout and over the Crown Terrace', icon: 'landmark', criteria: visit('terrace') });
      if (z) A.push({ id: 'zigzag', name: 'Zig, zag', description: 'Climb the Zig Zag', icon: 'kom', criteria: z });
      if (c) { A.push({ id: 'crown', name: 'The highest road', description: 'Climb the Crown Range from Arrow Junction to the summit', icon: 'kom', criteria: c }); A.push({ id: 'crown-45', name: 'Crowned', description: 'Climb the Crown Range from Arrow Junction in under 45 minutes', icon: 'kom', criteria: { ...c, maxS: 2700 } }); }
      return [...A, ...japanStage(ctx, 'the Crown Range summit', 'Ride the Crown Range Climb to the line at the summit'), ...standardAchievements(ctx, { name: 'Crown Range', ride: 16, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of the Crown' })];
    },
  },
  milford: {
    kind: 'scene', name: 'Milford Road', banner: NZL,
    climbs: [{ name: 'Homer Tunnel', sub: 'From the rainforest to the far end', fromM: 6900, toM: 17960, slackM: 200 }, { name: 'The upper cirque', sub: 'Under the falls to the portal', fromM: 12400, toM: 16720, slackM: 150 }],
    sprints: [{ name: 'Cleddau', sub: 'Through the rainforest', a: 1000, b: 5200, lengthM: 800, maxAvg: 2 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'Homer Tunnel');
      sets.fiord = [['tutoko', 'Tutoko River', 3540], ['chasm', 'The Chasm', 9560], ['portal', 'Homer Tunnel, west portal', 16700], ['light', 'Homer Tunnel, east portal', 18000]].map(([i, n, m]) => ctx.atPoint(i, n, m, 70));
      A.push({ id: 'fiord', name: 'Light at the end', description: 'Ride past the Tutoko River and the Chasm and right through Homer Tunnel', icon: 'landmark', criteria: visit('fiord') });
      if (c) { A.push({ id: 'homer', name: 'One in ten', description: 'Climb from the rainforest to the far end of Homer Tunnel', icon: 'kom', criteria: c }); A.push({ id: 'homer-60', name: 'Beat the rain', description: 'Climb to the far end of Homer Tunnel in under 60 minutes', icon: 'kom', criteria: { ...c, maxS: 3600 } }); }
      return [...A, ...japanStage(ctx, 'Homer Tunnel', 'Ride the Homer Hill Climb to the line beyond the tunnel'), ...standardAchievements(ctx, { name: 'Milford Road', ride: 18, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of the fiord' })];
    },
  },
  queenstown: {
    kind: 'scene', name: 'Queenstown', banner: NZL,
    climbs: [{ name: 'Shotover', sub: 'Up from the river', fromM: 11240, toM: 12050, slackM: 60, minGain: 30, minAvg: 3 }],
    sprints: [{ name: 'Lake Hayes', sub: 'By the still water', a: 3000, b: 5600, lengthM: 800, maxAvg: 2 }, { name: 'Frankton Arm', sub: 'Along Lake Wakatipu', a: 17900, b: 20800, lengthM: 800, maxAvg: 2 }],
    achievements(ctx) {
      const A = [], { sets } = ctx;
      sets.lakes = [['hayes', 'Lake Hayes', 3600], ['shotover', 'Shotover River', 11050], ['frankton', 'Frankton', 14600], ['wakatipu', 'Lake Wakatipu', 17900]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: 'lakes', name: 'Lakes District', description: 'Ride past Lake Hayes, over the Shotover and along Lake Wakatipu', icon: 'landmark', criteria: visit('lakes') });
      return [...A, ...japanStage(ctx, 'Queenstown Bay', 'Ride the Lakes District Dash to the line at Queenstown Bay'), ...standardAchievements(ctx, { name: 'Queenstown', ride: 21, total: [100, 500], firstKom: 'First summit prize', allSprints: 'Lakeshore sprinter' })];
    },
  },
  // [norway, 17 Dec] the Norway row (the kit hangs on -stage, -ladder, -bends, -summit, -nibbe, -villages: js/kit/catalog.js)
  atlantic: {
    kind: 'scene', name: 'The Atlantic Road', banner: NOR,
    climbs: [{ name: 'Storseisundet', sub: 'Up the bent bridge', fromM: 19200, toM: 19590, slackM: 20, minGain: 10, minAvg: 2.5 }],
    sprints: [{ name: 'Hustadvika', sub: 'Past the farms by the sea', a: 4200, b: 7000, lengthM: 800, maxAvg: 2 }, { name: 'The skerries', sub: 'Island to island, the wind behind you', a: 17100, b: 18700, lengthM: 800, maxAvg: 2 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'Storseisundet');
      sets.bridges = [['vevang', 'Vevang', 16020], ['klipa', 'Klipabrua', 16910], ['hulvag', 'Hulvågbrua', 18920], ['storseis', 'Storseisundbrua', 19585], ['geitoy', 'Geitøybrua', 21335]].map(([i, n, m]) => ctx.atPoint(i, n, m, 60));
      A.push({ id: 'bridges', name: 'Skerry hopper', description: 'Ride the Atlantic Road’s bridges from Vevang to Geitøya', icon: 'landmark', criteria: visit('bridges') });
      if (c) A.push({ id: 'storseis', name: 'The road to nowhere', description: 'Climb to the crown of Storseisundet Bridge', icon: 'kom', criteria: c });
      return [...A, ...japanStage(ctx, 'Averøy', 'Ride Havrittet to the line on Averøy'), ...standardAchievements(ctx, { name: 'The Atlantic Road', ride: 23, total: [100, 500], firstKom: 'First summit prize', allSprints: 'Storm sprinter' })];
    },
  },
  trollstigen: {
    kind: 'scene', name: 'Trollstigen', banner: NOR,
    climbs: [{ name: 'Trollstigen', sub: 'The campsite → the top', fromM: 11900, toM: 19000, slackM: 200 }, { name: 'The eleven bends', sub: 'The wall and its waterfall', fromM: 14000, toM: 18250, slackM: 120 }],
    sprints: [{ name: 'Isterdalen', sub: 'Up the valley, straight at the wall', a: 6800, b: 9700, lengthM: 800, maxAvg: 2 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'Trollstigen');
      sets.bends = [['brandli', 'Brandlisvingen', 14980], ['grustak', 'Grustaksvingen', 15270], ['fiva', 'Fivasvingen', 15780], ['kjelstad', 'Kjelstadsvingen', 16010], ['nikka', 'Nikkasvingen', 16650], ['langdal', 'Langdalsvingen', 17010], ['uri', 'Uri Martin Svingen', 17430], ['bispe', 'Bispesvingen', 18180]].map(([i, n, m]) => ctx.atPoint(i, n, m, 50));
      A.push({ id: 'bends', name: 'Every bend has a name', description: 'Ride the eight named bends of Trollstigen', icon: 'landmark', criteria: visit('bends') });
      if (c) { A.push({ id: 'ladder', name: 'Up the trolls’ ladder', description: 'Climb Trollstigen from the valley to the top', icon: 'kom', criteria: c }); A.push({ id: 'ladder-40', name: 'Before they wake', description: 'Climb Trollstigen in under 40 minutes', icon: 'kom', criteria: { ...c, maxS: 2400 } }); }
      return [...A, ...japanStage(ctx, 'Trollstigen', 'Ride Trollrittet to the line at the top'), ...standardAchievements(ctx, { name: 'Trollstigen', ride: 19, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of the trolls' })];
    },
  },
  dalsnibba: {
    kind: 'scene', name: 'Dalsnibba', banner: NOR,
    climbs: [{ name: 'Dalsnibba', sub: 'From the fjord to the summit', fromM: 100, toM: 19990, slackM: 200 }, { name: 'The upper half', sub: 'Halvvegs → the summit', fromM: 10050, toM: 19990, slackM: 150 }, { name: 'Nibbevegen', sub: 'The toll road, between the snow walls', fromM: 16300, toM: 19990, slackM: 120 }],
    sprints: [{ name: 'Flydalsjuvet', sub: 'Under the famous view', a: 5300, b: 7100, lengthM: 600, maxAvg: 5 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'Dalsnibba'), h = seg(ctx, 'The upper half'), n = seg(ctx, 'Nibbevegen');
      sets.fjord = [['union', 'Hotel Union', 1000], ['flydal', 'Flydalsjuvet', 3670], ['knuten', 'Knuten', 5410], ['djupvatnet', 'Djupvasshytta', 15740]].map(([i, n, m]) => ctx.atPoint(i, n, m, 70));
      A.push({ id: 'fjord', name: 'Leaving the fjord', description: 'Ride past Flydalsjuvet and the Knuten loop to the lake at Djupvasshytta', icon: 'landmark', criteria: visit('fjord') });
      if (n) A.push({ id: 'nibbe', name: 'Walls of snow', description: 'Climb the toll road to Dalsnibba', icon: 'kom', criteria: n });
      if (h) A.push({ id: 'half', name: 'Half is plenty', description: 'Climb the upper half of Dalsnibba', icon: 'kom', criteria: h });
      if (c) { A.push({ id: 'summit', name: 'From fjord to sky', description: 'Climb Dalsnibba from the fjord to the summit', icon: 'kom', criteria: c }); A.push({ id: 'summit-100', name: 'Nibbe in a hundred', description: 'Climb Dalsnibba from the fjord in under 100 minutes', icon: 'kom', criteria: { ...c, maxS: 6000 } }); }
      return [...A, ...japanStage(ctx, 'Dalsnibba', 'Ride Frå fjord til fjell to the line at the summit'), ...standardAchievements(ctx, { name: 'Dalsnibba', ride: 20, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of the mountain' })];
    },
  },
  lofoten: {
    kind: 'scene', name: 'Lofoten', banner: NOR,
    climbs: [{ name: 'Under the wall', sub: 'Up onto the shelf above the sea', fromM: 14450, toM: 15280, slackM: 60, minGain: 18, minAvg: 1.8 }],
    sprints: [{ name: 'Flakstad', sub: 'Along the beach by moonlight', a: 700, b: 4200, lengthM: 800, maxAvg: 2 }, { name: 'Reinefjorden', sub: 'Straight at the lights of Reine', a: 21700, b: 24000, lengthM: 800, maxAvg: 2 }],
    achievements(ctx) {
      const A = [], { sets } = ctx;
      sets.villages = [['kakern', 'Kåkern bridge', 10360], ['hamnoy', 'Hamnøy', 19950], ['sakrisoy', 'Sakrisøy', 21310], ['reine', 'Reine', 24700]].map(([i, n, m]) => ctx.atPoint(i, n, m, 70));
      A.push({ id: 'villages', name: 'Lights in the windows', description: 'Ride over Kåkern bridge and through Hamnøy, Sakrisøy and Reine', icon: 'landmark', criteria: visit('villages') });
      return [...A, ...japanStage(ctx, 'Reine', 'Ride Nordlysrittet to the line at Reine'), ...standardAchievements(ctx, { name: 'Lofoten', ride: 25, total: [100, 500], firstKom: 'First summit prize', allSprints: 'Moonlight sprinter' })];
    },
  },
  // [alps, 17 Dec] the Switzerland and Austria row (the kit hangs on -stage, -setts, -climb, -bends, -summit, -towns: js/kit/catalog.js)
  tremola: {
    kind: 'scene', name: 'Tremola', banner: { kom: 'SALITA', summit: 'PASSO', sprint: 'SPRINT', finish: 'ARRIVO' },
    climbs: [{ name: 'The setts', sub: 'Val Tremola → the Gotthard Pass', fromM: 7050, toM: 11880, slackM: 120 }, { name: 'Motto Bartola', sub: 'Through the larches above Airolo', fromM: 900, toM: 5420, slackM: 150 }, { name: 'Gotthard Pass', sub: 'Airolo → the pass', fromM: 100, toM: 11880, slackM: 200 }],
    sprints: [],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'Gotthard Pass'), p = seg(ctx, 'The setts');
      sets.valley = [['motto', 'Motto Bartola', 5420], ['ponte', 'Val Tremola bridge', 7050], ['hospice', 'Gotthard hospice', 11770]].map(([i, n, m]) => ctx.atPoint(i, n, m, 60));
      A.push({ id: 'valley', name: 'The trembling valley', description: 'Ride past Motto Bartola and up the Val Tremola to the hospice', icon: 'landmark', criteria: visit('valley') });
      if (p) A.push({ id: 'setts', name: 'Stone by stone', description: 'Climb the granite setts of the Tremola', icon: 'kom', criteria: p });
      if (c) A.push({ id: 'gotthard-60', name: 'Express mail', description: 'Climb from Airolo to the Gotthard Pass in under 60 minutes', icon: 'kom', criteria: { ...c, maxS: 3600 } });
      return [...A, ...japanStage(ctx, 'the Gotthard Pass', 'Ride La Tremola to the line on the pass'), ...standardAchievements(ctx, { name: 'Tremola', ride: 12, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of the Gotthard' })];
    },
  },
  furka: {
    kind: 'scene', name: 'Furka Pass', banner: DACH,
    climbs: [{ name: 'Gletsch', sub: 'Beside the young Rhône', fromM: 1200, toM: 6410, slackM: 150, arch: false }, { name: 'Belvédère', sub: 'The famous bends to the hotel', fromM: 8300, toM: 13920, slackM: 150, arch: false }, { name: 'Furka Pass', sub: 'Oberwald → the pass', fromM: 500, toM: 16570, slackM: 200 }],
    sprints: [],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'Furka Pass');
      sets.rhone = [['oberwald', 'Oberwald', 250], ['gletsch', 'Gletsch', 6410], ['belvedere', 'Hotel Belvédère', 13920]].map(([i, n, m]) => ctx.atPoint(i, n, m, 70));
      A.push({ id: 'rhone', name: 'To the source', description: 'Follow the Rhône from Oberwald past Gletsch to the Belvédère', icon: 'landmark', criteria: visit('rhone') });
      if (c) { A.push({ id: 'climb', name: 'Over the Furka', description: 'Climb from Oberwald to the Furka Pass', icon: 'kom', criteria: c }); A.push({ id: 'climb-75', name: 'Before the ice melts', description: 'Climb to the Furka Pass in under 75 minutes', icon: 'kom', criteria: { ...c, maxS: 4500 } }); }
      return [...A, ...japanStage(ctx, 'the Furka Pass', 'Ride the Furka-Klassiker to the line on the pass'), ...standardAchievements(ctx, { name: 'Furka Pass', ride: 16, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of the Furka' })];
    },
  },
  glockner: {
    kind: 'scene', name: 'Grossglockner', banner: DACH,
    climbs: [{ name: 'Edelweiss-Spitze', sub: 'Ferleiten → the summit', fromM: 7070, toM: 21000, slackM: 200 }, { name: 'Hexenküche', sub: 'From the fifth bend to the Witches’ Kitchen', fromM: 13320, toM: 17110, slackM: 120 }, { name: 'The corkscrew', sub: 'Cobbles from the Fuscher Törl', fromM: 20000, toM: 21000, slackM: 60 }],
    sprints: [{ name: 'Fusch', sub: 'Up the flat valley', a: 500, b: 2300, lengthM: 600, maxAvg: 3 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'Edelweiss-Spitze');
      sets.bends = [9410, 9800, 10160, 10690, 13320, 13560, 14900, 15080, 16410, 16850, 17290, 19020, 19170, 19540].map((m, k) => ctx.atPoint(`kehre${k + 1}`, `Kehre ${k + 1}`, m, 50));
      A.push({ id: 'bends', name: 'Fourteen bends', description: 'Ride all fourteen numbered bends of the Grossglockner road', icon: 'landmark', criteria: visit('bends') });
      if (c) { A.push({ id: 'summit', name: 'Between the walls', description: 'Climb from Ferleiten to the Edelweiss-Spitze', icon: 'kom', criteria: c }); A.push({ id: 'summit-90', name: 'King of the Glockner', description: 'Climb from Ferleiten to the Edelweiss-Spitze in under 90 minutes', icon: 'kom', criteria: { ...c, maxS: 5400 } }); }
      return [...A, ...japanStage(ctx, 'the Edelweiss-Spitze', 'Ride the high road to the line at the summit'), ...standardAchievements(ctx, { name: 'Grossglockner', ride: 21, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of the Tauern' })];
    },
  },
  lavaux: {
    kind: 'scene', name: 'Lavaux', banner: LEMAN,
    climbs: [],
    sprints: [{ name: 'Montreux', sub: 'Along the flowered quays', a: 3300, b: 5600, lengthM: 800, maxAvg: 2 }, { name: 'The terraces', sub: 'Under the vines', a: 15400, b: 18800, lengthM: 800, maxAvg: 2 }, { name: 'Pully', sub: 'The run to Ouchy', a: 24600, b: 27200, lengthM: 800, maxAvg: 2 }],
    achievements(ctx) {
      const A = [], { sets } = ctx;
      sets.towns = [['chillon', 'Chillon', 150], ['montreux', 'Montreux', 2900], ['vevey', 'Vevey', 9900], ['saphorin', 'Saint-Saphorin', 14140], ['cully', 'Cully', 19950]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: 'towns', name: 'Three suns', description: 'Ride from Chillon past Montreux, Vevey and Saint-Saphorin to Cully', icon: 'landmark', criteria: visit('towns') });
      return [...A, ...japanStage(ctx, 'Ouchy', 'Ride the Grand Prix du Lac to the line at Ouchy'), ...standardAchievements(ctx, { name: 'Lavaux', ride: 28, total: [100, 500], allSprints: 'Lakeside sprinter' })];
    },
  },
  // [south africa, 17 Dec] the South Africa row (the kit hangs on -stage, -smits, -reserve, -climb, -pass, -chappies: js/kit/catalog.js)
  capepoint: {
    kind: 'scene', name: 'Cape Point', banner: CAPE,
    climbs: [{ name: 'Smitswinkel', sub: 'Up from False Bay', fromM: 9600, toM: 12750, slackM: 250 }, { name: 'The lighthouse', sub: 'The last rise to Cape Point', fromM: 22900, toM: 24150, slackM: 150 }],
    sprints: [{ name: 'Froggy Pond', sub: 'Past Boulders', a: 1900, b: 4200, lengthM: 600, maxAvg: 3 }, { name: 'Buffelsfontein', sub: 'Flat out through the reserve', a: 17200, b: 20400, lengthM: 800, maxAvg: 3 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'Smitswinkel');
      sets.reserve = [['boulders', 'Boulders', 1650], ['miller', 'Miller’s Point', 5710], ['gate', 'Reserve gate', 11720], ['buffels', 'Buffelsfontein', 18700]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: 'reserve', name: 'Penguins, then ostriches', description: 'Ride past Boulders and Miller’s Point into the reserve to Buffelsfontein', icon: 'landmark', criteria: visit('reserve') });
      if (c) A.push({ id: 'smits', name: 'Into the south-easter', description: 'Climb Smitswinkel on the Cape Point road', icon: 'kom', criteria: c });
      return [...A, ...japanStage(ctx, 'Cape Point', 'Ride the Cape Doctor Classic to the line under the lighthouse'), ...standardAchievements(ctx, { name: 'Cape Point', ride: 24, total: [100, 500], firstKom: 'First climber’s prize', allKoms: 'King of the Cape', allSprints: 'Peninsula sprinter' })];
    },
  },
  franschhoek: {
    kind: 'scene', name: 'Franschhoek Pass', banner: CAPE,
    climbs: [{ name: 'Franschhoek Pass', sub: 'From the village to the top', fromM: 900, toM: 7760, slackM: 250 }],
    sprints: [{ name: 'Orchards', sub: 'The run to the water', a: 16400, b: 19800, lengthM: 800, maxAvg: 3 }, { name: 'Theewaterskloof', sub: 'Beside the dam', a: 21600, b: 24200, lengthM: 800, maxAvg: 3 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'Franschhoek Pass');
      sets.vines = [['village', 'Franschhoek', 250], ['monument', 'Huguenot Monument', 790], ['top', 'Franschhoek Pass', 7760]].map(([i, n, m]) => ctx.atPoint(i, n, m, 70));
      A.push({ id: 'vines', name: 'Over the vines', description: 'Ride from Franschhoek past the Huguenot Monument to the top of the pass', icon: 'landmark', criteria: visit('vines') });
      if (c) { A.push({ id: 'climb', name: 'Olifantspad', description: 'Climb the Franschhoek Pass from the village', icon: 'kom', criteria: c }); A.push({ id: 'climb-30', name: 'First press', description: 'Climb the Franschhoek Pass in under 30 minutes', icon: 'kom', criteria: { ...c, maxS: 1800 } }); }
      return [...A, ...japanStage(ctx, 'Theewaterskloof', 'Ride the Winelands Harvest Classic to the line by the water'), ...standardAchievements(ctx, { name: 'Franschhoek Pass', ride: 25, total: [100, 500], firstKom: 'First climber’s prize', allKoms: 'King of the winelands', allSprints: 'Orchard sprinter' })];
    },
  },
  swartberg: {
    kind: 'scene', name: 'Swartberg Pass', banner: CAPE,
    climbs: [{ name: 'Swartberg Pass', sub: 'Gravel to Die Top', fromM: 9700, toM: 20560, slackM: 300 }, { name: 'The walls', sub: 'Hairpins on dry stone', fromM: 10600, toM: 15600, slackM: 250 }],
    sprints: [{ name: 'Karoo', sub: 'The flat out of Prince Albert', a: 1700, b: 5200, lengthM: 800, maxAvg: 3 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'Swartberg Pass');
      sets.pass = [['gravel', 'The end of the tar', 7210], ['teeberg', 'Teeberg', 15890], ['outol', 'Ou Tol', 18760]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: 'pass', name: 'Bain’s masterpiece', description: 'Ride the gravel past Teeberg and the old toll house', icon: 'landmark', criteria: visit('pass') });
      if (c) { A.push({ id: 'climb', name: 'Folded mountain', description: 'Climb the Swartberg Pass to Die Top', icon: 'kom', criteria: c }); A.push({ id: 'climb-60', name: 'Before the heat', description: 'Climb the Swartberg Pass in under 60 minutes', icon: 'kom', criteria: { ...c, maxS: 3600 } }); }
      return [...A, ...japanStage(ctx, 'Die Top', 'Ride Karoo to the Clouds to the line at Die Top'), ...standardAchievements(ctx, { name: 'Swartberg Pass', ride: 20, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of the Swartberg' })];
    },
  },
  chapmans: {
    kind: 'scene', name: 'Chapman’s Peak', banner: CAPE,
    climbs: [{ name: 'Chapman’s Peak', sub: 'Over the Atlantic', fromM: 1900, toM: 4420, slackM: 250 }, { name: 'Suikerbossie', sub: 'Up out of Hout Bay', fromM: 11600, toM: 14450, slackM: 250 }],
    sprints: [{ name: 'Camps Bay', sub: 'Under the palms', a: 22300, b: 23900, lengthM: 600, maxAvg: 3 }, { name: 'Sea Point', sub: 'Along the promenade', a: 27000, b: 29600, lengthM: 800, maxAvg: 2 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'Chapman’s Peak'), q = seg(ctx, 'Suikerbossie');
      sets.bays = [['hout', 'Hout Bay', 10400], ['camps', 'Camps Bay', 23300], ['clifton', 'Clifton', 25300], ['sea', 'Sea Point', 28000]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: 'bays', name: 'Four bays', description: 'Ride through Hout Bay, Camps Bay, Clifton and Sea Point', icon: 'landmark', criteria: visit('bays') });
      if (c) A.push({ id: 'chappies', name: 'Chappies', description: 'Climb Chapman’s Peak from Noordhoek', icon: 'kom', criteria: c });
      if (q) A.push({ id: 'suikerbossie', name: 'Sugarbush', description: 'Climb Suikerbossie out of Hout Bay in under 12 minutes', icon: 'kom', criteria: { ...q, maxS: 720 } });
      return [...A, ...japanStage(ctx, 'Green Point', 'Ride the Two Oceans Sunset Classic to the line at Green Point'), ...standardAchievements(ctx, { name: 'Chapman’s Peak', ride: 30, total: [100, 500], firstKom: 'First climber’s prize', allKoms: 'King of the coast road', allSprints: 'Promenade sprinter' })];
    },
  },
  // [australia, 17 Dec] the Australia row (the kit hangs on -stage, -wrecks, -ghost, -mundi, -climb, -valley, -coathanger: js/kit/catalog.js)
  apostles: {
    kind: 'scene', name: 'Twelve Apostles', banner: CAPE,
    climbs: [{ name: 'Gibson Hill', sub: 'Up to the cliff tops', fromM: 4000, toM: 7560, slackM: 250, minGain: 12, minAvg: 1.2 }, { name: 'Rutledge Hill', sub: 'Out of the creek', fromM: 12050, toM: 13550, slackM: 250 }],
    sprints: [{ name: 'Loch Ard', sub: 'Flat out behind the gorge', a: 8600, b: 10900, lengthM: 800, maxAvg: 3 }, { name: 'Port Campbell', sub: 'Down to the bay', a: 16200, b: 17700, lengthM: 600, maxAvg: 3 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'Gibson Hill');
      sets.wrecks = [['gibson', 'Gibson Steps', 5650], ['apostles', 'The Twelve Apostles', 6250], ['lochard', 'Loch Ard Gorge', 10220], ['sentinel', 'Sentinel Rock', 15160]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: 'wrecks', name: 'Shipwreck Coast', description: 'Ride past Gibson Steps, the Twelve Apostles, Loch Ard Gorge and Sentinel Rock', icon: 'landmark', criteria: visit('wrecks') });
      if (c) A.push({ id: 'gibson', name: 'Cliff top', description: 'Climb Gibson Hill to the Twelve Apostles', icon: 'kom', criteria: c });
      return [...A, ...japanStage(ctx, 'Port Campbell', 'Ride the Shipwreck Coast Classic to the line at Port Campbell'), ...standardAchievements(ctx, { name: 'Twelve Apostles', ride: 18, total: [100, 500], firstKom: 'First climber’s prize', allKoms: 'King of the cliffs', allSprints: 'Southern Ocean sprinter' })];
    },
  },
  silverton: {
    kind: 'scene', name: 'Silverton', banner: CAPE,
    climbs: [{ name: 'Mundi Mundi', sub: 'The rise to the lookout', fromM: 28950, toM: 29650, slackM: 200, minGain: 12, minAvg: 1.2 }],
    sprints: [{ name: 'Wills Street', sub: 'Out of Broken Hill', a: 1700, b: 3300, lengthM: 600, maxAvg: 3 }, { name: 'Umberumberka', sub: 'Through the dry creeks', a: 11000, b: 14000, lengthM: 800, maxAvg: 2 }, { name: 'Silverton', sub: 'Past the hotel', a: 24000, b: 25600, lengthM: 800, maxAvg: 2 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'Mundi Mundi');
      sets.ghost = [['argent', 'Argent Street', 260], ['creek', 'Umberumberka Creek', 11750], ['silverton', 'Silverton', 25300], ['ranges', 'Barrier Ranges', 28200]].map(([i, n, m]) => ctx.atPoint(i, n, m, 90));
      A.push({ id: 'ghost', name: 'Ghost town', description: 'Ride from Argent Street through Silverton to the Barrier Ranges', icon: 'landmark', criteria: visit('ghost') });
      if (c) A.push({ id: 'mundi', name: 'The curve of the earth', description: 'Climb to the Mundi Mundi lookout', icon: 'kom', criteria: c });
      return [...A, ...japanStage(ctx, 'Mundi Mundi', 'Ride the Silver City Sunset Race to the line at the lookout'), ...standardAchievements(ctx, { name: 'Silverton', ride: 31, total: [100, 500], firstKom: 'First climber’s prize', allSprints: 'Outback sprinter' })];
    },
  },
  falls: {
    kind: 'scene', name: 'Falls Creek', banner: CAPE,
    climbs: [{ name: 'Falls Creek', sub: 'Alpine ash to snow gums', fromM: 15650, toM: 29480, slackM: 300 }, { name: 'Kiewa Hill', sub: 'Out of Mount Beauty', fromM: 400, toM: 6050, slackM: 250 }],
    sprints: [{ name: 'Clover Flat', sub: 'Along the Kiewa', a: 10000, b: 11500, lengthM: 500, maxAvg: 5 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'Falls Creek');
      sets.valley = [['roper', 'Roper’s Lookout', 8450], ['bogong', 'Bogong', 14370], ['fainter', 'Fainter Creek', 15590], ['howmans', 'Howmans Gap', 25230]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: 'valley', name: 'Out of the fog', description: 'Ride up the Kiewa through Bogong to Howmans Gap', icon: 'landmark', criteria: visit('valley') });
      if (c) { A.push({ id: 'climb', name: 'High Country', description: 'Climb from Fainter Creek to Falls Creek', icon: 'kom', criteria: c }); A.push({ id: 'climb-60', name: 'Lifts open at nine', description: 'Climb from Fainter Creek to Falls Creek in under 60 minutes', icon: 'kom', criteria: { ...c, maxS: 3600 } }); }
      return [...A, ...japanStage(ctx, 'Falls Creek', 'Ride the High Country Classic to the line at Falls Creek'), ...standardAchievements(ctx, { name: 'Falls Creek', ride: 29, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of the High Country' })];
    },
  },
  sydney: {
    kind: 'scene', name: 'Sydney', banner: CAPE,
    climbs: [{ name: 'Harbour Bridge', sub: 'York Street to the crown of the arch', fromM: 5560, toM: 7380, slackM: 200, minGain: 12, minAvg: 1.2 }],
    sprints: [{ name: 'The Domain', sub: 'Under the figs', a: 1300, b: 2500, lengthM: 500, maxAvg: 2 }, { name: 'Walsh Bay', sub: 'Past the wharves', a: 11750, b: 12500, lengthM: 500, maxAvg: 2 }, { name: 'Circular Quay', sub: 'The run to the sails', a: 13350, b: 13900, lengthM: 300, maxAvg: 4 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'Harbour Bridge');
      sets.coathanger = [['north', 'Harbour Bridge, northbound', 7380], ['milsons', 'Milsons Point', 8280], ['south', 'Harbour Bridge, southbound', 9150]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      sets.postcards = [['chair', 'Mrs Macquarie’s Point', 2630], ['cathedral', 'St Mary’s Cathedral', 4130], ['hall', 'Town Hall', 4950], ['rocks', 'The Rocks', 12900], ['quay', 'Circular Quay', 13600]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: 'coathanger', name: 'Coathanger', description: 'Cross the Sydney Harbour Bridge both ways', icon: 'landmark', criteria: visit('coathanger') });
      A.push({ id: 'postcards', name: 'Five postcards', description: 'Ride past Mrs Macquarie’s Point, the cathedral, Town Hall, The Rocks and Circular Quay', icon: 'landmark', criteria: visit('postcards') });
      if (c) A.push({ id: 'arch', name: 'Under the arch', description: 'Climb from York Street to the middle of the Harbour Bridge', icon: 'kom', criteria: c });
      return [...A, ...japanStage(ctx, 'the Opera House', 'Ride the Harbour Lights Grand Prix to the line by the Opera House'), ...standardAchievements(ctx, { name: 'Sydney', ride: 14, total: [100, 500], firstKom: 'First climber’s prize', allSprints: 'Harbour sprinter' })];
    },
  },
  // [monaco, 27 Dec 2026] up to Casino Square, along the harbour (the kit hangs on -stage, -principaute: js/kit/catalog.js)
  monaco: {
    kind: 'scene', name: 'Monaco', banner: FR,
    climbs: [{ name: 'Beau Rivage', sub: 'Sainte-Dévote → Casino Square', fromM: 190, toM: 870, slackM: 40 }],
    sprints: [{ name: 'The harbour', sub: 'Out of the tunnel, along the yachts', a: 1950, b: 2340, lengthM: 350, maxAvg: 2 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, at = (i, n, m, r = 50) => ctx.atPoint(i, n, m, r);
      sets.principaute = [at('devote', 'Sainte-Dévote', 177), at('casino', 'Casino Square', 860), at('hairpin', 'The Hairpin', 1239), at('tunnel', 'The tunnel', 1700), at('rascasse', 'La Rascasse', 2884)];
      A.push({ id: 'principaute', name: 'La Principauté', description: 'Ride past Sainte-Dévote, Casino Square, the Hairpin, the tunnel and La Rascasse', icon: 'landmark', criteria: visit('principaute') });
      return [...A, ...frenchStage(ctx, 'the harbour straight', 'Ride the Critérium du Rocher to the line on the harbour'), ...standardAchievements(ctx, { name: 'Monaco', ride: 20, total: [100, 500], firstKom: 'Up to the Casino', allSprints: 'Fastest on the quay' })];
    },
  },
  // [lasvegas, 28 Dec 2026] no timed climb: the lap is level (the kit hangs on -stage, -lantern: js/kit/catalog.js)
  lasvegas: {
    kind: 'scene', name: 'Las Vegas', banner: US,
    climbs: [],
    sprints: [{ name: 'Backstage', sub: 'Behind the hotels, under the monorail', a: 580, b: 1330, lengthM: 600, maxAvg: 2 }, { name: 'The Strip', sub: 'Arch to arch, down the middle of it all', a: 3140, b: 4700, lengthM: 1200, maxAvg: 2 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, at = (i, n, m, r = 45) => ctx.atPoint(i, n, m, r);
      sets.signs = [at('comet', 'The Comet', 3172), at('marigold', 'The Marigold', 3268), at('hifi', 'The Hi-Fi', 3424), at('verbena', 'The Verbena', 3590), at('aurelia', 'The Aurelia', 3700), at('boreal', 'The Boreal', 3930), at('colibri', 'The Colibri', 4164), at('lumiere', 'The Lumière', 4341), at('celesta', 'The Celesta', 4560), at('lionheart', 'The Lionheart', 4758)];
      sets.finds = [at('chapel', 'The wedding at the chapel', 1206), at('magician', 'The magician', 3486), at('stilts', 'The stilt walkers', 3664), at('tortoise', 'The tortoise', 4016)];
      A.push({ id: 'signs', name: 'Ten names in lights', description: 'Ride past all ten resorts of the Strip', icon: 'landmark', criteria: visit('signs') });
      A.push({ id: 'finds', name: 'Late show', description: 'Pass the wedding, the magician, the stilt walkers and the tortoise', icon: 'landmark', criteria: visit('finds') });
      A.push({ id: 'lantern', name: 'The city switched on', description: 'See the great lantern by sunset, in the rain and under the fireworks: all three laps in one ride', icon: 'landmark', criteria: { type: 'distance', km: 18.5, scope: 'ride' } });
      return [...A, ...japanStage(ctx, 'Las Vegas', 'Ride the Desert Lights Criterium to the line'), ...standardAchievements(ctx, { name: 'Las Vegas', ride: 25, total: [100, 500], firstKom: 'First climber’s prize', allSprints: 'Fastest under the lights' })];
    },
  },
  // [philadelphia, 30 Dec 2026] no timed climb: the steps are one short push (the kit hangs on -stage, -nonstop, -orange: js/kit/catalog.js)
  philadelphia: {
    kind: 'scene', name: 'Philadelphia', banner: US,
    climbs: [],
    sprints: [{ name: 'Broad Street', sub: 'Straight at the tower', a: 14780, b: 15980, lengthM: 900, maxAvg: 2 }, { name: 'The Parkway', sub: 'All the way to the steps', a: 17080, b: 18065, lengthM: 800, maxAvg: 2 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, at = (i, n, m, r = 60) => ctx.atPoint(i, n, m, r);
      sets.orange = [at('orange', 'The orange', 559, 40)];
      sets.sights = [at('market', 'The market', 661), at('statehouse', 'Independence Hall', 2373), at('bridge', 'Under the great bridge', 3780), at('railway', 'Under the elevated railway', 6077), at('college', 'The college gate', 9587), at('boats', 'Boathouse Row', 12250), at('sunrise', 'Sunrise on Fairmount Avenue', 13977), at('cityhall', 'City Hall', 16220), at('steps', 'The museum steps', 18127)];
      sets.night = [at('press', 'The press at work', 1735, 50), at('packing', 'Through the packing house', 7260, 50), at('murals', 'The gym’s murals', 9483, 60), at('crew', 'The crew on dirt bikes', 10678, 80), at('band', 'The band on Fairmount Avenue', 14350, 50)];
      sets.finds = [at('gym', 'The man at the bag', 7416, 45), at('cat', 'The cat on the warm bonnet', 7751, 60), at('dray', 'The brewer’s horses', 10950, 45), at('milk', 'The milkman', 1399, 45)];
      A.push({ id: 'orange', name: 'Breakfast', description: 'Catch the orange in the market', icon: 'landmark', criteria: visit('orange') });
      A.push({ id: 'sights', name: 'Dark to gold', description: 'From the market in the dark past Independence Hall, the great bridge, the railway, the college, Boathouse Row and City Hall to the top of the steps', icon: 'landmark', criteria: visit('sights') });
      A.push({ id: 'finds', name: 'Early risers', description: 'Pass the milkman, the man at the bag, the cat on the warm bonnet and the brewer’s horses', icon: 'landmark', criteria: visit('finds') });
      A.push({ id: 'night', name: 'The city gets up', description: 'Pass the press, ride through the packing house, past the gym’s murals, along with the dirt bikes and by the band', icon: 'landmark', criteria: visit('night') });
      A.push({ id: 'nonstop', name: 'Not one stop', description: 'Ride from the first street to the top of the steps without a stop', icon: 'distance', criteria: { type: 'distance', km: 17.9, scope: 'ride', nonstop: true } });
      return [...A, ...japanStage(ctx, 'The museum steps', 'Reach the top of the museum steps'), ...standardAchievements(ctx, { name: 'Philadelphia', ride: 18, total: [100, 500], firstKom: 'First climber’s prize', allSprints: 'Rising pace' })];
    },
  },
  // [chicago, 28 Dec 2026] level from end to end, so no timed climb (the kit hangs on -stage, -bridge: js/kit/catalog.js)
  chicago: {
    kind: 'scene', name: 'Chicago', banner: US,
    climbs: [],
    sprints: [{ name: 'The open Drive', sub: 'Between the park and the lake, the storm behind you', a: 1880, b: 3160, lengthM: 1000, maxAvg: 2 }, { name: 'Michigan Avenue', sub: 'The long wall of lights', a: 14800, b: 15680, lengthM: 700, maxAvg: 2 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, at = (i, n, m, r = 60) => ctx.atPoint(i, n, m, r);
      sets.bridge = [at('bridge', 'The Franklin Street bridge', 12690)];
      sets.bridges = [at('mouth', 'The bridge at the river’s mouth', 3274), at('wells', 'The Wells Street bridge', 7975), at('franklin', 'The Franklin Street bridge', 12690), at('michigan', 'The Michigan Avenue bridge', 14700)];
      sets.sights = [at('planetarium', 'The planetarium', 30), at('pier', 'The pier and its wheel', 3500, 80), at('starling', 'The Starling', 10372), at('lower', 'The lower road', 11690), at('river', 'The river at sunset', 12250), at('towers', 'The two towers', 14545), at('fountain', 'Buckingham Fountain', 16640)];
      sets.finds = [at('bass', 'The bass player under the tracks', 8378, 45), at('pigeons', 'The pigeon man', 9325, 45), at('door', 'The stage door', 10402, 45), at('heron', 'The heron on its post', 12112, 45)];
      A.push({ id: 'bridge', name: 'Just in time', description: 'Cross the river as the bridge comes down', icon: 'landmark', criteria: visit('bridge') });
      A.push({ id: 'bridges', name: 'Four bridges', description: 'Ride over all four of the city’s river bridges in one evening', icon: 'landmark', criteria: visit('bridges') });
      A.push({ id: 'sights', name: 'Lake to Fountain', description: 'From the planetarium past the pier, the Starling, the lower road, the river and the two towers to the fountain', icon: 'landmark', criteria: visit('sights') });
      A.push({ id: 'finds', name: 'Street life', description: 'Pass the bass player, the pigeon man, the stage door and the heron', icon: 'landmark', criteria: visit('finds') });
      return [...A, ...japanStage(ctx, 'Buckingham Fountain', 'Ride the Lake to Fountain race to the line'), ...standardAchievements(ctx, { name: 'Chicago', ride: 15, total: [100, 500], firstKom: 'First climber’s prize', allSprints: 'Windy city sprinter' })];
    },
  },
  // [monza, 28 Dec 2026] no timed climb: the wood lies level (the kit hangs on -stage, -lamps: js/kit/catalog.js)
  monza: {
    kind: 'scene', name: 'Monza', banner: IT,
    climbs: [],
    sprints: [{ name: 'The back straight', sub: 'From the wood past the farm', a: 3700, b: 4640, lengthM: 800, maxAvg: 2 }, { name: 'The east straight', sub: 'Between the two bankings', a: 7330, b: 8180, lengthM: 700, maxAvg: 2 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, at = (i, n, m, r = 60) => ctx.atPoint(i, n, m, r);
      sets.bends = [at('grande', 'Curva Grande', 1150), at('roggia', 'The Roggia', 1700), at('lesmo', 'Lesmo', 2300), at('serraglio', 'Serraglio', 2900), at('parabolica', 'The Parabolica', 4900)];
      sets.finds = [at('temple', 'The temple', 1224), at('painter', 'The painter before the wall', 3080), at('farm', 'The farm', 4184), at('oldcar', 'The old racing car', 4306), at('cabin', 'The timekeepers’ cabin', 6418)];
      A.push({ id: 'bends', name: 'Five famous names', description: 'Ride the Curva Grande, the Roggia, Lesmo, Serraglio and the Parabolica', icon: 'landmark', criteria: visit('bends') });
      A.push({ id: 'finds', name: 'What the wood keeps', description: 'Pass the temple, the painter, the farm, the old racing car and the timekeepers’ cabin', icon: 'landmark', criteria: visit('finds') });
      A.push({ id: 'lamps', name: 'Hundreds of lamps', description: 'Ride round the old banking by night: both laps in one ride', icon: 'landmark', criteria: { type: 'distance', km: 19.5, scope: 'ride' } });
      return [...A, ...italianStage(ctx, 'Monza', 'Finish a lap in the park of Monza'), ...standardAchievements(ctx, { name: 'Monza', ride: 20, total: [100, 500], firstKom: 'First climber’s prize', allSprints: 'Fastest in the park' })];
    },
  },
  // [venice, 24 Dec 2026] the canal, the causeway, Burano (the kit hangs on -stage, -canalazzo, -laguna: js/kit/catalog.js)
  venice: {
    kind: 'scene', name: 'Venice and Burano', banner: IT,
    climbs: [],
    sprints: [{ name: 'Canal Grande', sub: 'Lamps to the Rialto', a: 900, b: 1700, lengthM: 600, maxAvg: 2 }, { name: 'The Causeway', sub: 'Into the sunrise', a: 6550, b: 7450, lengthM: 600, maxAvg: 2 }, { name: 'Burano', sub: 'Between the painted houses', a: 9150, b: 10300, lengthM: 500, maxAvg: 2 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, at = (i, n, m, r = 70) => ctx.atPoint(i, n, m, r);
      sets.canalazzo = [at('rialto', 'Rialto Bridge', 1838), at('salute', 'Santa Maria della Salute', 3420), at('ducale', 'The Doge’s Palace', 4060), at('sospiri', 'Bridge of Sighs', 4180), at('sanmarco', 'St Mark’s Square', 15440)];
      sets.laguna = [at('vetro', 'The glassmakers’ island', 6660), at('vigna', 'The garden island', 8130), at('burano', 'Burano’s leaning tower', 10156)];
      sets.ponti = [at('frari', 'Ponte dei Frari', 773), at('polo', 'Ponte San Polo', 2553), at('corto', 'Ponte Corto', 4809), at('arsenale', 'Ponte dell’Arsenale', 5202), at('longo', 'Ponte Longo', 8367), at('merletto', 'Ponte del Merletto', 9723), at('widmann', 'Ponte Widmann', 14564)];
      A.push({ id: 'canalazzo', name: 'La Serenissima', description: 'Ride past the Rialto, the Salute, the Doge’s Palace, the Bridge of Sighs and into St Mark’s Square', icon: 'landmark', criteria: visit('canalazzo') });
      A.push({ id: 'laguna', name: 'Island hopper', description: 'Cross the lagoon to the glassmakers, the garden island and Burano’s leaning tower', icon: 'landmark', criteria: visit('laguna') });
      A.push({ id: 'ponti', name: 'Seven bridges', description: 'Ride over seven of the small bridges of Venice and Burano', icon: 'landmark', criteria: visit('ponti') });
      return [...A, ...japanStage(ctx, 'St Mark’s Square', 'Ride the Gran Premio della Laguna to the line before the basilica'), ...standardAchievements(ctx, { name: 'Venice', ride: 15, total: [100, 500], firstKom: 'First climber’s prize', allSprints: 'Lagoon sprinter' })];
    },
  },
  // [guanajuato, 28 Dec 2026] up the Panorámica to the lookout, along the market street (the kit hangs on -stage, -lookout: js/kit/catalog.js)
  guanajuato: {
    kind: 'scene', name: 'Guanajuato', banner: { kom: 'REY DE LA MONTAÑA', summit: 'CIMA', sprint: 'SPRINT', finish: 'META' },
    climbs: [{ name: 'La Panorámica', sub: 'From the ravine to the lookout', fromM: 2240, toM: 3300, slackM: 60 }],
    sprints: [{ name: 'Calle del Mercado', sub: 'Under the cut paper', a: 1800, b: 2240, lengthM: 380, maxAvg: 2 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'La Panorámica'), at = (L, r = 60) => L.map(([i, n, m]) => ctx.atPoint(i, n, m, r));
      sets.ciudad = at([['teatro', 'Teatro Juárez', 250], ['mercado', 'The market', 1860], ['mirador', 'The lookout', 3290], ['presa', 'Presa de la Olla', 5500], ['paz', 'Plaza de la Paz', 60]]);
      sets.rio = at([['first', 'The old river bed', 1100], ['second', 'The painted vault', 1600], ['third', 'The tunnel of candles', 8100]]);
      A.push({ id: 'ciudad', name: 'City of silver', description: 'Ride past the Teatro Juárez, the market, the lookout, the old dam and the Plaza de la Paz', icon: 'landmark', criteria: visit('ciudad') });
      A.push({ id: 'rio', name: 'Under the town', description: 'Ride both streets that run beneath Guanajuato', icon: 'landmark', criteria: visit('rio') });
      if (c) A.push({ id: 'lookout', name: 'The whole town at your feet', description: 'Climb the Panorámica to the lookout', icon: 'kom', criteria: c });
      return [...A, ...japanStage(ctx, 'the Plaza de la Paz', 'Ride the Vuelta de las Velas to the line in the square of candles'), ...standardAchievements(ctx, { name: 'Guanajuato', ride: 16, total: [100, 500], firstKom: 'First over the Panorámica', allSprints: 'Fastest under the cut paper' })];
    },
  },
  // [cairo, 25 Dec 2026] the lanes, the river, the desert, the canyon, the temple (the kit hangs on -stage, -canyon, -secrets: js/kit/catalog.js)
  cairo: {
    kind: 'scene', name: 'Cairo and the Pyramids', banner: MISR,
    climbs: [{ name: 'The Red Canyon', sub: 'From the desert floor to the pass', fromM: 16363, toM: 18675, slackM: 120 }],
    sprints: [{ name: 'The Nile Bridge', sub: 'Over the river, into the sun', a: 4015, b: 4905, lengthM: 700, maxAvg: 2 }, { name: 'Beside the caravan', sub: 'Out of the shadow of the Step Pyramid', a: 14100, b: 15700, lengthM: 800, maxAvg: 2 }, { name: 'Avenue of Sphinxes', sub: 'From the temple gate to the Great Sphinx', a: 20760, b: 21900, lengthM: 800, maxAvg: 2 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'The Red Canyon'), at = (L) => L.map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      sets.sights = at([['gate', 'The great stone gate', 2084], ['nile', 'The Nile Bridge', 4460], ['step', 'The Step Pyramid', 13600], ['temple', 'The temple', 20560], ['sphinx', 'The Great Sphinx', 21840], ['pyramids', 'The pyramids', 22400]]);
      sets.villages = at([['first', 'The first mud-brick village', 7080], ['second', 'The second mud-brick village', 8060]]);
      sets.secrets = at([['king', 'The fallen king', 10628], ['wave', 'The mummy that waves', 20523], ['rider', 'The rider on the wall', 20543], ['bike', 'The mummy in training', 20629]]);
      A.push({ id: 'sights', name: 'Five thousand years', description: 'Ride through the stone gate, over the Nile, past the Step Pyramid, through the temple and past the Great Sphinx to the pyramids', icon: 'landmark', criteria: visit('sights') });
      A.push({ id: 'villages', name: 'The green line', description: 'Ride through both mud-brick villages before the desert begins', icon: 'landmark', criteria: visit('villages') });
      A.push({ id: 'secrets', name: 'Who goes there?', description: 'Ride past the fallen king, the rider on the temple wall and both mummies', icon: 'landmark', criteria: visit('secrets') });
      if (c) A.push({ id: 'canyon', name: 'Last red light', description: 'Climb the Red Canyon', icon: 'kom', criteria: c });
      return [...A, ...japanStage(ctx, 'the pyramids', 'Ride the Grand Prix of the Pyramids to the line below the three pyramids'), ...standardAchievements(ctx, { name: 'Cairo', ride: 22, total: [100, 500], firstKom: 'First climber’s prize', allSprints: 'Faster than the caravan' })];
    },
  },
  // [patagonia, 18 Dec] the Patagonia row (the kit hangs on -stage, -lakes, -steppe, -climb, -channel, -last: js/kit/catalog.js)
  paine: {
    kind: 'scene', name: 'Torres del Paine', banner: CAPE,
    climbs: [{ name: 'Alto Amarga', sub: 'Up out of the lake valley', fromM: 13300, toM: 14600, slackM: 250, minGain: 12, minAvg: 1.2 }, { name: 'Alto Nordenskjöld', sub: 'Over the rise behind the lake', fromM: 21050, toM: 23050, slackM: 250 }],
    sprints: [{ name: 'Lago Sarmiento', sub: 'Wind behind you, for once', a: 2500, b: 4300, lengthM: 800, maxAvg: 3 }, { name: 'Portería Sarmiento', sub: 'Past the rangers’ gate', a: 8300, b: 10500, lengthM: 600, maxAvg: 2 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'Alto Nordenskjöld');
      sets.lakes = [['sarmiento', 'Lago Sarmiento', 4200], ['cisnes', 'Laguna de los Cisnes', 16400], ['nordenskjold', 'Lago Nordenskjöld', 19900], ['pehoe', 'Lago Pehoé', 27350]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: 'lakes', name: 'Four blues', description: 'Ride past Lago Sarmiento, the Laguna de los Cisnes, Lago Nordenskjöld and Lago Pehoé', icon: 'landmark', criteria: visit('lakes') });
      if (c) A.push({ id: 'alto', name: 'Horns in sight', description: 'Climb the Alto Nordenskjöld', icon: 'kom', criteria: c });
      return [...A, ...japanStage(ctx, 'Lago Pehoé', 'Ride the Gran Premio del Viento to the line above Lago Pehoé'), ...standardAchievements(ctx, { name: 'Torres del Paine', ride: 28, total: [100, 500], firstKom: 'First climber’s prize', allKoms: 'King of the park', allSprints: 'Tailwind sprinter' })];
    },
  },
  chalten: {
    kind: 'scene', name: 'Fitz Roy', banner: CAPE,
    climbs: [{ name: 'Los Glaciares', sub: 'From the park gate up the valley', fromM: 12950, toM: 15950, slackM: 300, minGain: 12, minAvg: 1.2 }],
    sprints: [{ name: 'Ruta 23', sub: 'The straight line', a: 4000, b: 7500, lengthM: 1000, maxAvg: 2 }, { name: 'Río de las Vueltas', sub: 'Above the river', a: 17500, b: 20500, lengthM: 800, maxAvg: 2 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'Los Glaciares');
      sets.steppe = [['viedma', 'Lago Viedma', 3770], ['gate', 'Los Glaciares', 11300], ['vueltas', 'Río de las Vueltas', 20700], ['bridge', 'Río Fitz Roy', 22800]].map(([i, n, m]) => ctx.atPoint(i, n, m, 90));
      A.push({ id: 'steppe', name: 'First light', description: 'Ride from Lago Viedma through the park gate to the Río Fitz Roy', icon: 'landmark', criteria: visit('steppe') });
      if (c) A.push({ id: 'valley', name: 'Closer to the granite', description: 'Climb from the park gate up the valley', icon: 'kom', criteria: c });
      return [...A, ...japanStage(ctx, 'El Chaltén', 'Ride the Carrera del Granito to the line in El Chaltén'), ...standardAchievements(ctx, { name: 'Fitz Roy', ride: 23, total: [100, 500], firstKom: 'First climber’s prize', allSprints: 'Steppe sprinter' })];
    },
  },
  castillo: {
    kind: 'scene', name: 'Cerro Castillo', banner: CAPE,
    climbs: [{ name: 'Cuesta del Diablo', sub: 'Hairpins through the red lenga', fromM: 8600, toM: 15000, slackM: 300 }, { name: 'Villa Cerro Castillo', sub: 'Out of the village', fromM: 300, toM: 2700, slackM: 250 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'Cuesta del Diablo');
      sets.austral = [['arbolito', 'El Arbolito', 8600], ['diablo', 'Cuesta del Diablo lookout', 11200], ['hairpins', 'The hairpins', 12950]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: 'austral', name: 'Carretera Austral', description: 'Ride from El Arbolito past the Devil’s Slope lookout through the hairpins', icon: 'landmark', criteria: visit('austral') });
      if (c) { A.push({ id: 'climb', name: 'The Devil’s Slope', description: 'Climb the Cuesta del Diablo', icon: 'kom', criteria: c }); A.push({ id: 'climb-30', name: 'Before the leaves fall', description: 'Climb the Cuesta del Diablo in under 30 minutes', icon: 'kom', criteria: { ...c, maxS: 1800 } }); }
      return [...A, ...japanStage(ctx, 'Portezuelo Ibáñez', 'Ride the Subida del Diablo to the line on the pass'), ...standardAchievements(ctx, { name: 'Cerro Castillo', ride: 16, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of the castle' })];
    },
  },
  ushuaia: {
    kind: 'scene', name: 'Ushuaia', banner: CAPE,
    climbs: [{ name: 'Martial', sub: 'Up out of the town', fromM: 2500, toM: 5450, slackM: 250, minAvg: 1.5 }, { name: 'Park gate', sub: 'To Tierra del Fuego', fromM: 7000, toM: 10050, slackM: 250, minAvg: 1.5 }],
    sprints: [{ name: 'Canal Beagle', sub: 'Along the waterfront', a: 250, b: 1400, lengthM: 500, maxAvg: 2 }, { name: 'Lapataia', sub: 'Over the river', a: 18000, b: 19900, lengthM: 600, maxAvg: 2 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'Martial');
      sets.channel = [['lighthouse', 'The lighthouse', 800], ['kuanip', 'Kuanip bridge', 1610], ['pipo', 'Río Pipo', 6730]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      sets.last = [['train', 'The End of the World train', 8300], ['gate', 'Tierra del Fuego', 9950], ['beavers', 'The beaver dam', 14500], ['lapataia', 'Río Lapataia', 18400], ['bay', 'Bahía Lapataia', 22000]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: 'channel', name: 'Beagle Channel', description: 'Ride along the waterfront past the lighthouse to the Río Pipo', icon: 'landmark', criteria: visit('channel') });
      A.push({ id: 'last', name: 'The last road', description: 'Ride past the train, the park gate, the beaver dam and the Río Lapataia to the bay', icon: 'landmark', criteria: visit('last') });
      if (c) A.push({ id: 'martial', name: 'Snow on the roofs', description: 'Climb out of Ushuaia', icon: 'kom', criteria: c });
      return [...A, ...japanStage(ctx, 'Bahía Lapataia', 'Ride the Clásica del Fin del Mundo to the line where the road ends'), ...standardAchievements(ctx, { name: 'Ushuaia', ride: 22, total: [100, 500], firstKom: 'First climber’s prize', allKoms: 'King of the south', allSprints: 'Channel sprinter' })];
    },
  },
  // [new routes, 20 Dec 2026] five new roads (tools/newfive_scenes.py); the kit hangs on -stage and on each route's named achievements (js/kit/catalog.js)
  amalfi: {
    kind: 'scene', name: 'Amalfi Coast', banner: IT,
    climbs: [{ name: 'Above Positano', sub: 'Round the bay and up the cliffs', fromM: 900, toM: 5300, slackM: 300, minGain: 40, minAvg: 1.2 }, { name: 'Ravello', sub: 'Up through the lemon terraces', fromM: 17600, toM: 23200, slackM: 300 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'Ravello');
      sets.costiera = [['positano', 'Positano', 300], ['furore', 'Fiordo di Furore', 10400], ['amalfi', 'Amalfi', 16660], ['atrani', 'Atrani', 17470]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: 'costiera', name: 'La Costiera', description: 'Ride from Positano over the Fiordo di Furore to Amalfi and Atrani', icon: 'landmark', criteria: visit('costiera') });
      if (c) { A.push({ id: 'ravello', name: 'Above the gulf', description: 'Climb from Atrani to Ravello', icon: 'kom', criteria: c }); A.push({ id: 'ravello-25', name: 'Limoncello earned', description: 'Climb to Ravello in under 25 minutes', icon: 'kom', criteria: { ...c, maxS: 1500 } }); }
      return [...A, ...italianStage(ctx, 'Ravello', 'Ride the Giro della Costiera to the line in Ravello'), ...standardAchievements(ctx, { name: 'Amalfi Coast', ride: 24, total: [100, 500], firstKom: 'First climber’s prize', allKoms: 'King of the Costiera' })];
    },
  },
  tourmalet: {
    kind: 'scene', name: 'Col du Tourmalet', banner: FR,
    climbs: [{ name: 'Col du Tourmalet', sub: 'The giant of the Pyrenees, from Luz', fromM: 0, toM: 18700, slackM: 300 }, { name: 'Barèges to the col', sub: 'Out of the trees to 2,115 m', fromM: 7230, toM: 18700, slackM: 300 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'Col du Tourmalet'), b = seg(ctx, 'Barèges to the col');
      sets.geant = [['luz', 'Luz-Saint-Sauveur', 200], ['bareges', 'Barèges', 7230], ['super', 'Super-Barèges', 11160]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: 'geant', name: 'Up the Bastan', description: 'Ride from Luz-Saint-Sauveur through Barèges to Super-Barèges', icon: 'landmark', criteria: visit('geant') });
      if (c) { A.push({ id: 'climb', name: 'Le Géant', description: 'Climb the Col du Tourmalet from Luz-Saint-Sauveur', icon: 'kom', criteria: c }); A.push({ id: 'climb-90', name: 'Octave Lapize', description: 'Climb the Tourmalet in under 90 minutes', icon: 'kom', criteria: { ...c, maxS: 5400 } }); }
      if (b) A.push({ id: 'bareges', name: 'Out of Barèges', description: 'Climb from Barèges to the col', icon: 'kom', criteria: b });
      return [...A, ...frenchStage(ctx, 'Col du Tourmalet', 'Ride to the line on the Col du Tourmalet'), ...standardAchievements(ctx, { name: 'Col du Tourmalet', ride: 19, total: [100, 500], firstKom: 'First climber’s prize', allKoms: 'King of the Pyrenees' })];
    },
  },
  flanders: {
    kind: 'scene', name: 'Flemish Ardennes', banner: NLB,
    climbs: [{ name: 'Oude Kwaremont', sub: '2.2 km of cobbles', fromM: 10800, toM: 12500, slackM: 250, minAvg: 2 }, { name: 'Paterberg', sub: 'The cobbled wall', fromM: 13000, toM: 13850, slackM: 200 },
      { name: 'Koppenberg', sub: 'So steep the crowd walks beside you', fromM: 18400, toM: 19650, slackM: 200 },
      { name: 'Taaienberg', sub: 'Up the gutter', fromM: 24400, toM: 25850, slackM: 200 }],
    sprints: [{ name: 'The Scheldt', sub: 'Flat out along the river', a: 2000, b: 9000, lengthM: 800, maxAvg: 1.5 }, { name: 'Oudenaarde Markt', sub: 'Back into town', a: 28500, b: 32800, lengthM: 600, maxAvg: 1.5 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, k = seg(ctx, 'Koppenberg');
      sets.hellingen = [['kwaremont', 'Oude Kwaremont', 12400], ['paterberg', 'Paterberg', 13780], ['koppenberg', 'Koppenberg', 19600], ['taaienberg', 'Taaienberg', 25800]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: 'hellingen', name: 'De Ronde', description: 'Ride over the Oude Kwaremont, the Paterberg, the Koppenberg and the Taaienberg', icon: 'landmark', criteria: visit('hellingen') });
      if (k) A.push({ id: 'koppenberg', name: 'Feet on the pedals', description: 'Climb the Koppenberg', icon: 'kom', criteria: k });
      return [...A, ...japanStage(ctx, 'Oudenaarde', 'Ride the loop of the Flemish hills back to Oudenaarde'), ...standardAchievements(ctx, { name: 'Flemish Ardennes', ride: 33, total: [100, 500], firstKom: 'First helling', allKoms: 'King of the Flemish hills', allSprints: 'Kasseien sprinter' })];
    },
  },
  transfagarasan: {
    kind: 'scene', name: 'Transfăgărășan', banner: ROB,
    climbs: [{ name: 'Transfăgărășan', sub: 'From Cârțișoara to Bâlea Lac', fromM: 3000, toM: 30650, slackM: 300 }, { name: 'The hairpins', sub: 'The ladder up the Bâlea cirque', fromM: 22970, toM: 30650, slackM: 300 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'Transfăgărășan'), h = seg(ctx, 'The hairpins');
      sets.drum = [['cartisoara', 'Cârțișoara', 200], ['cascada', 'Bâlea Cascadă', 22970], ['lac', 'Bâlea Lac', 30600]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: 'drum', name: 'The best road in the world', description: 'Ride from Cârțișoara past the waterfall to Bâlea Lac', icon: 'landmark', criteria: visit('drum') });
      if (c) A.push({ id: 'climb', name: 'Over the Făgăraș', description: 'Climb the Transfăgărășan from the valley', icon: 'kom', criteria: c });
      if (h) A.push({ id: 'hairpins', name: 'The ladder', description: 'Climb the hairpins from Bâlea Cascadă to the lake', icon: 'kom', criteria: h });
      return [...A, ...japanStage(ctx, 'Bâlea Lac', 'Ride to the line by the glacier lake at 2,034 m'), ...standardAchievements(ctx, { name: 'Transfăgărășan', ride: 31, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of the Carpathians' })];
    },
  },
  icefields: {
    kind: 'scene', name: 'Icefields Parkway', banner: US,
    climbs: [{ name: 'Out of Lake Louise', sub: 'Up the Bow valley', fromM: 2150, toM: 4300, slackM: 200, minAvg: 1.2 }, { name: 'Bow Summit', sub: 'Over Peyto Lake', fromM: 18900, toM: 24160, slackM: 300, minAvg: 1.2 }],
    sprints: [{ name: 'Bow Valley', sub: 'Between the icefields', a: 15400, b: 18600, lengthM: 1000, maxAvg: 1.5 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'Bow Summit');
      sets.glaciers = [['hector', 'Hector Lake', 7000], ['crowfoot', 'Crowfoot Glacier', 14200], ['bowlake', 'Bow Lake', 17000]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: 'glaciers', name: 'Between the icefields', description: 'Ride past Hector Lake and the Crowfoot Glacier to Bow Lake', icon: 'landmark', criteria: visit('glaciers') });
      if (c) A.push({ id: 'summit', name: 'Peyto blue', description: 'Climb from Bow Lake to Bow Summit', icon: 'kom', criteria: c });
      return [...A, ...japanStage(ctx, 'Bow Summit', 'Ride the Icefields Parkway to the line on Bow Summit'), ...standardAchievements(ctx, { name: 'Icefields Parkway', ride: 24, total: [100, 500], firstKom: 'First climb', allKoms: 'King of the Rockies', allSprints: 'Parkway sprinter' })];
    },
  },
  // [iconic, 17 Dec] the World Classics (the kit hangs on -stage, -climb, -overlooks, -stops, -corners: js/kit/catalog.js)
  stelvio: {
    kind: 'scene', name: 'Stelvio', banner: IT,
    climbs: [{ name: 'Passo dello Stelvio', sub: 'Gomagoi to the pass', fromM: 6615, toM: 24190, slackM: 300 }, { name: 'La muraglia', sub: 'Franzenshöhe to the pass: the last twenty-two hairpins', fromM: 17910, toM: 24190, slackM: 250 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'Passo dello Stelvio'), w = seg(ctx, 'La muraglia');
      sets.bends = [['b48', 'Tornante 48', 8414], ['trafoi', 'Trafoi', 10388], ['weisser', 'Weisser Knott', 14531], ['franzen', 'Franzenshöhe', 17911], ['b1', 'Tornante 1', 23803]].map(([i, n, m]) => ctx.atPoint(i, n, m, 70));
      A.push({ id: 'bends', name: 'Count them', description: 'Ride every bend from number 48 to number 1', icon: 'landmark', criteria: visit('bends') });
      if (c) { A.push({ id: 'climb', name: 'Cima Classica', description: 'Climb from Gomagoi to the Passo dello Stelvio', icon: 'kom', criteria: c }); A.push({ id: 'climb-90', name: 'Grimpeur', description: 'Climb from Gomagoi to the Passo dello Stelvio in under 90 minutes', icon: 'kom', criteria: { ...c, maxS: 5400 } }); }
      if (w) A.push({ id: 'muraglia', name: 'The whole wall', description: 'Climb from Franzenshöhe to the pass', icon: 'kom', criteria: w });
      return [...A, ...italianStage(ctx, 'Passo dello Stelvio', 'Ride the Cima Classica to the line on the pass'), ...standardAchievements(ctx, { name: 'Stelvio', ride: 24, total: [100, 500], firstKom: 'First climber’s prize', allKoms: 'King of the Stelvio' })];
    },
  },
  haleakala: {
    kind: 'scene', name: 'Haleakalā', banner: US,
    climbs: [{ name: 'Haleakalā', sub: 'The park gate to the summit', fromM: 0, toM: 17500, slackM: 250 }, { name: 'Above Leleiwi', sub: 'The red miles to the crater rim', fromM: 11430, toM: 16600, slackM: 250 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'Haleakalā');
      sets.overlooks = [['halemauu', 'Halemauʻu', 7023], ['leleiwi', 'Leleiwi Overlook', 11430], ['kalahaku', 'Kalahaku Overlook', 13108], ['rim', 'The crater rim', 16583]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: 'overlooks', name: 'Four views', description: 'Ride past Halemauʻu, Leleiwi and Kalahaku to the crater rim', icon: 'landmark', criteria: visit('overlooks') });
      if (c) { A.push({ id: 'climb', name: 'House of the Sun', description: 'Climb from the park gate to the summit', icon: 'kom', criteria: c }); A.push({ id: 'climb-75', name: 'Before the sun is up', description: 'Climb from the park gate to the summit in under 75 minutes', icon: 'kom', criteria: { ...c, maxS: 4500 } }); }
      return [...A, ...japanStage(ctx, 'Puʻu ʻUlaʻula', 'Ride to the line at the summit of Haleakalā'), ...standardAchievements(ctx, { name: 'Haleakalā', ride: 17, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of the crater' })];
    },
  },
  wuling: {
    kind: 'scene', name: 'Wuling Pass', banner: NZL,
    climbs: [{ name: 'Wuling', sub: 'Dayuling to the pass', fromM: 4064, toM: 14126, slackM: 300 }, { name: 'The ramps of Hehuanshan', sub: 'Dayuling to Hongdoupo', fromM: 4300, toM: 7061, slackM: 250 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'Wuling');
      sets.stops = [['dayuling', 'Dayuling', 4064], ['xiaofengkou', 'Xiaofengkou', 9191], ['kenan', 'Kenan Pass', 11436], ['hehuan', 'Hehuan Lodge', 12782]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: 'stops', name: 'Over the ridge', description: 'Ride through Dayuling, Xiaofengkou and the Kenan Pass to the Hehuan lodge', icon: 'landmark', criteria: visit('stops') });
      if (c) { A.push({ id: 'climb', name: 'Highest road in Taiwan', description: 'Climb from Dayuling to Wuling', icon: 'kom', criteria: c }); A.push({ id: 'climb-50', name: 'Thin air', description: 'Climb from Dayuling to Wuling in under 50 minutes', icon: 'kom', criteria: { ...c, maxS: 3000 } }); }
      return [...A, ...japanStage(ctx, 'Wuling', 'Ride to the stone at Wuling, 3,275 m'), ...standardAchievements(ctx, { name: 'Wuling Pass', ride: 14, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of Hehuanshan' })];
    },
  },
  snaefell: {
    kind: 'scene', name: 'Snaefell Mountain', banner: US,
    climbs: [{ name: 'The Mountain', sub: 'Ramsey to Guthrie’s', fromM: 300, toM: 5000, slackM: 300 }],
    sprints: [{ name: 'The Mountain Mile', sub: 'Along the top', a: 6000, b: 9000, lengthM: 1000, maxAvg: 3 }, { name: 'Glencrutchery Road', sub: 'Past the grandstand', a: 21700, b: 22420, lengthM: 400, maxAvg: 3 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'The Mountain');
      sets.corners = [['hairpin', 'Ramsey Hairpin', 1140], ['gooseneck', 'The Gooseneck', 2719], ['bungalow', 'The Bungalow', 11403], ['windy', 'Windy Corner', 13932], ['creg', 'Creg-ny-Baa', 17149], ['signpost', 'Signpost Corner', 20636], ['governors', 'Governor’s Bridge', 21594]].map(([i, n, m]) => ctx.atPoint(i, n, m, 70));
      A.push({ id: 'corners', name: 'Seven corners', description: 'Ride Ramsey Hairpin, the Gooseneck, the Bungalow, Windy Corner, Creg-ny-Baa, Signpost Corner and Governor’s Bridge', icon: 'landmark', criteria: visit('corners') });
      if (c) { A.push({ id: 'climb', name: 'Up the Mountain', description: 'Climb from Ramsey to Guthrie’s', icon: 'kom', criteria: c }); A.push({ id: 'climb-20', name: 'Through the mist', description: 'Climb from Ramsey to Guthrie’s in under 20 minutes', icon: 'kom', criteria: { ...c, maxS: 1200 } }); }
      return [...A, ...japanStage(ctx, 'Douglas', 'Ride over the Mountain to the line at the Grandstand'), ...standardAchievements(ctx, { name: 'Snaefell Mountain', ride: 22, total: [100, 500], firstKom: 'First summit prize', allSprints: 'Fastest on the island' })];
    },
  },
  // [morocco, 17 Dec] the Morocco row (the kit hangs on -stage, -hamada, -kasbahs, -lacets, -climb, -villages, -gates: js/kit/catalog.js)
  merzouga: {
    kind: 'scene', name: 'Merzouga', banner: { ...ATLAS, finish: 'SPRINT' },
    sprints: [{ name: 'Tafilalet', sub: 'Out of the palms', a: 2500, b: 6500, lengthM: 1000, maxAvg: 2 }, { name: 'Hamada', sub: 'Flat out over the gravel', a: 15000, b: 20500, lengthM: 1000, maxAvg: 2 }, { name: 'Erg Chebbi', sub: 'Along the foot of the dunes', a: 33000, b: 36000, lengthM: 800, maxAvg: 2 }],
    achievements(ctx) {
      const A = [], { sets } = ctx;
      sets.hamada = [['gate', 'The gate of Rissani', 260], ['tresor', 'Tafilalet', 8130], ['reg', 'The edge of the desert', 21500], ['hassi', 'Hassilabied', 32600]].map(([i, n, m]) => ctx.atPoint(i, n, m, 90));
      A.push({ id: 'hamada', name: 'Nothing, then gold', description: 'Ride from the gate of Rissani over the hamada to Hassilabied', icon: 'landmark', criteria: visit('hamada') });
      return [...A, ...japanStage(ctx, 'Merzouga', 'Ride the Classique des Caravanes to the line at the dunes'), ...standardAchievements(ctx, { name: 'Merzouga', ride: 36, total: [100, 500], allSprints: 'Desert sprinter' })];
    },
  },
  dades: {
    kind: 'scene', name: 'Dadès Gorge', banner: ATLAS,
    climbs: [{ name: 'Les lacets', sub: 'The hairpins of the Dadès', fromM: 26900, toM: 29100, slackM: 250 }],
    sprints: [{ name: 'Boumalne', sub: 'Up the green valley', a: 2500, b: 6500, lengthM: 800, maxAvg: 3 }, { name: 'Aït Arbi', sub: 'Under the kasbahs', a: 17800, b: 21500, lengthM: 600, maxAvg: 3 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'Les lacets');
      sets.kasbahs = [['youl', 'Aït Youl', 7870], ['fingers', 'Doigts de singe', 17250], ['arbi', 'Kasbah Aït Arbi', 18090], ['oudinar', 'Aït Oudinar', 25050]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: 'kasbahs', name: 'A thousand kasbahs', description: 'Ride past Aït Youl, the monkey fingers and Aït Arbi to Aït Oudinar', icon: 'landmark', criteria: visit('kasbahs') });
      if (c) { A.push({ id: 'lacets', name: 'The postcard', description: 'Climb the hairpins of the Dadès', icon: 'kom', criteria: c }); A.push({ id: 'lacets-9', name: 'No time for the view', description: 'Climb the hairpins of the Dadès in under 9 minutes', icon: 'kom', criteria: { ...c, maxS: 540 } }); }
      return [...A, ...japanStage(ctx, 'Timzzillite', 'Ride the Course des Roses to the line above the hairpins'), ...standardAchievements(ctx, { name: 'Dadès Gorge', ride: 29, total: [100, 500], firstKom: 'First climber’s prize', allKoms: 'King of the gorge', allSprints: 'Valley sprinter' })];
    },
  },
  tichka: {
    kind: 'scene', name: 'Tizi n’Tichka', banner: ATLAS,
    climbs: [{ name: 'Tizi n’Tichka', sub: 'Taddert to the pass', fromM: 15740, toM: 31000, slackM: 300 }, { name: 'Imouzzer', sub: 'The steep bends', fromM: 19500, toM: 25400, slackM: 250 }],
    sprints: [{ name: 'Zerkten', sub: 'Through the walnuts', a: 300, b: 3000, lengthM: 600, maxAvg: 4 }],
    achievements(ctx) {
      const A = [], { sets } = ctx, c = seg(ctx, 'Tizi n’Tichka');
      sets.villages = [['zerkten', 'Zerkten', 200], ['taddert', 'Taddert', 15740], ['imouzzer', 'Imouzzer', 22300], ['view', 'Belvédère', 25650]].map(([i, n, m]) => ctx.atPoint(i, n, m, 80));
      A.push({ id: 'villages', name: 'Last tea at Taddert', description: 'Ride through Zerkten, Taddert and Imouzzer to the viewpoint', icon: 'landmark', criteria: visit('villages') });
      if (c) { A.push({ id: 'climb', name: 'Roof of the Atlas', description: 'Climb from Taddert to the Tizi n’Tichka', icon: 'kom', criteria: c }); A.push({ id: 'climb-55', name: 'Snow in sight', description: 'Climb from Taddert to the Tizi n’Tichka in under 55 minutes', icon: 'kom', criteria: { ...c, maxS: 3300 } }); }
      return [...A, ...japanStage(ctx, 'Tizi n’Tichka', 'Ride the Ronde des Neiges to the line on the pass'), ...standardAchievements(ctx, { name: 'Tizi n’Tichka', ride: 31, total: [100, 500], firstKom: 'First summit prize', allKoms: 'King of the High Atlas' })];
    },
  },
  marrakech: {
    kind: 'scene', name: 'Marrakech', banner: ATLAS,
    sprints: [{ name: 'Les palmiers', sub: 'Bab Doukkala → the north walls', a: 1900, b: 3100, lengthM: 500, maxAvg: 2 }, { name: 'Les remparts', sub: 'Under the east walls', a: 4200, b: 5700, lengthM: 500, maxAvg: 2 }, { name: 'Jemaa el-Fna', sub: 'The run to the Koutoubia', a: 9650, b: 10350, lengthM: 400, maxAvg: 2 }],
    achievements(ctx) {
      const A = [], { sets } = ctx;
      sets.gates = [['nkob', 'Bab Nkob', 860], ['doukkala', 'Bab Doukkala', 1650], ['khemis', 'Bab el Khemis', 3350], ['debbagh', 'Bab Debbagh', 5020], ['aylan', 'Bab Aylan', 5740], ['agnaou', 'Bab Agnaou', 9510]].map(([i, n, m]) => ctx.atPoint(i, n, m, 70));
      A.push({ id: 'gates', name: 'Six gates', description: 'Ride past Bab Nkob, Bab Doukkala, Bab el Khemis, Bab Debbagh, Bab Aylan and Bab Agnaou', icon: 'landmark', criteria: visit('gates') });
      return [...A, { id: 'stage', name: 'Finish!', description: 'Ride the Critérium des Remparts: two laps of the walls (20 km in one ride)', icon: 'distance', criteria: { type: 'distance', km: 20, scope: 'ride' } }, ...standardAchievements(ctx, { name: 'Marrakech', ride: 20, total: [100, 500], allSprints: 'Sprinter of the red city' })];
    },
  },
};
