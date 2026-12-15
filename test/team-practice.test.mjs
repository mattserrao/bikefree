// [1.6.0] Team Practice (js/race/team-practice.js): the team's watts averaged, the draft off the front, the calls, a tired
// leader's ask, the rival team.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { TeamPractice, PRACTICE } from '../js/race/team-practice.js';

const mates = [{ name: 'A' }, { name: 'B' }, { name: 'C' }];
const ride = (tp, secs, power, from = 0, v = 9) => { let s = from; for (let i = 0; i < secs * 20; i++) { tp.step(0.05, { s, power }); s += v * 0.05; } return s; };

test('the team: you second on a wheel (drafting), everyone\'s watts averaged', () => {
  const tp = new TeamPractice({ ftp: 200, pct: 0.9, mates });
  assert.deepEqual(tp.order.length, 4);
  assert.equal(tp.userIndex, 1);
  ride(tp, 2, 100);
  assert.ok(tp.userDraft > 0.25, `on the wheel: ${tp.userDraft}`);
  const bots = tp.members.filter((m) => !m.isUser).reduce((a, m) => a + m.power, 0);
  assert.ok(Math.abs(tp.teamW - (bots + 100) / 4) < 1e-9);
  assert.ok(tp.leader.power > tp.members[2].power, 'the front works harder than the line');
});

test('Swap: the front pulls off; on the front no draft; Harder / Easier move the target', () => {
  const tp = new TeamPractice({ ftp: 200, pct: 0.9, mates });
  assert.match(tp.call('swap'), /you're on the front/);
  ride(tp, 10, 200);
  assert.equal(tp.userDraft, 0);
  assert.equal(tp.leader.isUser, true);
  assert.equal(tp.order.at(-1), tp.members[0].id, 'the old leader to the back');
  tp.call('harder');
  assert.equal(tp.pct, 0.95);
  for (let i = 0; i < 20; i++) tp.call('easier');
  assert.equal(tp.pct, PRACTICE.pctRange[0]);
});

test('a tired leader asks for a swap', () => {
  const tp = new TeamPractice({ ftp: 200, pct: 0.9, mates });
  ride(tp, PRACTICE.pullS[1] + 2, 150);
  const ev = tp.takeEvents();
  assert.ok(ev.some((e) => e.kind === 'ask'), 'the ask');
  assert.ok(tp.leader.fade > 0, 'its watts fading');
});

test('vs a team: same road beside you, first across the line', () => {
  const tp = new TeamPractice({ ftp: 200, pct: 0.9, mates, rival: { name: 'Rivals', mates: [{}, {}, {}, {}] }, finishM: 500 });
  ride(tp, 120, 180, 0, 2);   // (you crawl)
  assert.ok(tp.rival.s >= 500);
  assert.ok(tp.takeEvents().some((e) => /Rivals are across/.test(e.text)));
  const r = tp.riders().filter((x) => x.team === 'rival');
  assert.equal(r.length, 4);
  assert.ok(r.every((x) => x.x < 0), 'beside you');
});
