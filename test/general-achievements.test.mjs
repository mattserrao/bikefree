// [home, 14 Dec 2026] The General achievements (js/general-achievements.js): lifetime totals, places, races, streaks,
// workouts, the FTP test and kit — from what's saved, so past rides count.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { generalStatus, longestStreak } from '../js/general-achievements.js';

const doc = JSON.parse(readFileSync(new URL('../routes/general-achievements.json', import.meta.url), 'utf8'));
const day = (n, h = 9) => new Date(2026, 10, n, h).getTime();
const by = (rows) => Object.fromEntries(rows.map((x) => [x.a.id, x]));

test('the list: every group, unique ids, every criteria type known', () => {
  const ids = doc.achievements.map((a) => a.id);
  assert.equal(new Set(ids).size, ids.length);
  assert.deepEqual([...new Set(doc.achievements.map((a) => a.group))], ['Lifetime', 'Places', 'Races', 'Habits & training']);
  const rows = generalStatus(doc, {});
  assert.ok(rows.every((x) => !x.done && x.need >= 1));
});

test('lifetime, places and streaks from rides', () => {
  const rides = [
    { startedAt: day(1), distanceM: 60000, ascentM: 3000, place: 'km18' },
    { startedAt: day(2), distanceM: 50000, ascentM: 3000, place: 'picodeaguila' },
    { startedAt: day(3, 20), distanceM: 1000, ascentM: 2900, place: 'bigsur' },
    { startedAt: day(20), distanceM: 1000, ascentM: 0, place: 'osnabrueck', mode: 'workout', name: 'FTP test (20 min)' },
  ];
  const s = by(generalStatus(doc, { rides, kit: 11 }));
  assert.equal(s['general-km-100'].done, true);
  assert.equal(s['general-km-500'].done, false);
  assert.equal(s['general-everesting'].done, true, '8,900 m climbed');
  assert.equal(s['general-countries-2'].done, true);
  assert.equal(s['general-countries-4'].have, 3, 'CO, US, DE');
  assert.equal(s['general-region-co'].done, true, 'both Colombian climbs');
  assert.equal(s['general-region-eu'].have, 1);
  assert.equal(s['general-streak-3'].done, true);
  assert.equal(s['general-streak-7'].done, false);
  assert.equal(s['general-workout-1'].done, true);
  assert.equal(s['general-ftp-test'].done, true);
  assert.equal(s['general-kit-10'].done, true);
  assert.equal(longestStreak([day(1), day(8), day(15), day(22)], 'week'), 4);
  assert.equal(longestStreak([day(1), day(1, 18)], 'day'), 1, 'two rides in a day: one day');
});

test('races: a win on Hard in a field of 40, and a domestique\'s help', () => {
  const s = by(generalStatus(doc, { races: [{ place: 3, field: 12, difficulty: 'medium' }, { place: 1, field: 40, difficulty: 'hard' }, { place: 6, field: 20, role: 'domestique', leaderPlace: 1 }] }));
  for (const id of ['race-finish', 'race-podium', 'race-win', 'race-win-40', 'race-win-hard', 'domestique']) assert.equal(s[`general-${id}`].done, true, id);
  assert.equal(s['general-race-wins-10'].have, 1);
});

test('[brumes tours] each Côte des Brumes tour\'s own finish and win, all five won, a jersey to the end of the grand tour', () => {
  const ids = ['tour-kerbrume', 'tour-pic', 'tour-braise', 'tour-dunes', 'grand-tour-brumes'];
  let s = by(generalStatus(doc, { tours: [{ id: 'tour-pic', finished: true, won: false, jerseys: ['montana'] }] }));
  assert.equal(s['general-tour-pic-finish'].done, true);
  assert.equal(s['general-tour-pic-win'].done, false);
  assert.equal(s['general-tour-kerbrume-finish'].done, false, 'another tour\'s');
  assert.equal(s['general-grand-jersey'].done, false, 'not the grand tour');
  s = by(generalStatus(doc, { tours: [...ids.slice(0, 4).map((id) => ({ id, finished: true, won: true, jerseys: [] })), { id: 'grand-tour-brumes', finished: true, won: false, jerseys: ['puntos'] }] }));
  assert.equal(s['general-brumes-all'].done, false, 'four of five');
  assert.equal(s['general-brumes-all'].have, 4);
  assert.equal(s['general-grand-jersey'].done, true);
  s = by(generalStatus(doc, { tours: ids.map((id) => ({ id, finished: true, won: true, jerseys: [] })) }));
  assert.equal(s['general-brumes-all'].done, true);
});
