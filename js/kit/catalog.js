// The rider's kit ([rider kit, 13 Dec 2026], owner: "competing KM18 you earn a Colombia national jersey. Completion of
// routes, races, xp should all contribute to earning new kit"). Pure data and rules — no DOM, no three.js:
//   KIT_ITEMS        every item: { id, slot, name, how (the line shown while it's locked), unlock, ...colours }
//   unlockedKit(f)   the ids a rider has earned, from their facts (kitFacts below): routes (by their achievements, so past
//                    rides count), races, segments, XP levels and achievements
//   resolveKit(c, u) the chosen ids → the colours the rider model wears (js/world/rider.js setKit), locked picks dropped
//   botKit(rand)     a random outfit for a bot (any item, locked or not: the road shows what there is to earn)
// Slots (owner's answer): jersey, shorts, frame, wheels. Designs are inspired by each place — no real crests, federation
// kits or sponsors' marks (owner's answer; the invented-names rule).
// Unlock rules: { type: 'default' } | { type: 'free' } (a skin tone) | { type: 'level', level } | { type: 'achievement', ids: [...] } (any of them; '*-x'
// matches an id ending in -x) | { type: 'segmentTop', kind: 'climb' | 'sprint' } | { type: 'race', place, minField }
// (that place or better, in a field of at least minField) — a list of rules: any one earns it.

export const KIT_SLOTS = ['jersey', 'shorts', 'frame', 'wheels', 'helmet', 'glasses', 'socks', 'skin'];   // ([rider body, 13 Dec] skin tone: every one free; [home, 14 Dec] helmet and socks)

export const KIT_ITEMS = [
  // ---------- jerseys: the house kit
  { id: 'jersey-bikefree', slot: 'jersey', name: 'bikefree', how: 'Your first kit', unlock: [{ type: 'default' }], a: '#ff7a1a', b: '#1f2a44', pattern: 'plain' },
  // ---------- jerseys: the owner's two, free from the start ([rider kit, 13 Dec] owner: "add the as jerseys. Unlocked by
  // default" — their logos from the owner's own files, models/logos/)
  { id: 'jersey-smurfit-westrock', slot: 'jersey', name: 'Smurfit WestRock', how: 'Free', unlock: [{ type: 'free' }], a: '#0e2350', b: '#4aa3f0', pattern: 'plain', logo: 'smurfit-westrock' },
  { id: 'jersey-schoeller', slot: 'jersey', name: 'Schoeller', how: 'Free', unlock: [{ type: 'free' }], a: '#f4f4f2', b: '#c8202a', pattern: 'plain', logo: 'schoeller' },
  // ---------- jerseys: the routes (each by its finish or summit achievement, so a ride done before this counts)
  { id: 'jersey-tricolor', slot: 'jersey', name: 'Tricolor del 18', how: 'Climb KM18 to the top', unlock: [{ type: 'achievement', ids: ['km18-km18', 'km18-stage'] }],
    a: '#fcd116', b: '#003893', p: '#003893', q: '#ce1126', pattern: 'bands3' },
  { id: 'jersey-lacets', slot: 'jersey', name: 'Les Lacets', how: "Finish the Alpe d'Huez stage", unlock: [{ type: 'achievement', ids: ['alpedhuez-stage', 'alpedhuez-alpe'] }],
    a: '#f3f3ee', b: '#1f4fa8', p: '#1f4fa8', pattern: 'sash' },
  { id: 'jersey-mariniere', slot: 'jersey', name: 'Marinière des Brumes', how: 'Ride through Kerbrume on the Côte des Brumes', unlock: [{ type: 'achievement', ids: ['lv-kerbrume', 'lv-grand-tour'] }],
    a: '#eef1f4', b: '#1d3f66', p: '#1d5a8c', pattern: 'hoops' },
  { id: 'jersey-canyon', slot: 'jersey', name: 'Kanab Canyon', how: 'Visit every sight of the Kanab country', unlock: [{ type: 'achievement', ids: ['outwest-all-sights'] }],
    a: '#e3a24a', b: '#4a2c22', p: '#a8432a', pattern: 'fade' },
  { id: 'jersey-logan', slot: 'jersey', name: 'Logan Pass', how: 'Reach Logan Pass on Going-to-the-Sun Road', unlock: [{ type: 'achievement', ids: ['goingtothesun-logan-pass', 'goingtothesun-crossing'] }],
    a: '#2c6e49', b: '#173d29', p: '#f2b134', pattern: 'fade' },
  { id: 'jersey-bixby', slot: 'jersey', name: 'Bixby Coast', how: 'Cross Bixby Bridge on Big Sur', unlock: [{ type: 'achievement', ids: ['bigsur-bixby'] }],
    a: '#1f6f8b', b: '#123f50', p: '#f2efe6', pattern: 'panel' },
  { id: 'jersey-three-rivers', slot: 'jersey', name: 'Three Rivers', how: 'Ride the Three Rivers loop in Pittsburgh', unlock: [{ type: 'achievement', ids: ['pgh-three-rivers', 'pgh-three-rivers-ride'] }],
    a: '#111214', b: '#111214', p: '#f5b800', pattern: 'hoops' },
  // ---------- jerseys: Colombia ([home, 14 Dec] owner: "Pico + Colombia jerseys")
  { id: 'jersey-aguila', slot: 'jersey', name: 'Águila', how: 'Reach the top of Pico de Águila', unlock: [{ type: 'achievement', ids: ['picodeaguila-pico'] }],
    a: '#1f6b3a', b: '#123f23', p: '#e0b23a', pattern: 'sash' },
  { id: 'jersey-colombia', slot: 'jersey', name: 'Colombia', how: 'Ride both Colombian climbs', unlock: [{ type: 'achievement', ids: ['general-region-co'] }],
    a: '#003893', b: '#ce1126', p: '#fcd116', pattern: 'panel' },
  // ---------- jerseys: racing and segments
  { id: 'jersey-climber', slot: 'jersey', name: 'Climber', how: 'Set the top time on a timed climb, or complete every climb on a map', unlock: [{ type: 'segmentTop', kind: 'climb' }, { type: 'achievement', ids: ['*-all-koms'] }],
    a: '#f6f6f2', b: '#d11f2a', p: '#d11f2a', pattern: 'polka' },
  { id: 'jersey-sprinter', slot: 'jersey', name: 'Sprinter', how: 'Set the top time on a sprint, or complete every sprint on a map', unlock: [{ type: 'segmentTop', kind: 'sprint' }, { type: 'achievement', ids: ['*-all-sprints'] }],
    a: '#2fa84f', b: '#16602b', pattern: 'plain' },
  { id: 'jersey-podium', slot: 'jersey', name: 'Podium', how: 'Finish a race in the top three', unlock: [{ type: 'race', place: 3, minField: 2 }],
    a: '#e6b422', b: '#7a5a0e', p: '#fbf7ea', pattern: 'panel' },
  { id: 'jersey-champion', slot: 'jersey', name: 'Champion', how: 'Win a race of 15 riders or more', unlock: [{ type: 'race', place: 1, minField: 15 }],
    a: '#f8f8f6', b: '#f8f8f6', pattern: 'rainbow' },
  // ---------- jerseys: tours ([home, 14 Dec] owner: "Race & tour kit": a classification's jersey held at a tour's end; a
  // jersey for each tour won — invented designs, no real race's)
  { id: 'jersey-lider', slot: 'jersey', name: 'Leader', how: 'Win a tour overall', unlock: [{ type: 'tour', kind: 'jersey', jersey: 'lider' }], a: '#e6b422', b: '#7a5a0e', p: '#fbf7ea', pattern: 'plain' },
  { id: 'jersey-puntos', slot: 'jersey', name: 'Points', how: 'Win the points jersey at a tour’s end', unlock: [{ type: 'tour', kind: 'jersey', jersey: 'puntos' }], a: '#2fa84f', b: '#16602b', pattern: 'plain' },
  { id: 'jersey-montana', slot: 'jersey', name: 'Mountains', how: 'Win the mountains jersey at a tour’s end', unlock: [{ type: 'tour', kind: 'jersey', jersey: 'montana' }], a: '#f6f6f2', b: '#d11f2a', p: '#d11f2a', pattern: 'polka' },
  { id: 'jersey-equipo', slot: 'jersey', name: 'Best team', how: 'Your team the best at a tour’s end', unlock: [{ type: 'tour', kind: 'jersey', jersey: 'equipo' }], a: '#f6d21a', b: '#1a1a1a', p: '#1a1a1a', pattern: 'panel' },
  { id: 'jersey-tour-valle', slot: 'jersey', name: 'Vuelta al Valle champion', how: 'Win the Vuelta al Valle', unlock: [{ type: 'tour', kind: 'win', tour: 'vuelta-al-valle' }], a: '#fcd116', b: '#003893', p: '#1f6b3a', q: '#ce1126', pattern: 'bands3' },
  { id: 'jersey-tour-alpine', slot: 'jersey', name: 'Alpine tour champion', how: 'Win the Alpine tour', unlock: [{ type: 'tour', kind: 'win', tour: 'alpine' }], a: '#f3f3ee', b: '#1f4fa8', p: '#c8202a', pattern: 'hoops' },
  { id: 'jersey-tour-westcoast', slot: 'jersey', name: 'West Coast champion', how: 'Win the West Coast tour', unlock: [{ type: 'tour', kind: 'win', tour: 'west-coast' }], a: '#1f6f8b', b: '#123f50', p: '#f2b134', pattern: 'fade' },
  { id: 'jersey-tour-upstate', slot: 'jersey', name: 'Upstate NY champion', how: 'Win the Upstate NY tour', unlock: [{ type: 'tour', kind: 'win', tour: 'upstate-ny' }], a: '#6b2d8f', b: '#2a1238', p: '#e8c547', pattern: 'sash' },
  // ([brumes tours, 14 Dec] the Côte des Brumes tours: a winner's jersey each in its biome's colours; the grand tour's
  //  jersey, finisher's socks, and a pearl frame for winning it and all four short ones)
  { id: 'jersey-tour-kerbrume', slot: 'jersey', name: 'Tour de Kerbrume champion', how: 'Win the Tour de Kerbrume', unlock: [{ type: 'tour', kind: 'win', tour: 'tour-kerbrume' }], a: '#5d6670', b: '#2c3238', p: '#e8d9a8', pattern: 'hoops' },
  { id: 'jersey-tour-pic', slot: 'jersey', name: 'Tour du Pic champion', how: 'Win the Tour du Pic', unlock: [{ type: 'tour', kind: 'win', tour: 'tour-pic' }], a: '#f4f6f8', b: '#2d5d8c', p: '#9cc6e8', pattern: 'fade' },
  { id: 'jersey-tour-braise', slot: 'jersey', name: "Île de Braise champion", how: "Win the Tour de l'Île de Braise", unlock: [{ type: 'tour', kind: 'win', tour: 'tour-braise' }], a: '#1b1a1c', b: '#1b1a1c', p: '#ff5a1f', pattern: 'fade' },
  { id: 'jersey-tour-dunes', slot: 'jersey', name: 'Tour des Dunes champion', how: 'Win the Tour des Dunes', unlock: [{ type: 'tour', kind: 'win', tour: 'tour-dunes' }], a: '#e3c48a', b: '#8a5a2b', p: '#2f8f8a', pattern: 'sash' },
  { id: 'jersey-tour-grand', slot: 'jersey', name: 'Grand Tour des Brumes champion', how: 'Win the Grand Tour des Brumes', unlock: [{ type: 'tour', kind: 'win', tour: 'grand-tour-brumes' }], a: '#e9edf0', b: '#3a4a5c', p: '#c9a227', q: '#7fa9c9', pattern: 'bands3' },
  { id: 'jersey-tour-winner', slot: 'jersey', name: 'Tour winner', how: 'Win a tour of your own', unlock: [{ type: 'tour', kind: 'win', tour: 'custom' }], a: '#0e0f12', b: '#0e0f12', p: '#e6b422', pattern: 'panel' },
  // ---------- jerseys: levels
  { id: 'jersey-club', slot: 'jersey', name: 'Club', how: 'Reach level 3', unlock: [{ type: 'level', level: 3 }], a: '#1f3f7a', b: '#14284f', p: '#7ec8e3', pattern: 'hoops' },
  { id: 'jersey-retro', slot: 'jersey', name: 'Retro wool', how: 'Reach level 30', unlock: [{ type: 'level', level: 30 }], a: '#e9dfc8', b: '#5b2a1e', p: '#7a1f1f', q: '#1f3550', pattern: 'bands3' },
  { id: 'jersey-hivis', slot: 'jersey', name: 'Hi-vis', how: 'Reach level 35', unlock: [{ type: 'level', level: 35 }], a: '#d7ff1e', b: '#16171a', p: '#16171a', pattern: 'panel' },
  { id: 'jersey-legend', slot: 'jersey', name: 'Legend', how: 'Reach level 50', unlock: [{ type: 'level', level: 50 }], a: '#111214', b: '#111214', p: '#d4a72c', pattern: 'hoops' },
  { id: 'jersey-pro', slot: 'jersey', name: 'Pro team', how: 'Reach level 10', unlock: [{ type: 'level', level: 10 }], a: '#101113', b: '#101113', p: '#c7f000', pattern: 'sash' },
  // ---------- shorts
  { id: 'shorts-black', slot: 'shorts', name: 'Black', how: 'Your first kit', unlock: [{ type: 'default' }], color: '#121418' },
  { id: 'shorts-navy', slot: 'shorts', name: 'Navy', how: 'Reach level 4', unlock: [{ type: 'level', level: 4 }], color: '#1c2b4a' },
  { id: 'shorts-white', slot: 'shorts', name: 'White', how: 'Reach level 12', unlock: [{ type: 'level', level: 12 }], color: '#e8e7e2' },
  // ([1.2.1] the levels after 15: something every 2–3 levels)
  { id: 'shorts-burgundy', slot: 'shorts', name: 'Burgundy', how: 'Reach level 22', unlock: [{ type: 'level', level: 22 }], color: '#5b1a24' },
  { id: 'shorts-olive', slot: 'shorts', name: 'Olive', how: 'Reach level 37', unlock: [{ type: 'level', level: 37 }], color: '#4a5232' },
  // ---------- frames (main colour, accents)
  { id: 'frame-bikefree', slot: 'frame', name: 'bikefree', how: 'Your first bike', unlock: [{ type: 'default' }], a: '#1f2a44', b: '#ff7a1a' },
  { id: 'frame-rosso', slot: 'frame', name: 'Rosso', how: 'Reach level 5', unlock: [{ type: 'level', level: 5 }], a: '#b3121f', b: '#f4f4f0' },
  { id: 'frame-gold', slot: 'frame', name: 'Gold', how: 'Reach level 20', unlock: [{ type: 'level', level: 20 }], a: '#c9a227', b: '#1a1a1a' },
  { id: 'frame-chrome', slot: 'frame', name: 'Chrome', how: 'Reach level 40', unlock: [{ type: 'level', level: 40 }], a: '#c9ced4', b: '#2b2b2b' },
  { id: 'frame-brumes', slot: 'frame', name: 'Pearl Brumes', how: 'Win the Grand Tour des Brumes and all four Côte des Brumes tours', unlock: [{ type: 'tour', kind: 'winAll', tours: ['grand-tour-brumes', 'tour-kerbrume', 'tour-pic', 'tour-braise', 'tour-dunes'] }], a: '#eef0f2', b: '#9fb4c8' },
  { id: 'frame-carbon-gold', slot: 'frame', name: 'Carbon and gold', how: 'Reach level 15', unlock: [{ type: 'level', level: 15 }], a: '#1a1a1c', b: '#d4a72c' },
  // ---------- wheels (the rims)
  { id: 'wheels-black', slot: 'wheels', name: 'Black rims', how: 'Your first wheels', unlock: [{ type: 'default' }], color: '#16171a' },
  { id: 'wheels-carbon', slot: 'wheels', name: 'Carbon rims', how: 'Reach level 25', unlock: [{ type: 'level', level: 25 }], color: '#2a2a2c' },
  { id: 'wheels-gold', slot: 'wheels', name: 'Gold rims', how: 'Reach level 45', unlock: [{ type: 'level', level: 45 }], color: '#c9a227' },
  { id: 'wheels-white', slot: 'wheels', name: 'White rims', how: 'Reach level 8', unlock: [{ type: 'level', level: 8 }], color: '#e9e9e6' },
  // ---------- helmets ([home, 14 Dec] owner: "New slots": the helmet's colour; "Kit colours" follows the jersey, as before)
  { id: 'helmet-kit', slot: 'helmet', name: 'Kit colours', how: 'Your first helmet', unlock: [{ type: 'default' }], color: null },
  { id: 'helmet-white', slot: 'helmet', name: 'White', how: 'Free', unlock: [{ type: 'free' }], color: '#eeeeea' },
  { id: 'helmet-black', slot: 'helmet', name: 'Black', how: 'Free', unlock: [{ type: 'free' }], color: '#151618' },
  { id: 'helmet-red', slot: 'helmet', name: 'Red', how: 'Reach level 6', unlock: [{ type: 'level', level: 6 }], color: '#c8202a' },
  { id: 'helmet-gold', slot: 'helmet', name: 'Gold', how: 'Win a race', unlock: [{ type: 'race', place: 1, minField: 2 }], color: '#d4a72c' },
  { id: 'helmet-blue', slot: 'helmet', name: 'Blue', how: 'Reach level 17', unlock: [{ type: 'level', level: 17 }], color: '#1f5fbf' },   // ([1.2.1])
  { id: 'helmet-green', slot: 'helmet', name: 'Racing green', how: 'Reach level 32', unlock: [{ type: 'level', level: 32 }], color: '#1f4d36' },
  { id: 'helmet-chrome', slot: 'helmet', name: 'Chrome', how: 'Reach level 47', unlock: [{ type: 'level', level: 47 }], color: '#c9ced4' },
  // ---------- glasses ([home, 14 Dec] the aero visor's lens: the eyes are behind it)
  { id: 'glasses-dark', slot: 'glasses', name: 'Dark lens', how: 'Your first visor', unlock: [{ type: 'default' }], color: null },
  { id: 'glasses-smoke', slot: 'glasses', name: 'Smoke', how: 'Free', unlock: [{ type: 'free' }], color: '#4a4d52' },
  { id: 'glasses-gold', slot: 'glasses', name: 'Gold mirror', how: 'Reach level 11', unlock: [{ type: 'level', level: 11 }], color: '#d9a62a' },
  { id: 'glasses-blue', slot: 'glasses', name: 'Blue mirror', how: 'Reach level 13', unlock: [{ type: 'level', level: 13 }], color: '#2a7fd9' },
  { id: 'glasses-red', slot: 'glasses', name: 'Fire mirror', how: 'Finish a tour', unlock: [{ type: 'tour', kind: 'finish' }], color: '#e0482a' },
  { id: 'glasses-green', slot: 'glasses', name: 'Green mirror', how: 'Reach level 42', unlock: [{ type: 'level', level: 42 }], color: '#2fae6a' },   // ([1.2.1])
  // ---------- socks (a band above the shoe)
  { id: 'socks-none', slot: 'socks', name: 'No socks', how: 'Your first kit', unlock: [{ type: 'default' }], color: null },
  { id: 'socks-white', slot: 'socks', name: 'White', how: 'Free', unlock: [{ type: 'free' }], color: '#f0efe9' },
  { id: 'socks-black', slot: 'socks', name: 'Black', how: 'Free', unlock: [{ type: 'free' }], color: '#151618' },
  { id: 'socks-brumes', slot: 'socks', name: 'Brumes finisher', how: 'Finish the Grand Tour des Brumes', unlock: [{ type: 'tour', kind: 'finish', tour: 'grand-tour-brumes' }], color: '#7fa9c9' },
  { id: 'socks-fluo', slot: 'socks', name: 'Fluo', how: 'Reach level 7', unlock: [{ type: 'level', level: 7 }], color: '#d7ff1e' },
  { id: 'socks-orange', slot: 'socks', name: 'bikefree orange', how: 'Reach level 9', unlock: [{ type: 'level', level: 9 }], color: '#ff7a1a' },
  { id: 'socks-red', slot: 'socks', name: 'Red', how: 'Reach level 27', unlock: [{ type: 'level', level: 27 }], color: '#c8202a' },   // ([1.2.1])
  // ---------- skin tones ([rider body, 13 Dec] owner: "skin tone"; all free to choose)
  { id: 'skin-1', slot: 'skin', name: 'Light', how: 'Free', unlock: [{ type: 'free' }], color: '#f1cfb3' },
  { id: 'skin-2', slot: 'skin', name: 'Fair', how: 'Free', unlock: [{ type: 'free' }], color: '#e5b893' },
  { id: 'skin-3', slot: 'skin', name: 'Medium', how: 'Free', unlock: [{ type: 'default' }], color: '#d6a07c' },
  { id: 'skin-4', slot: 'skin', name: 'Olive', how: 'Free', unlock: [{ type: 'free' }], color: '#b98260' },
  { id: 'skin-5', slot: 'skin', name: 'Brown', how: 'Free', unlock: [{ type: 'free' }], color: '#8d5a3c' },
  { id: 'skin-6', slot: 'skin', name: 'Deep', how: 'Free', unlock: [{ type: 'free' }], color: '#5e3a26' },
];

export const KIT_BY_ID = Object.fromEntries(KIT_ITEMS.map((i) => [i.id, i]));
export const DEFAULT_KIT = { jersey: 'jersey-bikefree', shorts: 'shorts-black', frame: 'frame-bikefree', wheels: 'wheels-black', helmet: 'helmet-kit', glasses: 'glasses-dark', socks: 'socks-none', skin: 'skin-3' };
/** Items to earn (not the defaults, not the free skin tones). */
export const EARNABLE = KIT_ITEMS.filter((i) => !i.unlock.some((r) => r.type === 'default' || r.type === 'free'));

const idMatch = (pat, id) => (pat.startsWith('*') ? id.endsWith(pat.slice(1)) : id === pat);

/**
 * The facts a rider's unlocks come from: { level, achievements: Set of unlocked ids, segmentTop: { climb, sprint },
 * races: [{ place, field }] }. awards: saved XP awards ([{ items: [{ kind, label }] }]); achievements: the data layer's
 * records ([{ achievementId, unlockedAt }]). (Read from the award lines: a ride saved before this counts too.)
 */
export function kitFacts({ level = 1, achievements = [], awards = [] } = {}) {
  const f = { level, achievements: new Set(achievements.filter((a) => a.unlockedAt).map((a) => a.achievementId)), segmentTop: { climb: false, sprint: false }, races: [], tours: [] };
  for (const a of awards) for (const i of a.items || []) {
    if (i.kind === 'segment' && /top time/.test(i.label)) f.segmentTop[/^KOM/.test(i.label) ? 'climb' : 'sprint'] = true;
    if (i.kind === 'race') { const m = /(\d+)\D+of (\d+)/.exec(i.label); if (i.race) f.races.push({ place: i.race.place, field: i.race.field }); else if (m) f.races.push({ place: +m[1], field: +m[2] }); }
    if (i.kind === 'tour' && i.tour) f.tours.push(i.tour);   // ([home, 14 Dec] a tour's end)
  }
  return f;
}

/** Does one rule hold for these facts? */
function ruleHolds(r, f) {
  switch (r.type) {
    case 'default': case 'free': return true;
    case 'level': return f.level >= r.level;
    case 'achievement': return r.ids.some((p) => [...f.achievements].some((id) => idMatch(p, id)));
    case 'segmentTop': return !!f.segmentTop?.[r.kind];
    case 'race': return (f.races || []).some((x) => x.place <= r.place && x.field >= (r.minField || 1));
    case 'tour':
      if (r.kind === 'winAll') return r.tours.every((id) => (f.tours || []).some((t) => t.id === id && t.gcPlace === 1));   // ([brumes tours] each of them won)
      return (f.tours || []).some((t) => (r.kind === 'finish' ? !r.tour || t.id === r.tour : r.kind === 'jersey' ? (t.jerseys || []).includes(r.jersey)
      : r.kind === 'win' ? t.gcPlace === 1 && (r.tour === 'custom' ? t.custom : t.id === r.tour) : false));
    default: return false;
  }
}

/** The set of item ids these facts have earned. */
export function unlockedKit(f) {
  return new Set(KIT_ITEMS.filter((i) => i.unlock.some((r) => ruleHolds(r, f))).map((i) => i.id));
}

/** The chosen ids ({ jersey, shorts, frame, wheels }), each kept only if earned (else the default) — the choice cleaned. */
export function cleanChoice(choice = {}, unlocked = null) {
  const out = {};
  for (const slot of KIT_SLOTS) {
    const id = choice?.[slot], it = KIT_BY_ID[id];
    out[slot] = it && it.slot === slot && (!unlocked || unlocked.has(id)) ? id : DEFAULT_KIT[slot];
  }
  return out;
}

/** The colours for js/world/rider.js setKit from a cleaned choice. */
export function resolveKit(choice) {
  const c = cleanChoice(choice), J = KIT_BY_ID[c.jersey], F = KIT_BY_ID[c.frame];
  return { jersey: { a: J.a, b: J.b, p: J.p || J.a, q: J.q || J.b, pattern: J.pattern || 'plain', ...(J.logo ? { logo: J.logo } : {}) }, shorts: KIT_BY_ID[c.shorts].color, frame: { a: F.a, b: F.b }, wheels: KIT_BY_ID[c.wheels].color, skin: KIT_BY_ID[c.skin].color,
    helmet: KIT_BY_ID[c.helmet]?.color ?? null, glasses: KIT_BY_ID[c.glasses]?.color ?? null, socks: KIT_BY_ID[c.socks]?.color ?? null };
}

/** A random outfit for a bot: any items (locked ones too). rand: () → [0, 1). */
export function botKit(rand = Math.random) {
  const pick = (slot) => { const l = KIT_ITEMS.filter((i) => i.slot === slot); return l[Math.floor(rand() * l.length)].id; };
  return resolveKit({ jersey: pick('jersey'), shorts: rand() < .7 ? 'shorts-black' : pick('shorts'), frame: pick('frame'), wheels: pick('wheels'), skin: pick('skin'),
    helmet: rand() < .4 ? 'helmet-kit' : pick('helmet'), glasses: rand() < .5 ? 'glasses-dark' : pick('glasses'), socks: rand() < .3 ? 'socks-none' : pick('socks') });   // ([home, 14 Dec] bots get helmets and socks too)
}

/** Items newly earned: in `after` and not in `before` (for the summary's card). */
export function newlyUnlocked(before, after) {
  return EARNABLE.filter((i) => after.has(i.id) && !before.has(i.id));
}
