// [rider kit, 13 Dec 2026] js/kit/catalog.js: the items, what earns them (routes by achievement, races, segments, levels),
// the choice cleaned against what's earned, the colours resolved, bots' outfits.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync } from 'node:fs';
import { KIT_ITEMS, KIT_SLOTS, DEFAULT_KIT, kitFacts, unlockedKit, cleanChoice, resolveKit, botKit, newlyUnlocked } from '../js/kit/catalog.js';
import { LEVEL_UNLOCKS } from '../js/xp.js';

const HEX = /^#[0-9a-f]{6}$/i, PATTERNS = ['plain', 'bands3', 'hoops', 'polka', 'sash', 'panel', 'rainbow', 'fade', 'aguayo', 'azulejo', 'seigaiha', 'meandros', 'fern', 'knit', 'edelweiss', 'protea', 'wattle', 'zellige', 'palma', 'cardon', 'hairpins', 'storm', 'chequer'];

test('every item: a slot, a name, how to earn it, rules and colours; one default per slot; ids unique', () => {
  assert.equal(new Set(KIT_ITEMS.map((i) => i.id)).size, KIT_ITEMS.length);
  for (const i of KIT_ITEMS) {
    assert.ok(KIT_SLOTS.includes(i.slot) || i.slot === 'emote', i.id); assert.ok(i.name && i.how && i.unlock.length, i.id);   // ([1.3.1] emotes: played, not a slot worn)
    for (const c of [i.a, i.b, i.p, i.q, i.color].filter(Boolean)) assert.match(c, HEX, i.id);
    if (i.slot === 'jersey') assert.ok(PATTERNS.includes(i.pattern), i.id);
  }
  for (const s of KIT_SLOTS) assert.equal(KIT_ITEMS.filter((i) => i.slot === s && i.unlock.some((r) => r.type === 'default')).length, 1, s);
  assert.equal(KIT_ITEMS.filter((i) => i.slot === 'skin').length, 6, 'six skin tones, all free');
  for (const i of KIT_ITEMS.filter((x) => x.logo)) assert.ok(existsSync(new URL(`../models/logos/${i.logo}.png`, import.meta.url)), i.id);
  assert.ok(KIT_ITEMS.length >= 15);
});

test('a new rider has the defaults only; the choice falls back to them', () => {
  const u = unlockedKit(kitFacts());
  const free = new Set(KIT_ITEMS.filter((i) => i.unlock.some((r) => r.type === 'free')).map((i) => i.id));   // ([home, 14 Dec] skin tones, the logo jerseys, plain helmets and socks)
  assert.deepEqual([...u].filter((id) => !free.has(id) && id !== 'emote-arms-up').sort(), Object.values(DEFAULT_KIT).filter((id) => !free.has(id)).sort());   // ([1.3.1] and the first emote)
  assert.ok(['skin-1', 'skin-6', 'jersey-smurfit-westrock', 'jersey-schoeller'].every((id) => u.has(id)), 'every skin tone and the two logo jerseys free');
  assert.equal(resolveKit({ jersey: 'jersey-schoeller' }).jersey.logo, 'schoeller');
  assert.deepEqual(cleanChoice({ jersey: 'jersey-tricolor', frame: 'nope', shorts: 'jersey-club' }, u), DEFAULT_KIT);
});

test('KM18 to the top earns the tricolour (also from a ride saved before the kit existed: its achievement)', () => {
  const f = kitFacts({ achievements: [{ achievementId: 'km18-km18', unlockedAt: 1 }, { achievementId: 'km18-km18-hour', unlockedAt: null }] });
  const u = unlockedKit(f);
  assert.ok(u.has('jersey-tricolor'));
  assert.ok(!u.has('jersey-lacets'));
  assert.equal(cleanChoice({ jersey: 'jersey-tricolor' }, u).jersey, 'jersey-tricolor');
});

test('races, segment top times, every-climb achievements and levels', () => {
  const awards = [{ items: [{ kind: 'race', label: 'Race · 2nd of 12', xp: 1 }, { kind: 'segment', label: 'KOM · La curva (first time, top time)', xp: 1 }] }];
  let u = unlockedKit(kitFacts({ level: 5, awards }));
  for (const id of ['jersey-podium', 'jersey-climber', 'jersey-club', 'shorts-navy', 'frame-rosso']) assert.ok(u.has(id), id);
  for (const id of ['jersey-champion', 'jersey-sprinter', 'wheels-white']) assert.ok(!u.has(id), id);
  u = unlockedKit(kitFacts({ awards: [{ items: [{ kind: 'race', label: 'Race · 1st of 20' }, { kind: 'segment', label: 'Sprint · Kerbrume (top time)' }] }] }));
  assert.ok(u.has('jersey-champion') && u.has('jersey-sprinter'));
  assert.ok(unlockedKit(kitFacts({ achievements: [{ achievementId: 'alpedhuez-all-koms', unlockedAt: 1 }] })).has('jersey-climber'));
  assert.ok(!unlockedKit(kitFacts({ awards: [{ items: [{ kind: 'race', label: 'Race · 1st of 9' }] }] })).has('jersey-champion'), 'a small field is not a championship');
});

test('resolved colours for the rider model; a locked pick never shows', () => {
  const k = resolveKit({ jersey: 'jersey-tricolor', shorts: 'shorts-white', frame: 'frame-rosso', wheels: 'wheels-white' });
  assert.equal(k.jersey.pattern, 'bands3'); assert.equal(k.jersey.a, '#fcd116'); assert.equal(k.shorts, '#e8e7e2'); assert.equal(k.frame.a, '#b3121f'); assert.equal(k.wheels, '#e9e9e6');
  const d = resolveKit(cleanChoice({ jersey: 'jersey-tricolor' }, unlockedKit(kitFacts())));
  assert.equal(d.jersey.a, '#ff7a1a');
});

test('bots wear any item (locked ones too); newly unlocked leaves the defaults out', () => {
  let s = 1; const rand = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
  const seen = new Set(); for (let i = 0; i < 200; i++) seen.add(botKit(rand).jersey.a);
  assert.ok(seen.size >= 8);
  const before = unlockedKit(kitFacts()), after = unlockedKit(kitFacts({ level: 3, achievements: [{ achievementId: 'km18-stage', unlockedAt: 1 }] }));
  assert.deepEqual(newlyUnlocked(before, after).map((i) => i.id).sort(), ['jersey-club', 'jersey-tricolor']);
});

test('the levels\' rewards in js/xp.js are the catalog\'s', () => {
  const ids = LEVEL_UNLOCKS.flatMap((u) => u.unlocks.map((x) => x.id));
  assert.deepEqual(ids.sort(), KIT_ITEMS.filter((i) => i.unlock.some((r) => r.type === 'level')).map((i) => i.id).sort());
});

test('[1.3.0] the bike\'s slots (shape, wheels, tyres, tape) and gloves; the winter kit by a ride\'s date; a hard race win; any tour won', async () => {
  const { inSeason, KIT_BY_ID } = await import('../js/kit/catalog.js');
  for (const s of ['bike', 'wheelset', 'tyres', 'tape', 'gloves']) { assert.ok(KIT_SLOTS.includes(s)); assert.equal(KIT_BY_ID[DEFAULT_KIT[s]].slot, s); }
  const k = resolveKit(DEFAULT_KIT);
  assert.equal(k.bike, 'road'); assert.equal(k.wheelset, 'mid'); assert.equal(k.tyres, null); assert.equal(k.tape, null); assert.equal(k.gloves, null); assert.equal(k.frame.design, 'plain');
  const r = resolveKit({ ...DEFAULT_KIT, bike: 'bike-tt', wheelset: 'wheelset-disc', tyres: 'tyres-tan', tape: 'tape-camo', frame: 'frame-splatter' });
  assert.deepEqual([r.bike, r.wheelset, r.tyres, r.tape.pattern, r.frame.design], ['tt', 'disc', '#c79a5b', 'camo', 'splatter']);
  // the season: 1 Dec – 6 Jan, across the new year
  const at = (y, m, d) => new Date(y, m - 1, d, 12).getTime();
  assert.ok(inSeason(at(2026, 12, 1), [12, 1], [1, 6]) && inSeason(at(2027, 1, 6), [12, 1], [1, 6]) && !inSeason(at(2026, 11, 30), [12, 1], [1, 6]) && !inSeason(at(2027, 1, 7), [12, 1], [1, 6]));
  const winter = unlockedKit(kitFacts({ awards: [{ rideId: 1, at: at(2026, 12, 20), items: [] }] }));
  for (const id of ['jersey-winter', 'jersey-christmas', 'socks-holly', 'gloves-winter']) assert.ok(winter.has(id), id);
  assert.ok(!unlockedKit(kitFacts({ awards: [{ rideId: 1, at: at(2026, 7, 4), items: [] }] })).has('jersey-winter'));
  assert.ok(!unlockedKit(kitFacts({ awards: [{ rideId: null, at: at(2026, 12, 20), items: [] }] })).has('jersey-winter'), 'an award of no ride (an achievement\'s): no');
  // the TT bike and disc: a win on hard, in 5 riders or more
  const race = (difficulty, field = 10) => unlockedKit(kitFacts({ awards: [{ items: [{ kind: 'race', label: 'Race · 1st', xp: 1, race: { place: 1, field, difficulty } }] }] }));
  assert.ok(race('hard').has('bike-tt') && race('hard').has('wheelset-disc'));
  assert.ok(!race('medium').has('bike-tt') && !race('hard', 3).has('bike-tt'));
  // two-tone tape: any tour won
  assert.ok(unlockedKit(kitFacts({ awards: [{ items: [{ kind: 'tour', label: 't', xp: 1, tour: { id: 'tour-pic', gcPlace: 1 } }] }] })).has('tape-twotone'));
  // bots: some ride the variants
  let n = 0, x = 7; const rand = () => ((x = (x * 16807) % 2147483647) / 2147483647);
  for (let i = 0; i < 200; i++) if (botKit(rand).bike !== 'road') n++;
  assert.ok(n > 20 && n < 120, `${n} of 200 bots on another frame`);
});
