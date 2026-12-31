// What a rider does with his arms, his back and his head besides riding: the emotes you play (js/kit/catalog.js EMOTE_ITEMS) and the small habits of the riders round you.
// Only numbers here; js/world/rider.js moves the bones, js/world/rider-hands.js draws the hands and what they hold. [fans and animation, 30 Dec 2026] (owner: "several have odd
// animations": he had hardly sat up, his hands stayed hooked as on the bars, and much of it happened where nobody behind him could see it)
//
// An emote: { dur s, sitUp 0–1 (1: his back upright, both hands free; with one hand still on the bars no more than .2, or it cannot reach),
//   arms { R, L }: t → the wrist from its shoulder, in his frame: [x outward, y up, z forward], m (an arm that is not named stays on the bars)
//   pole { R, L }: which way the elbow points · hand { R, L }: 'open' | 'flat' | 'fist' | 'point', or t → one of them
//   aim, palm { R, L }: where the fingers point (else on from the forearm) and what the palm faces (else the road ahead), fixed or by t
//   head: t → [nod + down, turn + left, tilt + right], body: t → [bend + forward, tilt + right, twist + left], rad · turn: t → he twists in the saddle, + left, his arms and his head with him (so that who rides behind him sees it) · hill: the steepest road, %, he does it on · props { R, L }: { kind, axis: t → which way it stands } }

export const S = (a, b, t) => { const k = Math.min(1, Math.max(0, (t - a) / (b - a))); return k * k * (3 - 2 * k); };
const mix = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k);
/** Places by time, eased from one to the next: K([t, x, y, z], …) → t → [x, y, z] */
export const K = (...q) => (t) => { let i = 0; while (i < q.length - 1 && t > q[i + 1][0]) i++; const a = q[i], b = q[i + 1]; return b ? mix(a.slice(1), b.slice(1), S(a[0], b[0], t)) : a.slice(1); };
const sin = Math.sin, abs = Math.abs, plus = (f, g) => (t) => { const a = f(t), b = g(t); return a.map((v, i) => v + b[i]); };
const bell = (t, a, b, e = .3) => S(a, a + e, t) * (1 - S(b - e, b, t));

// (places that come back: the hip, the belly, the mouth, the brow, the breastbone — of a rider who sits up)
const HIP = [.035, -.385, .02], BELLY = [-.17, -.27, .20], MOUTH = [-.075, .03, .23], BROW = [-.04, .16, .205], HEART = [-.19, -.10, .19];
const OUT = [1, -.35, -.15], DOWN = [.45, -1, -.1], BACK = [.75, .05, -.7];
const UP = [0, 1, 0], FWD = [0, 0, 1];

export const EMOTES = {
  armsUp: { dur: 3, sitUp: 1, hand: { R: 'open', L: 'open' }, head: (t) => [-.16 * bell(t, .2, 2.8), 0, 0], body: (t) => [-.06 * bell(t, .2, 2.8), .035 * sin(t * 4.2), 0],
    arms: { R: (t) => [.21 + .025 * sin(t * 8.4), .49 + .02 * abs(sin(t * 8.4)), -.01], L: (t) => [.21 - .025 * sin(t * 8.4), .49 + .02 * abs(sin(t * 8.4)), -.01] }, pole: { R: [1, 0, -.4], L: [1, 0, -.4] } },
  wave: { dur: 2.9, sitUp: .16, hand: { R: 'open' }, head: (t) => [-.04, -.34 * bell(t, .15, 2.7), 0], arms: { R: (t) => [.30 + .115 * sin(t * 9.5), .385 - .03 * abs(sin(t * 9.5)), .06] }, pole: { R: [1, -.55, -.2] }, aim: { R: (t) => [.35 + .55 * sin(t * 9.5), 1, .05] } },
  fistPump: { dur: 2.5, sitUp: .16, hand: { R: 'fist' }, head: (t) => [.05 * sin(t * 7.8), -.12, 0], body: (t) => [.05 * abs(sin(t * 3.9)), .03, 0],
    arms: { R: (t) => { const u = (t * 1.24) % 1, k = u < .34 ? S(0, .34, u) : 1 - S(.34, .56, u); return [.20 - .06 * k, .06 + .40 * k, .20 - .12 * k]; } }, pole: { R: [.8, -1, -.35] }, aim: { R: [0, 1, .1] }, palm: { R: [-1, 0, .3] } },
  pointSky: { dur: 3.1, sitUp: 1, hand: { R: 'point', L: 'flat' }, head: (t) => [-.42 * bell(t, .35, 2.9, .5), 0, 0], arms: { R: K([0, .1, .1, .3], [.6, .035, .545, .04]), L: () => HEART }, pole: { R: [1, 0, -.3], L: DOWN }, aim: { R: UP, L: [-1, .25, .1] }, palm: { R: [0, 0, 1], L: [0, 0, -1] } },
  // (the zip pulled up, then the jersey shown to both sides)
  zip: { dur: 3.3, sitUp: 1, turn: (t) => .85 * bell(t, .0, 1.75, .45), hand: { R: (t) => (t < 1.55 ? 'fist' : 'open'), L: (t) => (t < 1.55 ? 'fist' : 'open') }, head: (t) => [.34 * bell(t, .1, 1.5) - .10 * S(1.5, 2, t), 0, 0], body: (t) => [-.08 * S(1.4, 1.9, t), 0, 0],
    arms: { R: K([.35, ...BELLY], [1.25, -.17, .0, .175], [1.55, -.17, .0, .175], [2.05, .43, .12, .02]), L: K([.3, -.15, -.33, .17], [1.55, -.15, -.33, .17], [2.05, .43, .12, .02]) }, pole: { R: OUT, L: OUT }, aim: { R: (t) => (t < 1.7 ? [-.6, .5, -.3] : [1, .45, .1]), L: (t) => (t < 1.7 ? [-.6, -.2, -.3] : [1, .45, .1]) } },
  crossedArms: { dur: 3.6, sitUp: 1, turn: (t) => 1.25 * bell(t, .1, 3.4, .6), hand: { R: 'flat', L: 'flat' }, head: (t) => [-.12 + .13 * sin(Math.max(0, t - .9) * 5.2) * bell(t, .9, 2.7), 0, 0], body: (t) => [-.07, 0, .12 * sin(t * 1.9)],
    arms: { R: () => [-.285, -.185, .195], L: () => [-.27, -.215, .135] }, pole: { R: [.55, -1, .15], L: [.55, -1, .15] }, aim: { R: [-1, .22, -.25], L: [-1, .10, .10] }, palm: { R: [0, 0, -1], L: [0, 0, -1] } },
  // (one arm sweeps out, the other folds over the belly, and he bows over the bars)
  bow: { dur: 3.6, sitUp: 1, hand: { R: 'flat', L: 'flat' }, head: (t) => [.42 * bell(t, .8, 2.9, .6), 0, 0], body: (t) => [.62 * bell(t, .8, 2.9, .6), 0, 0],
    arms: { R: K([.2, .20, .40, .15], [.7, .40, .22, .10], [1.4, .44, -.02, -.10], [2.4, .44, -.02, -.10], [3, .30, .1, .1]), L: () => [-.20, -.24, .19] }, pole: { R: BACK, L: DOWN }, aim: { R: [1, .1, 0], L: [-1, 0, .1] }, palm: { R: [0, -.4, 1], L: [0, 0, -1] } },
  // ([italy] a kiss from the fingertips, thrown wide to the crowd)
  bacio: { dur: 3.4, sitUp: 1, hand: { R: (t) => (t < 1.3 ? 'flat' : 'open'), L: (t) => (t < 1.4 ? 'fist' : 'open') }, head: (t) => [.10 * bell(t, .3, 1.3) - .12 * S(1.3, 1.7, t), -.25 * S(1.3, 1.8, t), 0], body: (t) => [-.05 * S(1.2, 1.7, t), .04 * S(1.2, 1.7, t), 0],
    arms: { R: K([.35, ...MOUTH], [1.15, ...MOUTH], [1.65, .38, .33, .16]), L: K([.2, ...HIP], [1.15, ...HIP], [1.75, .41, .18, .12]) }, pole: { R: DOWN, L: OUT }, aim: { R: (t) => (t < 1.3 ? [-.7, .75, -.35] : [.8, .7, .35]), L: (t) => (t < 1.3 ? [.2, -1, .2] : [1, .4, .2]) }, palm: { R: (t) => (t < 1.3 ? [0, -.2, -1] : [0, .3, 1]) } },
  // ([france] a toast: the glass up, a sip, and up again)
  sante: { dur: 3.8, sitUp: 1, hand: { R: 'fist', L: 'fist' }, props: { R: { kind: 'glass', axis: (t) => { const k = bell(t, 1.05, 2.15, .35); return [-.62 * k, 1 - .35 * k, -.62 * k]; } } }, head: (t) => [-.30 * bell(t, 1.15, 2.1, .35), -.1, 0],
    arms: { R: K([.2, .20, .30, .22], [.95, .20, .36, .22], [1.35, -.05, .02, .26], [2.0, -.05, .04, .25], [2.5, .24, .43, .16], [2.75, .24, .39, .18], [3, .24, .44, .16]), L: () => HIP }, pole: { R: [.8, -1, 0], L: BACK }, aim: { R: [-.6, .5, .5], L: [.2, -1, .2] }, palm: { R: [-1, 0, .4] } },
  // ([peru-bolivia] the palms together at the heart, raised so over his head to the sun, then opened slowly)
  inti: { dur: 4.3, sitUp: 1, hand: { R: (t) => (t < 2.1 ? 'flat' : 'open'), L: (t) => (t < 2.1 ? 'flat' : 'open') }, head: (t) => [.10 * bell(t, .1, .8, .25) - .34 * S(.7, 1.3, t), 0, 0], body: (t) => [-.08 * S(.7, 1.4, t), 0, 0],
    arms: (() => { const f = K([.25, -.165, -.10, .235], [.55, -.165, -.10, .235], [1.2, -.165, .44, .06], [2.0, -.165, .455, .05], [3.0, .36, .36, .02]); return { R: f, L: f }; })(), pole: { R: OUT, L: OUT }, aim: (() => { const f = (t) => (t < 2.1 ? [-.03, 1, .08] : [.6, 1, .05]); return { R: f, L: f }; })(), palm: (() => { const f = (t) => (t < 2.1 ? [-1, 0, 0] : [-.3, .4, .8]); return { R: f, L: f }; })() },
  // ([spain] one arm drawn up into an arc over his head, the other behind his back)
  ole: { dur: 3.5, sitUp: 1, hand: { R: 'open', L: 'fist' }, head: (t) => [-.08, .42 * S(.6, 1.2, t), .10 * S(.6, 1.2, t)], body: (t) => [-.12 * S(.4, 1.2, t), -.09 * S(.4, 1.2, t), .16 * S(.4, 1.2, t)],
    arms: { R: plus(K([.1, .12, -.2, .28], [.6, .44, .10, .14], [1.2, .06, .48, .06]), (t) => [.018 * sin(t * 8), 0, .018 * Math.cos(t * 8)]), L: () => [-.02, -.36, -.10] }, pole: { R: [1, .1, .1], L: [.8, 0, -.7] }, aim: { R: (t) => (t < .8 ? [.8, .5, .3] : [-.75, .55, .25 * sin(t * 8)]), L: [-1, 0, -.2] }, palm: { R: [-.2, -.6, .5] } },
  // ([japan] a great drum in the air ahead, both sticks in his hands: left, right, left, right, and both together)
  taiko: { dur: 3.7, sitUp: 1, hand: { R: 'fist', L: 'fist' }, head: (t) => [.06 + .08 * sin(t * 7.5), 0, 0], body: (t) => [.10 * S(2.75, 2.9, t) * (1 - S(3.1, 3.5, t)) - .05 * bell(t, 2.1, 2.8, .3), 0, .09 * sin(t * 7.2) * (1 - S(2, 2.2, t))],
    ...(() => { const hit = (t, a, d) => { const k = (t - a) / d; return k < 0 || k > 1.25 ? 0 : k < .62 ? S(0, .62, k) : 1 - S(.62, .92, k); }, up = (t, L) => Math.max(...L.map((a) => hit(t, a, .5)), hit(t, 2.15, .85)), go = (L) => (t) => { const h = up(t, L); return [-.02 + .20 * h, -.13 + .50 * h, .34 - .26 * h]; }, ax = (L) => (t) => { const h = up(t, L); return [-.25 + .2 * h, .10 + .75 * h, 1 - 1.15 * h]; }; const a = [.7, 1.5], b = [.3, 1.1]; return { arms: { R: go(a), L: go(b) }, props: { R: { kind: 'stick', axis: ax(a) }, L: { kind: 'stick', axis: ax(b) } } }; })(), pole: { R: OUT, L: OUT }, aim: { R: [-.2, .1, 1], L: [-.2, .1, 1] }, palm: { R: [-.5, -1, 0], L: [-.5, -1, 0] } },
  // ([greece] both arms out at the shoulder, swaying, the fingers snapping as it quickens)
  syrtaki: { dur: 4.1, sitUp: 1, ...(() => { const b = (t) => t * (4.6 + t * .85), snap = (t) => sin(b(t) * 2) > .55; const go = (s) => (t) => { const k = S(0, .5, t); return [.20 + .27 * k, -.12 + .25 * k + .055 * sin(b(t)) * s, .08 + .015 * Math.cos(b(t))]; }; const h = (t) => (snap(t) ? 'fist' : 'open'); return { arms: { R: go(1), L: go(-1) }, hand: { R: h, L: h }, body: (t) => [-.04, .10 * sin(b(t)) * S(.2, .8, t), 0], head: (t) => [-.04, .20 * sin(b(t) * .5), -.10 * sin(b(t))] }; })(), pole: { R: [.1, -1, -.2], L: [.1, -1, -.2] }, aim: { R: [.45, 1, .1], L: [.45, 1, .1] } },
  // ([new zealand] two fingers to the lips, then the arm flung out to send the dog round)
  whistle: { dur: 3.6, sitUp: 1, hand: { R: (t) => (t < 1.55 ? 'point' : 'open'), L: 'fist' }, head: (t) => [-.10 * bell(t, .5, 1.5), -.55 * S(1.55, 1.95, t), 0], body: (t) => [0, .06 * S(1.5, 1.9, t), -.18 * S(1.5, 1.9, t)],
    arms: { R: plus(K([.35, ...MOUTH], [1.5, ...MOUTH], [1.85, .50, .12, .12], [2.6, .50, .14, .10], [3, .48, .12, .16]), (t) => (t < 1.5 && t > .4 ? [0, .006 * sin(t * 18), 0] : [0, 0, 0])), L: () => HIP }, pole: { R: [.7, -1, 0], L: BACK }, aim: { R: (t) => (t < 1.6 ? [-.75, .6, -.3] : [1, .1, .2]), L: [.2, -1, .2] }, palm: { R: (t) => (t < 1.6 ? [0, 0, -1] : [0, -1, .3]) } },
  // ([norway] double poling: both poles planted ahead, pushed back past the hips, and up again)
  poling: { dur: 4, sitUp: .8, hand: { R: 'fist', L: 'fist' }, ...(() => { const e = (t) => { const u = (Math.max(0, t - .35) % 1.15) / 1.15; return u < .42 ? S(0, .42, u) : 1 - S(.42, 1, u); }, go = (t) => { const k = e(t); return [.03 + .10 * k, .13 - .60 * k + .10 * k * k, .36 - .40 * k]; }, ax = (t) => { const k = e(t); return [.10, -1, -.45 - .75 * k]; }; return { arms: { R: go, L: go }, props: { R: { kind: 'pole', axis: ax }, L: { kind: 'pole', axis: ax } }, body: (t) => [-.05 + .34 * e(t), 0, 0], head: (t) => [-.05 + .10 * e(t), 0, 0] }; })(), pole: { R: [1, -.2, -.6], L: [1, -.2, -.6] }, aim: { R: [0, .2, 1], L: [0, .2, 1] }, palm: { R: [-1, 0, 0], L: [-1, 0, 0] } },
  // ([alps] a yodel: both hands cupped to the mouth, then thrown wide as the echo comes back)
  jodel: { dur: 4, sitUp: 1, turn: (t) => .9 * bell(t, .0, 2.35, .5), hand: { R: (t) => (t < 2.15 ? 'flat' : 'open'), L: (t) => (t < 2.15 ? 'flat' : 'open') }, head: (t) => [-.20 * bell(t, .4, 2.1) + .02 * sin(t * 14) * bell(t, .5, 2) - .12 * S(2.2, 2.6, t), .16 * sin(t * 1.6), 0], body: (t) => [-.08, 0, .14 * sin(t * 1.6)],
    arms: (() => { const f = K([.4, -.085, .045, .245], [2.05, -.085, .045, .245], [2.55, .40, .31, .08]); return { R: f, L: f }; })(), pole: { R: OUT, L: OUT }, aim: (() => { const f = (t) => (t < 2.2 ? [-.12, .75, .75] : [.7, .8, .15]); return { R: f, L: f }; })(), palm: (() => { const f = (t) => (t < 2.2 ? [-1, 0, .1] : [0, .1, 1]); return { R: f, L: f }; })() },
  // ([south africa] the penguin: arms stiff at his sides, the hands turned out, waddling)
  penguin: { dur: 3.7, sitUp: 1, hand: { R: 'flat', L: 'flat' }, body: (t) => [-.06, .13 * sin(t * 7) * bell(t, .2, 3.5), 0], head: (t) => [-.10, .10 * sin(t * 3.5), -.14 * sin(t * 7) * bell(t, .2, 3.5)],
    arms: { R: (t) => [.175 + .055 * Math.max(0, sin(t * 14)), -.43 + .03 * Math.max(0, sin(t * 14)), -.03], L: (t) => [.175 + .055 * Math.max(0, sin(t * 14)), -.43 + .03 * Math.max(0, sin(t * 14)), -.03] }, pole: { R: [.5, 0, -1], L: [.5, 0, -1] }, aim: { R: [1, .22, 0], L: [1, .22, 0] }, palm: { R: [0, -1, 0], L: [0, -1, 0] } },
  // ([australia] the kangaroo: both paws hanging at the chest, bouncing)
  roo: { dur: 3.6, sitUp: 1, turn: (t) => 1.0 * bell(t, .1, 3.4, .6), hand: { R: 'flat', L: 'flat' }, body: (t) => [.10 - .16 * abs(sin(t * 6)), 0, 0], head: (t) => [.02 - .10 * abs(sin(t * 6)), .22 * sin(t * 1.7), 0],
    arms: { R: (t) => [-.02, -.10 + .07 * abs(sin(t * 6)), .235], L: (t) => [-.02, -.10 + .07 * abs(sin(t * 6)), .235] }, pole: { R: [.9, -.8, -.2], L: [.9, -.8, -.2] }, aim: { R: (t) => [0, -1, .35 + .35 * sin(t * 12)], L: (t) => [0, -1, .35 + .35 * sin(t * 12)] }, palm: { R: [0, -.3, -1], L: [0, -.3, -1] } },
  // ([iconic] a hand to the brow, a look along the skyline one way and the other, and there it is)
  view: { dur: 4, sitUp: 1, hand: { R: 'flat', L: (t) => (t < 2.1 ? 'fist' : 'point') }, head: (t) => [-.05, -.60 * bell(t, .35, 1.45, .4) + .55 * S(1.4, 2.1, t), 0], body: (t) => [0, 0, -.12 * bell(t, .35, 1.45, .4) + .20 * S(1.4, 2.1, t)],
    arms: { R: () => BROW, L: K([.2, ...HIP], [1.75, ...HIP], [2.3, .43, .22, .24]) }, pole: { R: [1, .1, -.1], L: OUT }, aim: { R: [-1, .18, .12], L: (t) => (t < 2 ? [.2, -1, .2] : [.85, .4, .5]) }, palm: { R: [0, -1, .15], L: [0, -1, 0] } },
  // ([morocco] mint tea poured from high up)
  the: { dur: 4.2, sitUp: 1, hand: { R: 'fist', L: 'fist' }, ...(() => { const h = (t) => { const u = Math.max(0, t - .4) % 1.9; return u < 1 ? S(0, 1, u) : 1 - S(1.25, 1.8, u); }; return { arms: { R: (t) => [.17 + .03 * h(t), .03 + .38 * h(t), .33 - .13 * h(t)], L: () => [-.33, -.21, .31] }, head: (t) => [.10 - .16 * h(t), -.16, 0],
      props: { R: { kind: 'pot', axis: (t) => { const p = .35 + .45 * h(t); return [-p, 1, .15]; }, stream: (t) => h(t) > .08 }, L: { kind: 'teaglass', axis: () => UP } } }; })(), pole: { R: OUT, L: OUT }, aim: { R: [-.5, .2, .9], L: [-.3, .1, 1] }, palm: { R: [-1, 0, 0], L: [-1, 0, 0] } },
  // ([olympus] the thunderbolt: drawn back over the shoulder and thrown up the road; the sky answers once (rider-storm.js))
  thunder: { dur: 3.3, sitUp: 1, storm: true, hand: { R: (t) => (t < 1.56 ? 'fist' : 'open'), L: 'open' }, head: (t) => [-.12 * S(.2, .7, t) + .14 * S(1.42, 1.62, t), 0, 0], body: (t) => [-.16 * S(.1, .8, t) + .34 * S(1.42, 1.62, t) - .16 * S(2.2, 3, t), 0, -.26 * S(.1, .8, t) + .44 * S(1.42, 1.62, t) - .16 * S(2.2, 3, t)],
    arms: { R: (t) => { const up = S(0, .7, t), go = S(1.42, 1.62, t), back = S(2.3, 3.1, t), sh = .008 * sin(t * 43) * up * (1 - go); return [.12 + .20 * up - .24 * go + .06 * back, -.15 + .58 * up - .22 * go - .22 * back + sh, .22 - .34 * up + .62 * go - .2 * back]; },
      L: (t) => { const f = S(0, .6, t), g = S(1.42, 1.72, t); return [.04 + .14 * f - .06 * g, -.22 + .26 * f - .26 * g, .24 + .18 * f - .20 * g]; } }, pole: { R: [1, -.25, -.35], L: OUT } },
};

/** [fans and animation] What the riders round you do now and then (life/race-riders.js): seldom, and only when the road allows it. salute: who wins the race. */
export const HABITS = {
  lookBack: { dur: 1.7, sitUp: .12, arms: {}, head: (t) => [.10 * bell(t, .1, 1.6, .35), 1.15 * bell(t, .1, 1.6, .35), .10 * bell(t, .1, 1.6, .35)], body: (t) => [0, -.05 * bell(t, .1, 1.6, .35), .24 * bell(t, .1, 1.6, .35)] },
  drink: { dur: 3.4, sitUp: .15, hill: 8, hand: { R: 'fist' }, props: { R: { kind: 'bottle', axis: (t) => { const k = bell(t, 1.0, 2.55, .35); return [-.45 * k, 1 - 1.45 * k, -.55 * k + .1]; }, from: .55, to: 3 } }, head: (t) => [-.28 * bell(t, 1.05, 2.5, .35), 0, .06 * bell(t, 1, 2.5)],
    arms: { R: K([.15, .02, -.45, .12], [.6, -.06, -.49, .08], [1.15, -.015, -.03, .30], [2.4, -.015, -.02, .30], [2.95, -.06, -.49, .08], [3.3, .02, -.40, .20]) }, pole: { R: [1, -.5, -.1] }, aim: { R: [-.5, .2, .6] }, palm: { R: [-1, 0, .2] } },
  // (an orange thrown to him: out for it, a look at it, and into the back pocket) [philadelphia]
  catchLeft: { dur: 2.5, sitUp: .16, hand: { L: (t) => (t < .46 ? 'open' : 'fist') }, head: (t) => [.02, .62 * bell(t, .02, .8, .25), 0], body: (t) => [0, 0, .10 * bell(t, .05, .8, .25)], arms: { L: K([.08, .10, -.20, .30], [.42, .42, .16, .22], [.62, .38, .08, .22], [1.0, .06, -.10, .32], [1.35, .06, -.10, .32], [1.8, .06, -.42, -.12], [2.2, .06, -.42, -.12]) }, pole: { L: [.8, -.6, -.5] }, aim: { L: (t) => (t < 1.5 ? [.4, 1, .2] : [-.2, -1, -.4]) } },
  shake: { dur: 2.2, sitUp: .12, hand: { R: 'open' }, arms: { R: (t) => [.16 + .035 * sin(t * 24), -.50, -.02 + .03 * sin(t * 21)] }, pole: { R: [.4, 0, -1] }, aim: { R: (t) => [.2 * sin(t * 24), -1, 0] }, head: () => [.04, 0, 0] },
  // to you: a look across as you come by or he does, and an answer to your wave
  lookLeft: { dur: 1.9, sitUp: .06, arms: {}, head: (t) => [.03 - .07 * bell(t, .75, 1.25, .2), 1.05 * bell(t, .1, 1.8, .35), 0], body: (t) => [0, 0, .12 * bell(t, .1, 1.8, .35)] },
  lookRight: { dur: 1.9, sitUp: .06, arms: {}, head: (t) => [.03 - .07 * bell(t, .75, 1.25, .2), -1.05 * bell(t, .1, 1.8, .35), 0], body: (t) => [0, 0, -.12 * bell(t, .1, 1.8, .35)] },
  helloLeft: { dur: 2.3, sitUp: .16, hill: 9, hand: { L: 'open' }, head: (t) => [0, .95 * bell(t, .1, 2.1, .35), 0], body: (t) => [0, 0, .10 * bell(t, .1, 2.1, .35)], arms: { L: (t) => [.33 + .06 * sin(t * 11), .22 - .02 * abs(sin(t * 11)), .10] }, pole: { L: [.8, -1, -.2] }, aim: { L: (t) => [.25 + .4 * sin(t * 11), 1, .1] } },
  helloRight: { dur: 2.3, sitUp: .16, hill: 9, hand: { R: 'open' }, head: (t) => [0, -.95 * bell(t, .1, 2.1, .35), 0], body: (t) => [0, 0, -.10 * bell(t, .1, 2.1, .35)], arms: { R: (t) => [.33 + .06 * sin(t * 11), .22 - .02 * abs(sin(t * 11)), .10] }, pole: { R: [.8, -1, -.2] }, aim: { R: (t) => [.25 + .4 * sin(t * 11), 1, .1] } },
  // on a hill: his head hangs and his shoulders work; the sweat off his brow
  puff: { dur: 4.2, sitUp: 0, arms: {}, head: (t) => [.42 * bell(t, .1, 3.9, .7) + .05 * sin(t * 6), .10 * sin(t * 1.5), 0], body: (t) => [.05 * sin(t * 6) * bell(t, .3, 3.9, .5), .03 * sin(t * 3), 0] },
  sweat: { dur: 2.3, sitUp: .14, hill: 11, hand: { R: 'flat' }, arms: { R: K([.2, .06, -.2, .28], [.7, -.10, .15, .215], [1.35, .06, .165, .20], [1.7, .16, .06, .24], [2.1, .06, -.24, .28]) }, pole: { R: [1, -.3, 0] }, aim: { R: [-1, .3, 0] }, palm: { R: [0, 0, -1] }, head: (t) => [.10, .22 * bell(t, .4, 1.6), .08 * bell(t, .4, 1.6)] },
  // over the line: spent; sitting up with his hands on his thighs; a fist for a place; a hand on a mate's shoulder; beaten by a wheel
  spent: { dur: 6.5, sitUp: 0, arms: {}, head: (t) => [.55 * bell(t, .1, 6.2, .8) + .06 * sin(t * 7), 0, .05 * sin(t * 1.3)], body: (t) => [(.16 + .06 * sin(t * 7)) * bell(t, .1, 6.2, .8), .03 * sin(t * 1.3), 0] },
  sitUp: { dur: 6, sitUp: 1, hand: { R: 'flat', L: 'flat' }, arms: { R: () => [.02, -.50, .16], L: () => [.02, -.50, .16] }, pole: { R: [1, -.1, -.5], L: [1, -.1, -.5] }, aim: { R: [-.15, -.8, .6], L: [-.15, -.8, .6] }, palm: { R: [0, -.8, -.6], L: [0, -.8, -.6] }, head: (t) => [-.16 * bell(t, .5, 3, .6) + .10 * S(3, 3.8, t) + .03 * sin(t * 5), .25 * sin(t * 1.1), 0], body: (t) => [.04 * sin(t * 5), 0, 0] },
  patLeft: { dur: 3, sitUp: .18, hand: { L: 'open' }, arms: { L: K([.2, .25, -.1, .15], [.8, .52, .02, .06], [1.0, .52, .07, .06], [1.2, .52, .02, .06], [1.4, .52, .07, .06], [1.6, .52, .02, .06], [2.5, .30, -.1, .15]) }, pole: { L: [.3, -1, -.3] }, aim: { L: [1, -.1, .1] }, palm: { L: [0, -1, 0] }, head: (t) => [0, .85 * bell(t, .2, 2.7, .4), 0], body: (t) => [0, -.05, .12 * bell(t, .2, 2.7, .4)] },
  patRight: { dur: 3, sitUp: .18, hand: { R: 'open' }, arms: { R: K([.2, .25, -.1, .15], [.8, .52, .02, .06], [1.0, .52, .07, .06], [1.2, .52, .02, .06], [1.4, .52, .07, .06], [1.6, .52, .02, .06], [2.5, .30, -.1, .15]) }, pole: { R: [.3, -1, -.3] }, aim: { R: [1, -.1, .1] }, palm: { R: [0, -1, 0] }, head: (t) => [0, -.85 * bell(t, .2, 2.7, .4), 0], body: (t) => [0, .05, -.12 * bell(t, .2, 2.7, .4)] },
  beaten: { dur: 3.4, sitUp: .16, hand: { R: 'fist' }, arms: { R: (t) => { const k = Math.max(bell(t, .35, .75, .16), bell(t, .85, 1.3, .18)); return [.06, -.36 + .20 * k, .40 - .06 * k]; } }, pole: { R: [.8, -1, -.2] }, aim: { R: [-.1, -.1, 1] }, palm: { R: [-1, 0, 0] }, head: (t) => [.40 * S(1.2, 1.9, t), .30 * sin(t * 5) * bell(t, 1.5, 3.1), 0] },
  fist: { ...EMOTES.fistPump, dur: 2.6 },
  elbow: { dur: 1.3, sitUp: 0, flick: (t) => abs(sin(Math.min(1, t / 1.1) * Math.PI * 2)), arms: {}, head: (t) => [.05, -.35 * bell(t, 0, 1.2, .3), 0] },
  salute: { ...EMOTES.armsUp, dur: 6 },
};
