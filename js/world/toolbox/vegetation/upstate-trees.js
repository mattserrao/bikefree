// Toolbox vegetation: upstate New York trees (CNY, SKAN; user, 22 Nov 2026: "redo trees in the Going-to-the-Sun
// style — branches; varied texture, shape and size; lifelike full-size trees; LOD changes by distance"). Built like
// the northern-rockies pack (Going-to-the-Sun): a trunk with real limbs and sub-branches, foliage in clumps at the
// branch ends (the clump shader lights their tips and shades the hollows), bark by species (decorateTreeMaterial's
// surface kinds), smooth cartoon shading, three levels of detail:
//   lod 0  near (≤ ~120 m): trunk, 4–6 limbs each with two sub-branches, 9–15 foliage clumps   (~900–1,600 tris)
//   lod 1  mid  (≤ ~450 m): trunk, 3–4 limbs, 5–7 clumps                                       (~150–260 tris)
//   lod 2  far  (≤ ~900 m): trunk and two or three crown masses                                (~45–70 tris)
// Species (the full upstate mix): sugar maple, red maple, red oak, white ash, black cherry, American beech, paper
// birch, weeping/black willow (by water), white pine, eastern hemlock, and Norway spruce (yards, windbreaks).
// Early fall (user): each broadleaf has three variants — green, turning, turned — and the planter picks among them
// so about a quarter of the trees show colour (maples most, oaks and beech least).
//
//   const kit = makeUpstateTrees()  → { species: { name: { h, r, kind, variants: [[g0, g1, g2], …], turn: [p0, p1, p2] } },
//                                       understory: { name: geometry } }
import * as THREE from '../../../../vendor/three.js';
import { randomSequence } from '../core/random.js';
import { Builder, M, cyl, cone, blob, withSmooth } from '../core/model-builder.js';
import { MOUNTAIN_BUILDERS } from '../packs/northern-rockies.js';
import { cardArrays, pushCard, cardGeometry, SHRUB_CELL } from './leaf-cards.js';
import { makeItaliaForms } from './italia-forms.js';   // [italy, 15 Dec]
import { makeJapanForms } from './japan-forms.js';   // [japan, 16 Dec]
import { makeNorgeForms } from './norge-forms.js';   // [norway, 17 Dec]
import { makeCordilleraForms } from './cordillera-forms.js';   // [colombia 2, 17 Dec]
import { makeMaghrebForms } from './maghreb-forms.js';   // [morocco, 17 Dec]
import { makeAustralForms } from './austral-forms.js';   // [patagonia, 18 Dec]
import { makeSouthernForms } from './southern-forms.js';   // [australia, 17 Dec]
import { makeKaapForms } from './kaap-forms.js';   // [south africa, 17 Dec]
import { makeAotearoaForms } from './aotearoa-forms.js';   // [new zealand, 16 Dec]
import { makeAndesForms } from './andes-forms.js';
import { TRUNK_GROWN, TRUNK_CONIFERS } from './trunk-species.js';   // [trunks v2, 20 Dec]
import { trunksV2, stemBase, shapedTube, sweepOf, deadBranches, stemCentre, styleOfKind, withTrunks, KIND, STYLES, sidesFor, windBend } from './trunks.js';   // [trunks v2, 20 Dec]   // [km18, 12 Dec]   // (camera-facing leaf clumps: user, 26 Nov)

// surface kinds (decorateTreeMaterial): 0 foliage clumps, 1 bark, 3 plated bark (pine), 4 white bark with eyes (birch),
// 7 silver deadwood, 8 broadleaf shrub leaves
const LEAF = 0, BARK = 1, PLATED = 3, WHITE = 4, DEAD = 7, SHRUB = 8;
const Y = new THREE.Vector3(0, 1, 0);

/** A tapered limb from p along unit dir, length len: a cylinder turned from +Y onto dir. */
function limb(b, p, dir, len, r0, r1, seg, color) {
  const q = new THREE.Quaternion().setFromUnitVectors(Y, dir);
  const m = new THREE.Matrix4().compose(new THREE.Vector3(p.x, p.y, p.z), q, new THREE.Vector3(1, 1, 1));
  b.add(cyl(r1, r0, len, seg), m, color);
}
const dirOf = (az, el) => new THREE.Vector3(Math.cos(az) * Math.cos(el), Math.sin(el), Math.sin(az) * Math.cos(el));
const mixHex = (a, b, t) => '#' + new THREE.Color(a).lerp(new THREE.Color(b), t).getHexString();

/**
 * A swept branch: a gently curved, tapered tube along pts (parallel-transport frames, so it doesn't twist), radius
 * radii[i] at each point, `seg` sides. Smooth normals. Returns an indexed geometry ready for Builder.add.
 */
function tube(pts, radii, seg) {
  const n = pts.length, pos = [], idx = [];
  let T = pts[1].clone().sub(pts[0]).normalize(), N = Math.abs(T.y) < .9 ? new THREE.Vector3(0, 1, 0).cross(T).normalize() : new THREE.Vector3(1, 0, 0).cross(T).normalize();
  for (let i = 0; i < n; i++) {
    if (i > 0) {
      const T2 = (i < n - 1 ? pts[i + 1].clone().sub(pts[i - 1]) : pts[i].clone().sub(pts[i - 1])).normalize();
      const ax = T.clone().cross(T2), l = ax.length();
      if (l > 1e-6) N.applyAxisAngle(ax.divideScalar(l), Math.acos(Math.max(-1, Math.min(1, T.dot(T2)))));
      T = T2;
    }
    const B = T.clone().cross(N).normalize();
    for (let k = 0; k < seg; k++) {
      const a = k / seg * Math.PI * 2, c = Math.cos(a) * radii[i], s = Math.sin(a) * radii[i];
      pos.push(pts[i].x + N.x * c + B.x * s, pts[i].y + N.y * c + B.y * s, pts[i].z + N.z * c + B.z * s);
    }
  }
  for (let i = 0; i + 1 < n; i++) for (let k = 0; k < seg; k++) {
    const a = i * seg + k, b = i * seg + (k + 1) % seg, c = a + seg, d = b + seg;
    idx.push(a, c, b, b, c, d);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
  return g;
}

/**
 * A broadleaf tree grown as a skeleton (the EZ-Tree / three.js TreeGenerator way): every branch a curved, tapered
 * tube built section by section — each section tilted a little at random (gnarliness, more on thin branches), pulled
 * toward the light (or down: willow), the children spread up the parent at the golden angle, splayed out, each much
 * thinner than its parent (the pipe model). Leaves hang in clusters along the outer branches.
 *   lod 0: trunk + 3 levels, leaf-cluster cards (returned apart: { wood, leaves, crown }); sparse sprays on inner limbs, no solid core
 *   lod 1: trunk + 2 levels, solid foliage clumps round the crown
 *   lod 2: trunk + crown masses
 * o (species): H, R, trunkR, levels' children / angle / length, gnarl, up (gravitropism), droop, leader, flat, stems.
 */
// wood thickness: trunks and limbs twice the old build (user: ~100% beefier); foliage unchanged
const BEEF = 2;
function grow(seed, o, lod, turn, lodScale = 1) {
  const rand = randomSequence(seed), H = o.H, R = o.R;
  // [trunks v2, 20 Dec] (trunks.js): a species' v2 bark (o.bark2) and stem style (o.stem); nothing here draws from rand
  const V2 = trunksV2() && !o.fluff, BK = V2 ? (o.bark2 ?? o.bark) : o.bark, sweep = V2 && !o.dead && !o.stems && lod < 2 ? sweepOf(seed, H, o.sweep ?? .3) : null, bend = V2 && !o.dead ? windBend(seed, H, o.bend ?? .08) : null;   // ([clean pass] the bend: every lod, so the swap never moves the crown)
  const wood = new Builder(); wood.as(BK);
  const clusters = [];   // leaf cluster spots { p, d (outward dir), size }
  const crown = { y: H * (o.fork + (1 - o.fork) * .52), ry: H * (1 - o.fork) * (o.flat ? .42 : .5) };
  const up = new THREE.Vector3(0, 1, 0);
  // one skeleton for every level of detail (user, 23 Nov: "the shape of the tree changes as you get closer"): the
  // branches are always grown in full — the same random draws whatever the level — and a lower level draws fewer of
  // them (mid: the trunk and main limbs, no twigs) and merges the near model's leaf clusters into fewer, larger cards
  // that cover the same crown. So the outline and the limbs stay put as the tiers swap; only the detail changes.
  const maxLevel = o.dead ? 2 : 3, woodLevel = lod === 0 ? 3 : lod === 1 ? 2 : 1;
  const snapped = o.dead && turn !== 1 ? .55 + rand() * .15 : 1;   // (a snag: its top broken off)
  const queue = [];
  const stems = o.stems || 1;
  let trunk = null;   // the first stem's skeleton (a near 3D trunk can be built along it: old-growth.js)
  for (let s = 0; s < stems; s++) {
    const a = s * 2.4 + rand(), tilt = stems > 1 ? .12 + rand() * .08 : rand() * .04;
    queue.push({ level: 0, p: new THREE.Vector3(stems > 1 ? Math.cos(a) * .45 : 0, 0, stems > 1 ? Math.sin(a) * .45 : 0), d: new THREE.Vector3(Math.cos(a) * Math.sin(tilt), Math.cos(tilt), Math.sin(a) * Math.sin(tilt)),
      len: H * (o.leader ? .86 : o.fork + .08) * (stems > 1 ? .95 : 1) * snapped, r: o.trunkR * BEEF * (stems > 1 ? .75 : 1), limb: -1, stem: s });
  }
  const L = o.levels;   // per level (1..3): [children, start (0–1 up the parent), angle (rad from the parent), length ratio]
  let limbs = 0;   // ([leaf colour by limb] each main limb's id, inherited by every branch off it)
  while (queue.length) {
    const br = queue.shift(), lv = br.level;
    const sections = Math.max(2, [8, 5, 3, 2][lv]), seg = lod ? [5, 4, 3, 3][lv] : [8, 6, 4, 3][lv];
    const pts = [br.p.clone()], radii = [br.r], dirs = [br.d.clone()];
    let p = br.p.clone(), d = br.d.clone();
    const step = br.len / sections;
    for (let i = 1; i <= sections; i++) {
      // gnarliness: thin branches wander more; gravitropism: pulled toward the light (or hanging: willow)
      const g = o.gnarl * (lv ? 1 : .35) / Math.max(.25, br.r / BEEF * 4);
      d.x += (rand() - .5) * g; d.z += (rand() - .5) * g; d.y += (rand() - .5) * g * .5;
      d.lerp(o.droop && lv >= 2 ? new THREE.Vector3(d.x, -1, d.z).normalize() : up, (o.droop && lv >= 2 ? .18 : o.up) * (lv ? 1 : .3)).normalize();
      p = p.clone().addScaledVector(d, step);
      pts.push(p); dirs.push(d.clone());
      radii.push(br.r * Math.max(.06, 1 - (i / sections) * (lv === 0 && !o.leader ? .45 : .9)));
    }
    // [trunks v2] the trunk swept at its foot (the limbs and crown follow: they grow from these points)
    if (sweep && lv === 0) for (const q of pts) q.add(sweep(q.y));
    if (bend && lv === 0) for (const q of pts) q.add(bend(q.y));   // ([clean pass] wind growth: the limbs and crown follow)
    if (lv === 0 && !trunk) trunk = { pts: pts.map((q) => q.clone()), radii: radii.slice(), fork: L ? L[0][1] : 1 };
    if (lv <= woodLevel && V2 && lod < 2) {
      // [trunks v2] the trunk's foot (sunk, flared, buttressed: trunks.js stemBase) and a collar where a limb leaves
      const keep = lod ? pts.map((_, i) => i).filter((i) => i % 2 === 0 || i === pts.length - 1) : pts.map((_, i) => i);
      let tp = keep.map((i) => pts[i]), tr = keep.map((i) => radii[i]), shape = null;
      if (lv === 0) ({ pts: tp, radii: tr, shape } = stemBase(tp, tr, o.stem || styleOfKind(o.bark), lod, seed + (br.stem || 0) * 31));
      else {
        tr = tr.slice(); tr[0] *= lv === 1 ? 1.45 : 1.25;
        if (lv === 1 && !lod) { const q = tp[0].clone().lerp(tp[1], Math.min(.45, br.r * 2.4 / Math.max(.01, tp[1].distanceTo(tp[0])))); tp = [tp[0], q, ...tp.slice(1)]; tr = [tr[0], br.r * 1.04, ...tr.slice(1)]; }
      }
      // (the trunk's sides: enough to carry its buttresses — five lobes alias on eight sides; near tier only)
      const st2 = lv === 0 && !lod ? STYLES[o.stem || styleOfKind(o.bark)] : null, sg = st2 ? sidesFor(st2, seg, 0) : seg;
      wood.add(shapedTube(tp, tr, sg, shape), new THREE.Matrix4(), o.trunk);
      // a broken limb or two on the clean bole below the crown (deadwood, near tier only)
      if (lv === 0 && !lod && !o.dead && !br.stem && (o.stubs2 ?? 0) > 0) {   // ([clean pass] off unless a kind asks: stray sticks read as noise)
        const n = Math.round((o.stubs2 ?? 0) * (1 + (seed % 3))), y1 = H * Math.max(.18, (L ? L[0][1] : .5) * br.len / H * .9);
        if (n && y1 > 2.4) { wood.as(DEAD); for (const pc of deadBranches(stemCentre(tp, tr), 1.8, y1, n, Math.min(1.1, H * .05), seed, true)) wood.add(pc.geometry, pc.matrix, '#7e776c'); wood.as(BK); }
      }
    } else if (lv <= woodLevel) {
      // (a lower level: every other point of the same branch — the same curve, fewer rings)
      const keep = lod ? pts.map((_, i) => i).filter((i) => i % 2 === 0 || i === pts.length - 1) : null;
      wood.add(keep ? tube(keep.map((i) => pts[i]), keep.map((i) => radii[i]), seg) : tube(pts, radii, seg), new THREE.Matrix4(), o.trunk);
    }
    // the root flare (user, 26 Nov — the five 3-sided cones read as spikes round every trunk): a smooth 10-sided skirt
    // widening into the ground, its foot sunk so it never shows an edge, slightly out of round
    // (five draws from the sequence as before, at every level of detail, so the near and far models grow alike)
    // [visual rework, user 6 Dec: removed — "the effect doesn't work"] (its five draws kept, so every tree after it grows as before)
    if (lv === 0 && !o.stems) { rand(); rand(); rand(); rand(); rand(); }
    // children
    if (lv < maxLevel) {
      const [nc, start, angle, ratio] = L[lv];
      const count = nc;
      for (let c = 0; c < count; c++) {
        const t = start + (1 - start) * (count > 1 ? c / (count - 1) : .5) * .94, fi = t * (pts.length - 1), i0 = Math.min(pts.length - 2, Math.floor(fi)), f = fi - i0;
        const cp = pts[i0].clone().lerp(pts[i0 + 1], f), cd = dirs[i0].clone().lerp(dirs[i0 + 1], f).normalize(), cr = radii[i0] + (radii[i0 + 1] - radii[i0]) * f;
        // golden-angle roll round the parent, splayed out by `angle`
        const roll = c * 2.39996 + rand() * .6 + seed;
        const side = new THREE.Vector3(1, 0, 0); if (Math.abs(cd.x) > .9) side.set(0, 0, 1);
        const n1 = side.cross(cd).normalize(), n2 = cd.clone().cross(n1);
        const out = n1.multiplyScalar(Math.cos(roll)).add(n2.multiplyScalar(Math.sin(roll)));
        const ang = angle * (.8 + rand() * .4);
        const nd = cd.clone().multiplyScalar(Math.cos(ang)).addScaledVector(out, Math.sin(ang)).normalize();
        let len = H * ratio * (1 - (t - start) * .4) * (.8 + rand() * .4);
        // [tester feedback 29 Nov] a lopsided crown (shapeOf): the main limbs longer toward one side — the light
        if (lv === 0 && o.lop) len *= 1 + o.lop * Math.cos(roll - (o.lopA || 0));
        queue.push({ level: lv + 1, p: cp, d: nd, len, r: Math.max(.04, cr * (lv ? .55 : .62)), limb: lv === 0 ? limbs++ : br.limb });
      }
    }
    // leaf clusters along the outer branches (and at the tip of every branch at the last level)
    // inner limbs: a few small sprays where light gets in (keeps the crown from reading hollow, without a solid core)
    if (lv === 1 && maxLevel > 1 && !o.droop) {
      const n = 2;
      for (let k = 0; k < n; k++) {
        const i = Math.min(pts.length - 1, Math.round((.5 + .4 * rand()) * (pts.length - 1)));
        if (rand() < .7) clusters.push({ p: pts[i].clone(), size: .55 + rand() * .2, limb: br.limb });
      }
    }
    if (lv >= maxLevel - 1 && lv > 0) {
      const per = 2;
      for (let k = 0; k < per; k++) {
        const t = lv === maxLevel ? .45 + .55 * (k + 1) / per : .55 + .45 * (k + 1) / per, i = Math.min(pts.length - 1, Math.round(t * (pts.length - 1)));
        clusters.push({ p: pts[i].clone(), size: (lv === maxLevel ? 1 : 1.25) * (.8 + rand() * .4), limb: br.limb });
      }
    }
  }
  if (o.dead) {
    // bare: no leaves; the leaning one tipped over ~12° (the base stays put)
    const g = wood.build();
    if (turn === 2) g.rotateZ(.21);
    return lod === 2 ? g : { wood: g, leaves: null };
  }
  // the crown's centre (for spherized normals and depth shading): the clusters' mean
  const cc = new THREE.Vector3(); for (const c of clusters) cc.add(c.p); if (clusters.length) cc.divideScalar(clusters.length); else cc.set(0, crown.y, 0);
  let rad = 0, radY = 0; for (const c of clusters) { rad = Math.max(rad, Math.hypot(c.p.x - cc.x, c.p.z - cc.z)); radY = Math.max(radY, Math.abs(c.p.y - cc.y)); }
  rad = Math.max(rad, R * .5); radY = Math.max(radY, 1.5);
  // [crowns, 29 Nov] (user: "simpler, softer"; "jagged little ends"): the odd cluster out on a long limb, past ~85 % of
  // the crown's reach, drawn back in toward it — a calm outline, no tufts poking out of the mass
  for (const c of clusters) {
    const ex = (c.p.x - cc.x) / rad, ey = (c.p.y - cc.y) / radY, ez = (c.p.z - cc.z) / rad, e = Math.hypot(ex, ey, ez);
    if (e > .85) { const f = (.85 + (e - .85) * .35) / e; c.p.set(cc.x + (c.p.x - cc.x) * f, cc.y + (c.p.y - cc.y) * f, cc.z + (c.p.z - cc.z) * f); }
  }
  // [tree-look 30 Nov] fix 1 — open crowns (the Zwift comparison: its crowns are clumps with sky between them and the
  // limbs showing; ours one dense ball): three or four pockets cut into a tree's crown, part way out from its middle, the
  // clusters inside them dropped — the limbs already grown through them show, and the light comes through. A tree only
  // (not a shrub, a willow's curtain or a sapling), and never more than ~35 % of its clusters.
  if (!o.fluff && !o.droop && !o.dead && H >= 6 && clusters.length > 8) {
    const gaps = [], ng = 3 + Math.floor(rand() * 2);
    for (let g = 0; g < ng; g++) {
      const a = rand() * 6.283, el = (rand() - .35) * 1.1, f = .5 + rand() * .3;
      gaps.push({ x: cc.x + Math.cos(a) * Math.cos(el) * rad * f, y: cc.y + Math.sin(el) * radY * f, z: cc.z + Math.sin(a) * Math.cos(el) * rad * f, r: (.34 + rand() * .12) });
    }
    const inGap = (c) => gaps.some((g) => Math.hypot((c.p.x - g.x) / rad, (c.p.y - g.y) / radY, (c.p.z - g.z) / rad) < g.r);
    const keep = clusters.filter((c) => !inGap(c));
    if (keep.length >= clusters.length * .65) { clusters.length = 0; clusters.push(...keep); }
  }
  // one tree turns one way (a maple orange, its neighbour red), the top and outside first
  const hue = muteFall(o.fall[Math.floor(rand() * o.fall.length)]), hue2 = muteFall(o.fall[Math.floor(rand() * o.fall.length)]);
  const colourAt = (p, limb = -1) => {
    const out = Math.min(1, Math.hypot((p.x - cc.x) / rad, (p.y - cc.y) / radY, (p.z - cc.z) / rad));
    const g = o.greens[Math.floor(rand() * o.greens.length)], u = rand(), top = (p.y - cc.y) / radY;
    if (LIMB_COLOUR && turn > 0 && turn <= 1) {
      // [leaf colour by limb] (user, 29 Nov: "the random yellow contrasting mid branch with green is a bit jarring … branches
      // should have more similarity on the leaf color changing spectrum"; chose by limb, a moderate spread, the fall maps
      // only): the tree's stage (its variant's turn) with each main limb a little ahead or behind (±.2: about two steps of
      // a green → fall ramp), the top and outside a touch further on, and only a faint jitter between a limb's clusters —
      // no cluster jumps from green to full colour beside its neighbour. One green and one fall shade per limb.
      const h = (k) => { const x = Math.sin((seed * 131 + (limb + 2) * 977 + k * 53) * 12.9898) * 43758.5453; return x - Math.floor(x); };
      const st = Math.min(1, Math.max(0, turn + (h(1) - .5) * .4 + top * .08 + out * .06 - .04 + (u - .5) * .06));
      const gl = o.greens[Math.floor(h(2) * o.greens.length)], fl = h(3) < .7 ? hue : mixHex(hue, hue2, .5);
      return { c: mixHex(gl, fl, st), out };
    }
    let c = u < turn * (.75 + top * .35 + out * .3) ? (rand() < .7 ? hue : mixHex(hue, hue2, .5)) : u < turn * 1.4 ? mixHex(g, hue, .4) : g;
    return { c, out };
  };
  // every cluster's colour from the full set (so a merged card keeps the colour its part of the crown has near)
  for (const c of clusters) c.col = colourAt(c.p, c.limb);
  if (lod === 1) mergeClusters(clusters, rand);
  const leafKind = o.droop ? SHRUB : LEAF, leafScale = Math.min(1, Math.max(.24, H / 12)) * (o.leaf ?? 1);   // ([tester feedback 29 Nov] o.leaf: the species' leaf size — oaks and maples chunkier, ash and birch finer)
  if (lod === 2) {
    // far: crown masses over the clusters' extent
    wood.as(leafKind);
    for (let k = 0; k < 3; k++) { const a = k * 2.1 + rand(), d = k ? rad * .35 : 0; wood.add(blob(0), M(cc.x + Math.cos(a) * d, cc.y + (k ? -radY * .15 : radY * .1), cc.z + Math.sin(a) * d, rad * (k ? .75 : .95), radY * (k ? .8 : 1), rad * (k ? .75 : .95)), colourAt(cc).c, 0, rand); }
    return wood.build();
  }
  // near and mid: a hidden inner shell (darker: the canopy's shaded inside — keeps the crown from reading see-through),
  // then leaf-cluster cards — three crossed quads near, two larger ones mid — normals spherized from the crown's centre
  // (no inner shell any more: it read as a dense ball at the core. Sparse small sprays on the inner limbs fill instead.)
  // then the leaf clumps (user, 26 Nov: the old three crossed quads per cluster read as "crosses"): each cluster one
  // or two camera-facing cards (leaf-cards.js) — a main clump and a smaller one tucked beside it near, one larger mid —
  // normals spherized from the crown's centre, so the crown shades as soft overlapping volumes from any side
  wood.as(leafKind);
  const C = cardArrays();
  const qn = new THREE.Vector3(), p2 = new THREE.Vector3();
  const nAt = (p, lift = .25) => qn.set((p.x - cc.x) / rad, (p.y - cc.y) / radY + lift, (p.z - cc.z) / rad).normalize();
  for (const c of clusters) {
    // depth: darker inside — [tree-look 30 Nov] fix 3: more so (the Zwift comparison: its crowns dark toward the trunk and
    // underneath, lit on top, so they read round), and the crown's underside a shade darker again
    const top = (c.p.y - cc.y) / radY, under = o.fluff ? 1 : .8 + .2 * Math.min(1, Math.max(0, (top + .7) / 1.05));
    const { c: hex, out } = c.col, k = new THREE.Color(hex).multiplyScalar(o.petals ? o.bloom * (.8 + out * .22) * (.74 + under * .26) : o.bloom ? o.bloom * (.86 + out * .2) * (.5 + under * .5) : ((lod ? .8 : .72) + out * (lod ? .3 : .38)) * under);   // ([japan] o.bloom: a tree in flower — light comes through it, so no dark heart)
    // (a leaf cluster's size is a tree's: on a small plant — a shrub, a sapling, a seedling — scaled down with it)
    // ([crowns, 29 Nov] near clusters a fifth larger: fewer, rounder masses — "simpler, softer")
    const size = (lod ? (c.half ?? 2.3 * c.size) * .92 : 1.8 * c.size) * (o.droop ? .9 : 1) * leafScale;
    const u0 = (Math.floor(rand() * 2)) * .5, v0 = (Math.floor(rand() * 2)) * .5;   // one of the texture's four leaf clusters
    if (o.droop) {
      // a willow's spray: an upright curtain hanging from the cluster
      p2.copy(c.p); p2.y -= size * .9;
      pushCard(C, p2, size, size * 1.5, (rand() - .5) * .25, true, nAt(p2), u0, v0, k);
    } else pushCard(C, c.p, size, size, rand() * 6.283, false, nAt(c.p), u0, v0, k);
    if (!lod) {
      // a second, smaller clump tucked in beside it (outward and a little down), a shade darker: depth inside the mass
      const a = rand() * 6.283, d = size * (.45 + rand() * .3);
      p2.set(c.p.x + Math.cos(a) * d, c.p.y - size * (.1 + rand() * .3), c.p.z + Math.sin(a) * d);
      const k2 = k.clone().multiplyScalar(o.petals ? .95 + rand() * .05 : .82 + rand() * .1);
      pushCard(C, p2, size * (.6 + rand() * .2), size * (o.droop ? .9 : .6 + rand() * .2), rand() * 6.283, !!o.droop, nAt(p2), Math.floor(rand() * 2) * .5, Math.floor(rand() * 2) * .5, k2);
      // [tester feedback 29 Nov] fine-leaved species: a third small clump, so the finer crown isn't thinner
      // ([crowns, 29 Nov] only on the finest: the bigger clusters fill the rest)
      if ((o.leaf ?? 1) < .8) {
        const a3 = a + 2.1 + rand(), d3 = size * (.5 + rand() * .3);
        p2.set(c.p.x + Math.cos(a3) * d3, c.p.y + size * (rand() - .4) * .4, c.p.z + Math.sin(a3) * d3);
        pushCard(C, p2, size * (.7 + rand() * .2), size * (.7 + rand() * .2), rand() * 6.283, false, nAt(p2), Math.floor(rand() * 2) * .5, Math.floor(rand() * 2) * .5, k.clone().multiplyScalar(.9 + rand() * .12));
      }
      // an ornamental's fruit (crabapple): a few small dark-red clusters on the outside of the crown
      if (o.fruit && out > .55 && rand() < .5) {
        p2.set(c.p.x + (rand() - .5) * size * .6, c.p.y - size * .2, c.p.z + (rand() - .5) * size * .6);
        pushCard(C, p2, size * .32, size * .32, rand() * 6.283, false, nAt(p2), Math.floor(rand() * 2) * .5, Math.floor(rand() * 2) * .5, new THREE.Color(o.fruit).multiplyScalar(.85 + rand() * .3));
      }
    }
  }
  // a bush's fluff (user, 24 Nov: "fluff them with 2D vertical sheets over various size to intermediate layers"):
  // clumps in three nested shells round the crown's middle — small and dark deep inside, middling halfway, large and lit
  // at the rim — upright and facing the camera, so the bush reads as a full, soft mass with depth from any side
  if (o.fluff && lod === 0) {
    const shells = [[.3, 7, .32, .55], [.62, 11, .42, .74], [.92, 15, .5, .96]];   // [radius fraction, sheets, size (× crown radius), shade]
    for (const [fr, n, sz, shade] of shells) for (let q = 0; q < n * o.fluff; q++) {
      const a = q * 2.39996 + rand() * .7, hf = rand() * 2 - 1, ring = Math.sqrt(Math.max(0, 1 - hf * hf * .8));
      const size = rad * sz * (.75 + rand() * .5);
      const p = new THREE.Vector3(cc.x + Math.cos(a) * rad * fr * ring, Math.max(size * .85, cc.y + hf * radY * fr * .9), cc.z + Math.sin(a) * rad * fr * ring);
      const { c: hex } = colourAt(p), k = new THREE.Color(hex).multiplyScalar(shade * (.9 + rand() * .2));
      pushCard(C, p, size, size * .85, (rand() - .5) * .5, true, nAt(p, .1), Math.floor(rand() * 2) * .5, Math.floor(rand() * 2) * .5, k);
    }
  }
  const leaves = cardGeometry(C);
  // (the crown's underside: the lowest leaves, a few strays aside — a near 3D trunk is cut a little below it)
  if (trunk) { const ys = clusters.map((c) => c.p.y).sort((a, b) => a - b); trunk.crown = ys.length ? ys[Math.floor(ys.length * .03)] : H * .5; }
  return { wood: wood.build(), leaves, trunk };
}
/**
 * The mid tier's foliage from the near tier's: the clusters gathered into about a third as many (k-means, seeded from
 * every third), each new card centred on its members and sized to reach the outer edge of their near cards — so the
 * crown's outline is the near model's, in fewer, larger cards. In place; sets c.half (the card's half size).
 */
function mergeClusters(list, rand) {
  const k = Math.max(3, Math.round(list.length / 3)), near = (m) => 1.75 * m.size;
  let seeds = list.filter((_, i) => i % 3 === 0).slice(0, k).map((c) => c.p.clone());
  let groups;
  for (let it = 0; it < 4; it++) {
    groups = seeds.map(() => []);
    for (const c of list) { let bi = 0, bd = Infinity; seeds.forEach((s, i) => { const d = s.distanceToSquared(c.p); if (d < bd) { bd = d; bi = i; } }); groups[bi].push(c); }
    seeds = groups.map((g, i) => g.length ? g.reduce((a, c) => a.add(c.p), new THREE.Vector3()).divideScalar(g.length) : seeds[i]);
  }
  const out = [];
  groups.forEach((g, i) => {
    if (!g.length) return;
    const p = seeds[i];
    // its reach: the farthest member's card edge, a little in (the crossed cards overlap); its colour: the biggest member's
    let half = 0, big = g[0];
    for (const m of g) { half = Math.max(half, p.distanceTo(m.p) + near(m) * .95); if (m.size > big.size) big = m; }
    out.push({ p, size: big.size, half: Math.max(half, near(big)), col: big.col });
  });
  list.length = 0; list.push(...out);
}
const shadeHex = (hex, k) => '#' + new THREE.Color(hex).multiplyScalar(k).getHexString();

// ---- species: proportions at their model size (the planter scales each to its own height)
const SPECIES = {
  // levels: per level [children, start (0–1 up the parent), splay (rad from the parent), length (× H)]
  // sugar maple: dense oval crown, a short trunk dividing into several stout ascending limbs; brilliant orange in fall
  sugarmaple: { leaf: 1.1, H: 22, R: 6.5, fork: .34, trunkR: .45, trunk: '#5e5145', bark: BARK, gnarl: .22, up: .06,
    levels: [[6, .7, .62, .46], [4, .3, .65, .24], [3, .35, .6, .12]],
    greens: ['#4e7a37', '#57833c', '#476f33', '#5d8a40'], fall: ['#e07b22', '#d8641f', '#eaa232', '#c94b1d'], turn: [0, .4, .85] },
  // red maple: smaller, rounder, smooth grey bark; scarlet early (wet ground and roadsides)
  redmaple: { leaf: 1.0, H: 18, R: 5.2, fork: .3, trunkR: .32, trunk: '#7c7a74', bark: BARK, gnarl: .25, up: .05,
    levels: [[5, .65, .7, .46], [4, .3, .7, .25], [3, .35, .6, .13]],
    greens: ['#55803c', '#4d7737', '#5f8842'], fall: ['#c4321e', '#d84a24', '#a8261b', '#e06a2a'], turn: [0, .45, .9] },
  // red oak: broad, spreading crown on heavy, crooked, near-horizontal limbs off a central leader; turns late, russet
  redoak: { leaf: 1.18, H: 24, R: 8, fork: .32, trunkR: .55, trunk: '#4f453c', bark: BARK, leader: true, flat: true, gnarl: .4, up: .02,
    levels: [[7, .32, 1.15, .4], [4, .25, .7, .22], [3, .35, .7, .11]],
    greens: ['#41622f', '#4a6c34', '#3b5a2b'], fall: ['#8e4a22', '#a35a28', '#7a4a2a'], turn: [0, 0, .45] },
  // white ash: tall, open oval crown, a straight leader, opposite-ish ascending branches; purple-bronze and yellow early
  whiteash: { leaf: 0.78, H: 24, R: 5.5, fork: .42, trunkR: .42, trunk: '#6e675d', bark: BARK, leader: true, gnarl: .15, up: .08,
    levels: [[6, .42, .8, .34], [3, .3, .6, .2], [3, .4, .55, .1]],
    greens: ['#567a3a', '#5e8240', '#4f7235'], fall: ['#c8a845', '#8c5a5e', '#b9903f'], turn: [0, .3, .8] },
  // black cherry: tall and narrow, dark scaly bark, an irregular, leaning crown
  blackcherry: { leaf: 0.85, H: 20, R: 4.6, fork: .45, trunkR: .34, trunk: '#3d3430', bark: PLATED, leader: true, gnarl: .32, up: .05,
    levels: [[5, .45, .75, .3], [3, .3, .7, .19], [3, .4, .6, .1]],
    greens: ['#4c7233', '#557b38'], fall: ['#d08a33', '#c25f2a', '#d9ac3e'], turn: [0, .3, .7] },
  // American beech: smooth silver-grey trunk, long limbs from low down, a broad low crown; golden-bronze late
  beech: { leaf: 1.05, H: 21, R: 7, fork: .22, trunkR: .45, trunk: '#86837b', bark: BARK, leader: true, flat: true, gnarl: .2, up: .03,
    levels: [[7, .2, 1.05, .4], [4, .3, .65, .22], [3, .35, .6, .11]],
    greens: ['#5a843c', '#628c42', '#527a37'], fall: ['#c9a440', '#b9893a'], turn: [0, .1, .4] },
  // paper birch: white stems (two or three from the base), a light airy crown, yellow in fall
  birch: { leaf: 0.72, H: 17, R: 3.8, fork: .5, trunkR: .2, trunk: '#e6e2d6', bark: WHITE, leader: true, stems: 2, gnarl: .18, up: .08,
    levels: [[5, .45, .7, .26], [3, .3, .6, .16], [3, .4, .55, .09]],
    greens: ['#6f9a48', '#7ca452', '#668f43'], fall: ['#e2c548', '#d8b13a', '#ecd469'], turn: [0, .45, .9] },
  // willow (black / weeping, by water): a short, leaning trunk, arching limbs, drooping yellow-green curtains
  willow: { H: 15, R: 6.5, fork: .3, trunkR: .5, trunk: '#5b5046', bark: BARK, droop: true, gnarl: .3, up: .04,
    levels: [[5, .7, .8, .45], [4, .3, .7, .28], [3, .3, .5, .16]],
    greens: ['#8aab52', '#7d9c48', '#96b45c'], fall: ['#c2b347'], turn: [0, .15, .35] },
  // ornamentals for the yards (user, 23 Nov): Japanese maple (small, low and spreading, deep red), flowering crab (a
  // small round crown on a short trunk, rust and red in fall), a clump of white birches
  // ([tester feedback 29 Nov] reworked: a low, wide, layered dome on a short trunk that splits near the ground, its
  //  limbs arching out and down at the ends, fine lacy leaves in many small clumps — burgundy to crimson)
  jmaple: { H: 4.6, R: 3.8, fork: .14, trunkR: .13, trunk: '#4d3f36', bark: BARK, flat: true, gnarl: .3, up: -.03, leaf: .58,
    levels: [[6, .2, 1.1, .5], [4, .3, .8, .26], [4, .3, .65, .13]],
    greens: ['#7a2228', '#8a2a2c', '#6a1e24'], fall: ['#c42a1e', '#d8402a', '#b01f1a', '#e05a2c'], turn: [.5, .9] },
  // (reworked: a dense, rounded crown on a short crooked trunk, low wide limbs; small leaves; dark red fruit)
  crabapple: { H: 6.4, R: 3.7, fork: .36, trunkR: .17, trunk: '#4a3d33', bark: BARK, gnarl: .5, up: .03, leaf: .8, fruit: '#8e1c24',
    levels: [[6, .55, .95, .38], [4, .35, .7, .22], [3, .35, .6, .12]],
    greens: ['#4e7434', '#57803a', '#4a6c31'], fall: ['#c9722e', '#d4902f', '#b8562a'], turn: [.3, .7] },
  // ([tester feedback 29 Nov] new ornamentals) eastern redbud: a low, spreading vase on two or three stems, a flat
  // top, big heart-shaped leaves going clear yellow
  redbud: { H: 6.8, R: 4.2, fork: .34, trunkR: .15, trunk: '#4a3a32', bark: PLATED, flat: true, gnarl: .4, up: .03, leaf: 1.15,
    levels: [[5, .5, 1.05, .4], [3, .35, .7, .22], [3, .35, .6, .11]],
    greens: ['#5d8a3e', '#66903f', '#55803a'], fall: ['#d9b844', '#c9a63c', '#e2c652'], turn: [.35, .8] },
  // flowering dogwood: a small tree with horizontal, tiered limbs and a flat top; deep red-purple in fall
  fdogwood: { H: 6.2, R: 3.9, fork: .38, trunkR: .13, trunk: '#5a4c44', bark: PLATED, flat: true, gnarl: .3, up: -.01, leaf: .9,
    levels: [[6, .45, 1.38, .4], [3, .35, .55, .2], [3, .35, .5, .1]],
    greens: ['#4c7636', '#557d3a'], fall: ['#8e2a2e', '#a8323a', '#7a2230', '#b84a3a'], turn: [.55, .92] },
  // serviceberry: a multi-stemmed upright clump, smooth grey stems, small leaves going orange and red
  serviceberry: { H: 7, R: 3.1, fork: .3, trunkR: .09, trunk: '#8a8580', bark: BARK, stems: 4, gnarl: .25, up: .1, leaf: .75,
    levels: [[4, .4, .55, .36], [3, .3, .6, .2], [3, .35, .55, .1]],
    greens: ['#567d3a', '#5f853e'], fall: ['#e0622a', '#d84a26', '#e8a03a', '#c93a22'], turn: [.45, .88] },
  // Callery (Bradford) pear: a dense upright teardrop on tight, steep limbs; glossy dark green, maroon late in fall
  pear: { H: 11, R: 4.2, fork: .24, trunkR: .2, trunk: '#4f4640', bark: PLATED, leader: true, gnarl: .18, up: .14, leaf: .85,
    levels: [[8, .25, .45, .44], [4, .3, .5, .22], [3, .35, .5, .11]],
    greens: ['#3f6a2e', '#467332', '#3a6229'], fall: ['#8a2a2a', '#a8402c', '#6e2428', '#b85a2e'], turn: [.1, .6] },
  birchclump: { leaf: 0.72, H: 12, R: 3.2, fork: .5, trunkR: .13, trunk: '#e6e2d6', bark: WHITE, leader: true, stems: 3, gnarl: .18, up: .08,
    levels: [[4, .45, .7, .26], [3, .3, .6, .16], [3, .4, .55, .09]],
    greens: ['#6f9a48', '#7ca452', '#668f43'], fall: ['#e2c548', '#d8b13a', '#ecd469'], turn: [.2, .7] },
  // a dead tree (snag; user, 23 Nov: "interspersed dead trees", ~6%, more visible): a grey, barkless trunk and a few
  // bare limbs, no leaves. Variants (turn = the variant): 0 broken off at two-thirds, 1 tall with its main limbs,
  // 2 leaning, its top snapped
  snag: { H: 19, R: 4, fork: .45, trunkR: .4, trunk: '#8c877c', bark: DEAD, leader: true, gnarl: .35, up: .03, dead: true,
    levels: [[4, .45, .85, .3], [2, .3, .7, .16], [1, .4, .6, .08]],
    greens: ['#6e6a60'], fall: ['#6e6a60'], turn: [0, 1, 2] },
};

// (user, 24 Nov, with photos of a golden beech–maple stand: the forest-grown forms — the Camillus woods only — at peak:
//  gold and yellow with some orange and the odd green crown; the rest of CNY stays early fall)
// forest-grown forms (Camillus Forest Unique Area, user 24 Nov: "when hiking through wooded areas, the trees are tall
// and mature … the tops of the trees extend high and cover the sky"): grown in a closed stand, each reaches for the
// light — a long, clean bole (the lower limbs shaded out and shed long ago), a narrow, high crown in the top third or
// so, limbs ascending. Only for a map with old growth (makeUpstateTrees({ oldGrowth: true })): the DEC's inventory —
// the old stand ~83 % sugar maple and ~13 % beech; bitternut hickory, basswood and white ash in the younger woods.
const FOREST_FORMS = {
  // sugar maple: a straight grey-brown bole to ~60 % of its height, a tall, rounded crown of ascending limbs
  sugarmapleF: { leaf: 1.1, H: 29, R: 5.4, fork: .6, trunkR: .5, trunk: '#5a4d42', bark: PLATED, leader: true, gnarl: .15, up: .1,
    levels: [[7, .58, .6, .25], [4, .3, .62, .15], [3, .35, .6, .085]],
    greens: ['#6b8a34', '#77913a', '#5f7f31'], fall: ['#e2a62a', '#d98c24', '#eab838', '#cf7522'], turn: [.82, .96] },
  // American beech: the smooth elephant-grey bole, longer limbs a little lower, a broad top; bronze late
  beechF: { leaf: 1.05, H: 26, R: 6.2, fork: .5, trunkR: .48, trunk: '#7f7c75', bark: BARK, leader: true, gnarl: .18, up: .06,
    levels: [[7, .5, .82, .29], [4, .3, .65, .17], [3, .35, .6, .095]],
    greens: ['#7a8c3a', '#86923e'], fall: ['#d4a83a', '#c99434', '#e0b848'], turn: [.72, .9] },
  // bitternut hickory: tall and straight, a smallish crown of stout ascending limbs; bright yellow early
  hickory: { leaf: 0.85, H: 27, R: 4.8, fork: .58, trunkR: .42, trunk: '#6a6259', bark: PLATED, leader: true, gnarl: .2, up: .09,
    levels: [[6, .56, .58, .25], [3, .3, .6, .15], [3, .4, .55, .085]],
    greens: ['#7a8a38', '#84923c'], fall: ['#e4c43c', '#d9b42e', '#ecd050'], turn: [.95] },
  // basswood: a tall bole often with sprouts at its foot, a dense, broad crown of big heart-shaped leaves; yellowing
  basswood: { leaf: 1.25, H: 27, R: 6, fork: .52, trunkR: .46, trunk: '#655c52', bark: BARK, leader: true, gnarl: .17, up: .07,
    levels: [[7, .52, .72, .27], [4, .3, .65, .16], [3, .35, .6, .09]],
    greens: ['#76903e', '#80983f'], fall: ['#d6c24e', '#c9b048'], turn: [.78] },
};

/**
 * A big fallen trunk (old growth's coarse woody debris, user: "dead logs … nurse logs and life"), lying along +x from
 * its root end: bark sloughing to grey wood, moss along the top, broken limb stubs; a nurse log carries a row of
 * seedlings (hemlock and maple) rooted in its rotting top. A tip-up's trunk keeps its root plate standing on end at the
 * foot (the pit-and-mound's mound — the hollow the plate tore up is the ground's own relief, old-growth.js).
 */
function bigLog(seed, { L = 15, r = .5, nurse = false, tipup = false } = {}) {
  const rand = randomSequence(seed), b = new Builder();
  b.as(nurse ? DEAD : BARK).add(cyl(r * .62, r, L, 8), M(L / 2, r * .85, 0, 1, 1, 1, 0, 0, Math.PI / 2), nurse ? '#7d7266' : '#5a4838');
  // moss: a soft green mat along the top, thicker on an old log
  // moss in patches (user, 24 Nov: "Moss: patchy, textured" — it was one flat green slab): cushions of differing size
  // and green along the top and down the shaded side, thicker on an old nurse log, bare bark showing between
  b.as(SHRUB);
  const patches = nurse ? 18 : 10;
  for (let k = 0; k < patches; k++) {
    const x = L * (.05 + rand() * .9), side = (rand() - .5) * 2.2, sz = r * (.18 + rand() * .32) * (nurse ? 1.2 : 1);
    const a = side * .9, y = r * .85 + Math.cos(a) * r * .98, z = Math.sin(a) * r * .98;
    b.add(blob(0), M(x, y, z, sz * (1.2 + rand()), sz * .35, sz, rand() * 6, a, 0), ['#5f7d3d', '#4f6c35', '#6a8644', '#7a8a46', '#55703a'][Math.floor(rand() * 5)], .2, rand);
    if (rand() < .4) b.add(blob(0), M(x + (rand() - .5) * sz, y + sz * .12, z, sz * .45, sz * .22, sz * .45), '#87964c', .2, rand);
  }
  b.as(DEAD);
  for (let k = 0; k < 5; k++) b.add(cyl(.03, .08, .7 + rand() * 1.2, 3), M(L * (.25 + rand() * .7), r * 1.4, (rand() - .5) * r, 1, 1, 1, rand() * 6.28, 0, .5 + rand() * .9), '#857e72');
  if (nurse) {
    // the seedlings along its back: little hemlocks (dark cones) and maples (a stem, a tuft of leaves)
    for (let k = 0; k < 8; k++) {
      const x = L * (.12 + k * .1 + rand() * .05), h = .35 + rand() * .7, y = r * 1.65;
      if (rand() < .5) { b.as(BARK).add(cyl(.015, .025, h, 3), M(x, y, (rand() - .5) * r * .6), '#5b4a3a'); b.as(LEAF).add(cone(h * .32, h * .8, 5), M(x, y + h * .25, (rand() - .5) * r * .4), '#2f4f37'); }
      else { b.as(BARK).add(cyl(.012, .02, h, 3), M(x, y, (rand() - .5) * r * .6), '#6a5646'); b.as(SHRUB).add(blob(0), M(x, y + h, (rand() - .5) * r * .5, h * .35, h * .2, h * .35), ['#5f8a3d', '#d68a2c', '#6c9342'][k % 3], .1, rand); }
    }
  }
  if (tipup) {
    // the root plate on end: a ragged disc of soil and roots 2.5–3.5 m across, a stone or two caught in it
    const R = 1.3 + rand() * .5;
    // (ragged, not a dome: three lobes of torn earth, a pale mineral-soil face, a lip of leaf litter on top —
    //  the plain dark disc read as a black ball against the litter: user's snapshots, 24 Nov)
    b.as(BARK).add(blob(1), M(-.25, R * .9, 0, .4, R, R * 1.05), '#6e5640', .35, rand);
    for (let k = 0; k < 3; k++) { const a = k * 2.1 + rand(); b.add(blob(1), M(-.25, R * .9 + Math.sin(a) * R * .55, Math.cos(a) * R * .6, .32, R * .55, R * .5), ['#7a6146', '#66503b', '#84694c'][k], .35, rand); }
    b.add(blob(0), M(-.02, R * .85, 0, .22, R * .7, R * .75), '#9a8264', .25, rand);
    b.as(SHRUB).add(blob(0), M(-.3, R * 1.85, 0, .5, .22, R * .8), '#a8782e', .2, rand);
    for (let k = 0; k < 14; k++) { const a = k / 14 * 6.28 + rand() * .3; b.add(cyl(.02, .07, R * (.5 + rand() * .5), 3), M(-.2, R * .9 + Math.sin(a) * R * .85, Math.cos(a) * R * .9, 1, 1, 1, 0, a, Math.PI / 2 + (rand() - .5) * .6), '#6f5a44'); }
    b.as(DEAD).add(blob(1), M(-.35, R * .5, R * .35, .35, .3, .4), '#8d8c84', .2, rand);
  } else {
    // a snapped end: splintered, pale
    b.as(DEAD).add(cone(r * .9, r * 1.4, 6), M(L + r * .4, r * .85, 0, 1, 1, 1, 0, 0, -Math.PI / 2), '#b4a68e', .3, rand);
  }
  return b.build();
}
/** Spring ephemerals gone to summer leaf (waterleaf, blue cohosh, touch-me-not; DEC's commonest understory plants): a
 *  low, soft clump of broad leaves, yellowing a little in September. */
function herb(seed) {
  // (user, 24 Nov: herbs "softer, yellowing"): a loose clump of broad, soft leaves on short stalks, held out and up, the
  // edges curling — waterleaf and touch-me-not in late September, more yellow than green now
  const rand = randomSequence(seed), b = new Builder(); b.as(SHRUB);
  const n = 9 + Math.floor(rand() * 4);
  for (let k = 0; k < n; k++) {
    const a = k * 2.4 + rand() * .6, tilt = 1. + rand() * .45, len = .14 + rand() * .1, h = .05 + rand() * .16;
    const col = ['#8f9c46', '#a8a44c', '#bfa64e', '#c9b25a', '#7f9442', '#b08a3c'][Math.floor(rand() * 6)];
    const out = new THREE.Vector3(Math.cos(a), 0, Math.sin(a)), base = out.clone().multiplyScalar(.04 + rand() * .08).setY(h);
    // the stalk
    b.add(cyl(.006, .008, h + .02, 3), M(base.x * .5, 0, base.z * .5), '#7d8a3e', 0, rand);
    const dir = out.clone().multiplyScalar(Math.sin(tilt)).setY(Math.cos(tilt)).normalize(), side = new THREE.Vector3(-out.z, 0, out.x);
    const face = new THREE.Vector3().crossVectors(side, dir).normalize();
    b.add(bladeGeo(.4), new THREE.Matrix4().makeBasis(side.clone().multiplyScalar(len * .85), dir.clone().multiplyScalar(len), face).setPosition(base), col, 0, rand);
  }
  return b.build();
}

/** Eastern white pine: tall, with long horizontal limbs carrying flat, layered sprays; a ragged, often flagged top. */
function whitePine(v, lod) {
  // eastern white pine: a tall straight trunk, long near-horizontal limbs in whorls, each carrying flat, ragged,
  // layered sprays of needles (dark blue-green, lighter at the tips); the crown irregular and a little flat-topped.
  // [test ride 28 Nov] ("pine trees"): it had read as a bare pole with a few discs and a hat on top — now a full,
  // layered crown: more whorls from a third of the way up, a collar of needles round the trunk at each, four pads
  // along each limb, a lifted, tufted top instead of the flat cap; the shape still open enough to see light through.
  const rand = randomSequence(5101 + v), b = new Builder(), H = 28 + v * 3, lean = rand() * 6.28;
  b.as(PLATED); limb(b, new THREE.Vector3(), dirOf(lean, Math.PI / 2 - .02), H * .97, .6, .12, lod ? 5 : 7, '#584536');
  if (!lod) MOUNTAIN_BUILDERS.stubs(b, rand, 8, H * .08, H * .32, 1.2, .45);
  b.as(LEAF);
  if (lod === 2) {
    b.add(blob(0), M(Math.cos(lean) * 1.2, H * .78, Math.sin(lean) * 1.2, 6, 4.2, 5.2, -lean), '#2f4d36');
    b.add(blob(0), M(-Math.cos(lean) * .8, H * .56, -Math.sin(lean) * .8, 5.4, 3, 4.6, -lean), '#2a4630');
    b.add(blob(0), M(0, H * .93, 0, 2.8, 2, 2.6, -lean), '#33513a');
    return b.build();
  }
  const whorls = lod ? 7 : 12, greens = ['#2b4734', '#33523b', '#3d5f43', '#466a4a'];
  for (let t = 0; t < whorls; t++) {
    const tf = t / (whorls - 1), y = H * (.32 + .6 * tf) + (rand() - .5) * .8, arms = lod ? 4 : 5 + (rand() < .5 ? 1 : 0);
    // the crown's outline: broad low down, still wide near the top (the mature pine's flat-topped, ragged look)
    const R = 7.2 * (1 - tf * .62) * (.85 + rand() * .3);
    // a collar of needles round the trunk: no bare pole between the limbs
    b.add(MOUNTAIN_BUILDERS.whorl(R * .42, .5, lod ? 5 : 7, .25, .35, rand), M((rand() - .5) * .4, y + .2, (rand() - .5) * .4, 1, 1, 1, rand() * 6.28), greens[t % 2], 0, rand);
    for (let a = 0; a < arms; a++) {
      if (rand() < .08) continue;   // a missing limb now and then: the open, irregular crown
      const az = lean * .4 + a / arms * 6.28 + (rand() - .5) * .9 + t * .9, reach = R * (.7 + rand() * .45);
      if (reach < 1) continue;
      const tilt = .08 + rand() * .14;
      b.as(PLATED); limb(b, new THREE.Vector3(0, y - .3, 0), dirOf(az, tilt), reach, .2, .05, lod ? 3 : 4, '#584536'); b.as(LEAF);
      // the spray: flat, overlapping pads along the outer limb, the outermost lightest, each a little lower (the droop)
      const pads = lod ? 2 : 4;
      for (let k = 0; k < pads; k++) {
        const f = .3 + k * (.62 / pads), len = reach * (.5 - k * .05), x = Math.cos(az) * reach * f, z = Math.sin(az) * reach * f;
        b.add(MOUNTAIN_BUILDERS.whorl(len, .6, lod ? 5 : 7, .22, .4, rand), M(x, y + reach * f * tilt + .1 + (rand() - .5) * .5 - k * .2, z, 1, 1.15, .75, -az + (rand() - .5) * .6), greens[Math.min(3, k)], 0, rand);
        if (!lod && k < 2) b.add(MOUNTAIN_BUILDERS.underside(len * .95, .2, 7), M(x, y + .05 - k * .2, z, 1, 1, .75, -az), '#1f3528', 0, rand);
      }
    }
  }
  // the top: a lifted tuft of short tiers round the leader, leaning with the tree (not a flat cap)
  for (let k = 0; k < 3; k++) b.add(MOUNTAIN_BUILDERS.whorl(2.4 - k * .65, .5, 6, .3, .35, rand), M(Math.cos(lean) * .5, H * (.93 + k * .025), Math.sin(lean) * .5, 1, 1, 1, rand() * 6.28), greens[2 + (k & 1)], 0, rand);
  return b.build();
}
// eastern hemlock and Norway spruce: the Going-to-the-Sun conifer builder (tiers with drooping, jagged rims)
const hemlock = (v, lod) => MOUNTAIN_BUILDERS.conifer(5201 + v, { H: 22 + v * 3, R: 4.2, colors: ['#2c4a38', '#355643', '#294536'], trunk: '#5b4636',
  trunkBase: .5, trunkTop: .18, trunkH: .55, droop: .45, jag: .28, seg: 7, layers: 9, crown: .12, top: 'nod', stubs: 3 }, lod);
const spruce = (v, lod) => MOUNTAIN_BUILDERS.conifer(5301 + v, { H: 20 + v * 3, R: 3.6, colors: ['#25412f', '#2d4b37', '#345440'], trunk: '#4d3b2e',
  trunkBase: .36, droop: .5, jag: .3, seg: 7, layers: 10, crown: .03, top: 'leader', under: 5 }, lod);

// shrubs as small multi-stemmed 'trees' for grow(): H and R at model size, a low fork, short dense branching
const SHRUBS = {
  dogwood: { H: 2.6, R: 1.5, fluff: 1, fork: .25, trunkR: .035, trunk: '#7a3328', bark: BARK, stems: 5, gnarl: .3, up: .1,
    levels: [[4, .35, .55, .45], [3, .3, .6, .25], [2, .4, .6, .12]],
    greens: ['#5a7d3a', '#6a8740', '#55763a'], fall: ['#8a3a34', '#a3473c', '#7a2f2c'], turn: [.55] },
  buckthorn: { H: 3.4, R: 1.9, fluff: 1, fork: .22, trunkR: .045, trunk: '#4f4339', bark: BARK, stems: 4, gnarl: .35, up: .08,
    levels: [[5, .3, .6, .45], [3, .3, .6, .25], [2, .4, .6, .12]],
    greens: ['#4d7232', '#557a36', '#62843d'], fall: ['#8a9a3c'], turn: [.15] },
  // ([tester feedback 29 Nov] more understory kinds, in the same atlas and pools) arrowwood viburnum: an upright clump
  // of straight stems, wine-red to purple in fall
  viburnum: { H: 2.9, R: 1.6, fluff: 1, fork: .3, trunkR: .035, trunk: '#6b5a4c', bark: BARK, stems: 6, gnarl: .2, up: .14, leaf: 1.05,
    levels: [[3, .4, .45, .42], [3, .3, .55, .22], [2, .4, .55, .11]],
    greens: ['#527838', '#5b803c'], fall: ['#7a2a3a', '#8e3444', '#6a3a4a', '#a8443c'], turn: [.7] },
  // spicebush: a loose, rounded shrub of the damp woods' edge, clear butter-yellow in fall
  spicebush: { H: 2.5, R: 1.8, fluff: .9, fork: .22, trunkR: .03, trunk: '#5c5248', bark: BARK, stems: 5, gnarl: .3, up: .07, leaf: 1.1,
    levels: [[4, .3, .7, .44], [3, .3, .6, .24], [2, .4, .6, .12]],
    greens: ['#62873e', '#6b8f42'], fall: ['#d8c03c', '#e2cc4a', '#c9b034'], turn: [.8] },
  // American hazelnut: broad and arching, many stems, its leaves going orange-yellow with green left in them
  hazel: { H: 3.2, R: 2.3, fluff: 1, fork: .2, trunkR: .04, trunk: '#6a5a48', bark: BARK, stems: 7, gnarl: .3, up: .05, leaf: 1.15,
    levels: [[4, .3, .75, .46], [3, .3, .6, .24], [2, .4, .6, .12]],
    greens: ['#55793a', '#5e823c'], fall: ['#b89a3a', '#c98a32', '#a8a040'], turn: [.5] },
};
// ---- understory: forest-edge and hedgerow shrubs, sumac (scarlet in early fall), saplings, ferns, logs and stumps
function shrubClump(seed, colors, n, r, h) {
  const rand = randomSequence(seed), b = new Builder();
  b.as(BARK); for (let k = 0; k < 3; k++) limb(b, new THREE.Vector3((rand() - .5) * r * .5, 0, (rand() - .5) * r * .5), dirOf(rand() * 6.28, 1.1 + rand() * .3), h * .7, .05, .02, 3, '#5b4a3a');
  b.as(SHRUB);
  for (let k = 0; k < n; k++) { const a = k * 2.4 + rand(), d = rand() * r * .55; b.add(blob(1), M(Math.cos(a) * d, h * (.45 + rand() * .35), Math.sin(a) * d, r * (.4 + rand() * .2), h * (.3 + rand() * .12), r * (.4 + rand() * .2), rand() * 6), colors[k % colors.length], 0, rand); }
  return b.build();
}
// [tester feedback 29 Nov] "Small shrubs with red tops — rework": the staghorn sumac as it grows — a rounded clonal
// clump, the tallest stems in the middle and shorter ones leaning out round them, each forking near the top into stout
// "antlers" that carry a dense umbrella of long pinnate fronds arching out and down, a few fronds lower down the stems
// too; the colour mixed through the clump (chose "Fuller, real sumac shape" and "Mixed fall colours"): the outer, upper
// fronds turned furthest — scarlet, orange — the inner and lower ones yellow or still green. `bias`: the clump's stage
// (sumac +.25 mostly scarlet, sumac2 0 orange and red, sumac3 −.25 yellow and green with red tops).
const SUMAC_RAMP = ['#6f8a3a', '#a39a3a', '#d8b03a', '#e5862f', '#df6a2a', '#d8432a', '#c62f1c', '#9e1f18'];
// ([10 Dec audit, Long Valley] `round`: late summer's sumac — Long Valley's "flat red discs on verges and hillsides": each
// stem's umbrella read from a distance as one flat scarlet disc on a bare stalk. Round, the fronds rise and arch at many
// angles all round each fork and a third tier grows lower down the stem, so the clump is a dome of leaves; the reds are
// muted toward olive and rust (a turning sumac's, not a flower's), most of the clump still green.)
const _sc = new THREE.Color(), _so = new THREE.Color('#6f7845');
function sumac(seed, bias = .25, round = false) {
  const rand = randomSequence(seed), b = new Builder(), Q = new THREE.Quaternion(), S = new THREE.Vector3(.95, 1, .28);
  const leaflet = (p, dir, len, col) => { Q.setFromUnitVectors(Y, dir); b.add(cone(.075, len, 3), new THREE.Matrix4().compose(p, Q, S), col, 0, rand); };   // (broader leaflets than before: a full frond)
  const ramp0 = (t) => muteFall(SUMAC_RAMP[Math.max(0, Math.min(SUMAC_RAMP.length - 1, Math.round(t * (SUMAC_RAMP.length - 1))))]);
  const ramp = round ? (t) => '#' + _sc.set(ramp0(t)).lerp(_so, t > .3 ? .35 : .1).getHexString() : ramp0;
  const frond = (base, az, el, L, pairs, stage) => {
    const d0 = dirOf(az, el), side = new THREE.Vector3().crossVectors(d0, Y).normalize();
    for (let j = 0; j < pairs; j++) {
      const t = (j + 1) / (pairs + 1), p = base.clone().addScaledVector(d0, t * L); p.y -= .45 * L * t * t;
      const len = .34 * (1 - t * .4) * (.9 + rand() * .2), col = ramp(stage + (rand() - .5) * .14 + t * .06);
      for (const sg of [-1, 1]) leaflet(p, side.clone().multiplyScalar(sg).addScaledVector(d0, .4).add(new THREE.Vector3(0, -.32, 0)).normalize(), len, col);
    }
    const tip = base.clone().addScaledVector(d0, L); tip.y -= .45 * L;
    leaflet(tip, d0.clone().add(new THREE.Vector3(0, -.45, 0)).normalize(), .26, ramp(stage + .08));
  };
  const stems = 7 + Math.floor(rand() * 2);
  for (let s = 0; s < stems; s++) {
    // a dome: the middle stems tallest and upright, the outer ones shorter, leaning out
    const a = s * 2.39996 + rand() * .6, r0 = s ? .25 + Math.sqrt(s / stems) * .8 : .05, outer = r0 / 1.05;
    const base = new THREE.Vector3(Math.cos(a) * r0, 0, Math.sin(a) * r0), h = (3.1 - outer * 1.3) * (.85 + rand() * .3);
    const lean = dirOf(a, 1.48 - outer * .3 + (rand() - .5) * .08), fork = base.clone().addScaledVector(lean, h * .66);
    b.as(BARK); limb(b, base, lean, h * .68, .065, .04, 4, '#6a5646');
    // the clump's own stage, further on outside and on top; a stem's fronds share it, a little jitter between them
    const st = .55 + bias + outer * .25 + (rand() - .5) * .3;
    // the antlers: two or three short, stout forks, each tipped with an umbrella of fronds
    const forks = 2 + (rand() < .35 ? 1 : 0);
    for (let f = 0; f < forks; f++) {
      const fa = a + (f - (forks - 1) / 2) * 1.3 + (rand() - .5) * .5, fd = dirOf(fa, 1.05 + rand() * .25), fl = .45 + rand() * .3;
      b.as(BARK); limb(b, fork, fd, fl, .04, .025, 3, '#6a5646');
      const top = fork.clone().addScaledVector(fd, fl);
      b.as(SHRUB);
      const n = round ? 6 : 4;
      if (round) for (let q = 0; q < n; q++) frond(top, fa + q * 1.047 + (rand() - .5) * .5, .4 + rand() * .65, .75 + rand() * .4, 7, st + (q % 3 === 1 ? .06 : 0));
      else for (let q = 0; q < n; q++) frond(top, fa + (q - 1.5) * 1.05 + (rand() - .5) * .4, .3 + rand() * .3, .9 + rand() * .35, 7, st + (q === 1 || q === 2 ? .06 : 0));
      if (rand() < .55) b.add(cone(.07, .3, 4), M(top.x, top.y + .02, top.z), '#7a2418');   // the seed cone
    }
    // a frond lower down the stem (leaves all down the upper stem, not just a tuft on top), a stage behind
    b.as(SHRUB);
    for (const at of round ? [.22, .34, .46, .56] : [.38, .52]) { const low = base.clone().addScaledVector(lean, h * (at + rand() * .08)); frond(low, a + (rand() - .5) * (round ? 4 : 2.2), .2 + rand() * (round ? .4 : .2), (.6 + rand() * .2) * (round ? 1.15 : 1), 5, st - .2); }
  }
  return b.build();
}
// a flat leaf blade, both faces: base at the origin, tip at +y (length 1), widest at `at` up it, width 1
function bladeGeo(at = .4) {
  const P = [0, 0, 0, -.5, at, 0, -.18, .82, 0, 0, 1, 0, .18, .82, 0, .5, at, 0], N = [], I = [];
  const pos = [...P, ...P];
  for (let k = 0; k < 6; k++) N.push(0, 0, 1); for (let k = 0; k < 6; k++) N.push(0, 0, -1);
  for (const [a, b, c] of [[0, 5, 4], [0, 4, 3], [0, 3, 2], [0, 2, 1]]) { I.push(a, b, c); I.push(c + 6, b + 6, a + 6); }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setIndex(I);
  return g;
}
function fern(seed) {
  // (user, 24 Nov: "green paper strips" → "Real fern fronds"): a crown of arching, twice-divided fronds — each a
  // rachis with paired pinnae, long in the middle and tapering to a fine tip, each pinna a row of little lobes — the
  // fronds of late September: most still green, some gone yellow, a few bronze and drooping. Drawn in 3D near the path
  // (near-trunks.js NearPlants), its card farther off.
  const rand = randomSequence(seed), b = new Builder(), Q = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0), Z = new THREE.Vector3(0, 0, 1);
  const lobe = (p, dir, up, len, w, col) => {
    // a blade along dir, its face turned toward `up` (the frond's own top)
    const x = new THREE.Vector3().crossVectors(dir, up).normalize(), zN = new THREE.Vector3().crossVectors(x, dir).normalize();
    const m = new THREE.Matrix4().makeBasis(x.multiplyScalar(w), dir.clone().multiplyScalar(len), zN).setPosition(p);
    b.add(bladeGeo(.45), m, col, 0, rand);
  };
  b.as(SHRUB);
  const fronds = 7 + Math.floor(rand() * 3);
  for (let f = 0; f < fronds; f++) {
    const a = f * 2.4 + rand() * .5, L = .75 + rand() * .45, up = .45 + rand() * .3, out = new THREE.Vector3(Math.cos(a), 0, Math.sin(a));
    const r = rand(), col = r < .1 ? '#8a5a2c' : r < .3 ? '#b49a46' : r < .4 ? '#9c9a44' : ['#4c7432', '#587f37', '#62893d'][f % 3];
    const droop = r < .1 ? .35 : 0;
    const at = (t) => out.clone().multiplyScalar(L * t + .03).add(new THREE.Vector3(0, Math.max(.02, (up - droop) * Math.sin(Math.PI * t * .7) - (.12 + droop) * t * t), 0));
    const N = 10;
    for (let k = 1; k <= N; k++) {
      const t = k / N, p0 = at(t - 1 / N), p = at(t), d = p.clone().sub(p0), dl = d.length(); d.normalize();
      const side = new THREE.Vector3().crossVectors(d, Y).normalize(), top = new THREE.Vector3().crossVectors(side, d).normalize();
      lobe(p0, d, top, dl * 1.05, .018, col);   // the rachis
      const plen = (.22 * Math.sin(Math.PI * Math.min(1, t * 1.1)) + .025) * (.9 + rand() * .2);
      for (const sg of [-1, 1]) {
        const pd = side.clone().multiplyScalar(sg).addScaledVector(d, .45).addScaledVector(top, -.12).normalize();
        // a pinna: lobes along it, shrinking to its tip
        const lobes = Math.max(1, Math.min(2, Math.round(plen / .09)));
        for (let q = 0; q < lobes; q++) {
          const u = (q + .5) / lobes, c = p.clone().addScaledVector(pd, plen * u);
          const ld = d.clone().addScaledVector(pd, .4).normalize(), lw = plen * .5 * (1 - u * .6);
          lobe(c, ld, top, Math.max(.02, lw), lw * .55, col);
        }
        lobe(p, pd, top, plen, .02, col);   // its midrib
      }
    }
  }
  void Q; void Z;
  return b.build();
}
function rock(seed, w, h) {
  // a fieldstone: a lichen-grey boulder half sunk, a moss cap on top
  const rand = randomSequence(seed), b = new Builder(); b.as(BARK);
  b.add(blob(1), M(0, h * .35, 0, w, h, w * (.7 + rand() * .3), rand() * 6), ['#8a8a82', '#7d7c74', '#95938a'][Math.floor(rand() * 3)], 0, rand);
  b.add(blob(1), M(w * .1, h * .8, 0, w * .6, h * .25, w * .5, rand() * 6), '#5f6f3c', 0, rand);
  return b.build();
}


/**
 * [zwift-look] A park bush of angled leaf sprites (user, 25 Nov — the Zwift reference: "bushes are several sprites on
 * angled", "5–10 leaf-cluster sprites per clump, each tilted a different way … dark at the base, sunlit on top; they
 * merge into continuous hedge masses"): leaf-cluster cards in three nested shells over a half dome, each card turned
 * to face out along its own direction (outward, up, sideways — never all upright), rolled at random about it; small and
 * dark inside, larger and lit at the rim; the colour graded from a dark base to a sunlit top and jittered card to card
 * between the bush's two tones; normals spherized from the dome's centre so the mass shades as one soft form. A few
 * short stems under it. o: { R, H (m), tones: [hex…], seed, wide (x stretch), cards (× count) }.
 */
export function angledBush(seed, o = {}) {
  const rand = randomSequence(seed), R = o.R ?? 1.2, H = o.H ?? R * .95, wide = o.wide ?? 1, tones = o.tones || ['#4f7434', '#5e8240', '#46682e'];
  const wood = new Builder(); wood.as(BARK);
  for (let k = 0; k < 4; k++) limb(wood, new THREE.Vector3((rand() - .5) * R * .4 * wide, 0, (rand() - .5) * R * .4), dirOf(rand() * 6.28, 1.05 + rand() * .35), H * .55, .03, .012, 3, '#4e4034');
  // the clumps (user, 26 Nov: "review and improve how the sprite sheets are stacked"): camera-facing leaf clumps
  // (leaf-cards.js) in three nested shells over a half dome — small and dark inside, middling halfway, large and lit at
  // the rim and top — each its own roll, the tones jittered clump to clump; a ring of low clumps at the foot so the bush
  // sits on the ground, not on a stalk; normals spherized from the dome's centre so the mass shades as one soft form
  const C = cardArrays();
  const cc = new THREE.Vector3(0, H * .38, 0), p = new THREE.Vector3(), m = new THREE.Vector3();
  const c0 = new THREE.Color(), c1 = new THREE.Color();
  const shells = [[.32, 6, .4, .5], [.66, 10, .48, .75], [.97, 14, .54, 1]];   // [radius fraction, cards, size (× R), shade]
  const k0 = o.cards ?? 1;
  const clump = (x, y, z, size, shade) => {
    p.set(x, Math.max(size * .5, y), z);
    const ti = Math.floor(rand() * tones.length), tj = Math.floor(rand() * tones.length);
    c0.set(tones[ti]).lerp(c1.set(tones[tj]), rand() * .5);
    const up = Math.min(1, p.y / H); c0.multiplyScalar((.5 + .6 * up) * shade * (.9 + rand() * .2));
    m.set((p.x - cc.x) / (R * wide), (p.y - cc.y) / H + .3, (p.z - cc.z) / R).normalize();
    pushCard(C, p, size, size * (.85 + rand() * .2), rand() * 6.283, false, m, Math.floor(rand() * 2) * .5, Math.floor(rand() * 2) * .5, c0);
  };
  for (const [fr, count, sz, shade] of shells) for (let i = 0; i < Math.round(count * k0); i++) {
    const a = i * 2.39996 + rand() * .9 + fr * 3, el = Math.asin(Math.min(1, .05 + Math.pow(rand(), 1.3) * .95));
    const dx = Math.cos(a) * Math.cos(el), dy = Math.sin(el), dz = Math.sin(a) * Math.cos(el);
    clump(dx * R * fr * wide, cc.y + dy * (H - cc.y) * fr * 1.05, dz * R * fr, R * sz * (.78 + rand() * .44), shade);
  }
  for (let i = 0; i < Math.round(6 * k0); i++) { const a = i / 6 * 6.283 + rand() * .6; clump(Math.cos(a) * R * .8 * wide, R * .22, Math.sin(a) * R * .8, R * .34 * (.8 + rand() * .4), .55); }
  const leaves = cardGeometry(C);
  return { wood: wood.build(), leaves };
}
/** [zwift-look] The park bushes (makeUpstateTrees({ bushes: true })): greens, a yellow-green, a burgundy viburnum, a
 *  low spreading one and a long hedge piece — each a row in the impostor atlas, its angled sprites near the camera. */
const PARK_BUSHES = {
  bushGreen: { seed: 6301, R: 1.25, tones: ['#4b7232', '#587e3b', '#42662c', '#6a8c45'] },
  bushYellow: { seed: 6311, R: 1.1, tones: ['#7f8f3a', '#9a9a3e', '#6f8636', '#b3a446'] },
  bushRed: { seed: 6321, R: 1.15, tones: ['#7a2a26', '#93392c', '#6a2a2a', '#a3532e'] },
  bushLow: { seed: 6331, R: 1.5, H: .85, wide: 1.25, tones: ['#4f7434', '#5e8240', '#7c8a3a'] },
  bushHedge: { seed: 6341, R: 1.3, H: 1.25, wide: 1.9, cards: 1.5, tones: ['#3f652c', '#4b7232', '#557a38'] },
};
// [tester feedback 29 Nov] "Increase tree shape variety": the main hardwoods grown in SHAPES forms, each in every fall
// stage (the variants were the stages alone, so a green sugar maple always had one shape). Variant v = shape × the
// species' stages + stage (pickVariant); shape 0 is the species as before (the same seeds).
const SHAPED = new Set(['sugarmaple', 'redmaple', 'redoak', 'whiteash', 'blackcherry', 'beech']);
const SHAPES = 3;
/** A species' form: 0 its own; 1 tall and narrow (limbs steeper, reaching up); 2 wide, flat and lopsided toward the light. */
/**
 * [crowns, 29 Nov] (user: "branches and crowns aren't quite believable and are repeated often" — vary the silhouette,
 * the branching, the size; the same memory): every variant its own form, not only its colour stage — the same rows in
 * the atlas, but no two of a species' nine grown alike: the fork higher or lower, the crown a little taller or wider,
 * the main limbs more or fewer, steeper or more spread, and now and then a crown that leans to one side. Gnarl eased a
 * little everywhere (calmer limbs).
 */
function varyForm(o, v, sh, k) {
  const h = (n) => { const x = Math.sin((k * 97 + v * 31 + sh * 13 + n * 7.7) * 12.9898) * 43758.5453; return x - Math.floor(x); };
  const sp = .9 + h(1) * .24, tall = .92 + h(2) * .16;
  return { ...o, H: o.H * tall, R: o.R * sp, fork: Math.max(.12, Math.min(.6, o.fork + (h(3) - .5) * .12)), gnarl: o.gnarl * (.7 + h(4) * .3),
    up: o.up * (.7 + h(5) * .7),
    levels: o.levels.map(([n, st, a, l], i) => [Math.max(2, n + (i === 0 ? Math.round((h(6) - .5) * 2.2) : 0)), st, a * (.88 + h(7 + i) * .24), l * (.92 + h(10 + i) * .16)]),
    ...(o.lop ? {} : h(13) < .3 ? { lop: .25 + h(14) * .25, lopA: h(15) * 6.283 } : {}) };
}
function shapeOf(o, sh) {
  if (!sh) return o;
  if (sh === 1) return { ...o, H: o.H * 1.12, R: o.R * .78, fork: Math.min(.6, o.fork + .06), up: o.up * 1.6 + .02, levels: o.levels.map(([n, st, a, l], i) => [n, st, a * (i ? .85 : .72), l * (i ? 1 : .9)]) };
  return { ...o, H: o.H * .88, R: o.R * 1.15, flat: true, up: o.up * .6, lop: .5, lopA: 1.3 + o.H, levels: o.levels.map(([n, st, a, l], i) => [n + (i ? 0 : 1), st, a * (i ? 1.05 : 1.15), l * (i ? 1 : 1.08)]) };
}

// [tree pilot, 20 Dec 2026] a scene's "trees": { "look": "fine" }: four ages of a kind in place of two alike — grown, slender and young, old and leaning with a crown open to one side, broad
let FINE_LOOK = false;
const ageOf = (o, v) => v === 0 ? o : v === 1 ? { ...shapeOf(o, 1), H: o.H * .72, R: o.R * .56, trunkR: o.trunkR * .5, leaf: (o.leaf ?? 1) * .95 } : v === 2 ? { ...shapeOf(o, 2), H: o.H * 1.02, trunkR: o.trunkR * 1.2, gnarl: o.gnarl * 1.45, lop: .75, fork: Math.max(.16, o.fork - .04) } : { ...o, H: o.H * .9, R: o.R * 1.18, levels: o.levels.map(([n, st, a, l], i) => [n + (i ? 0 : 1), st, a * 1.08, l * 1.08]) };
// [trunks v2, 20 Dec] each grown species' stem style and bark kind on the shared trunk kit (trunks.js STYLES, KIND); read
// only while trunks v2 is on, so the kit with it off is the kit it always was
const V2_STEMS = {
  sugarmaple: ['plain'], redmaple: ['plain'], redoak: ['oak', 'ridged'], whiteash: ['oak', 'ridged'], blackcherry: ['plain'], beech: ['beech', 'lenticel'],
  birch: ['birch'], willow: ['willow', 'ridged'], jmaple: ['plain', 'lenticel'], crabapple: ['gnarled', 'ridged'], redbud: ['plain'], fdogwood: ['plain'],
  serviceberry: ['birch', 'lenticel'], pear: ['plain', 'ridged'], birchclump: ['birch'], snag: ['conifer'],
  sugarmapleF: ['oak'], beechF: ['beech', 'lenticel'], hickory: ['oak', 'ridged'], basswood: ['oak', 'ridged'],
  elm: ['oak', 'ridged'], plane: ['oak', 'mottled'], tupelo: ['plain', 'ridged'], pinoak: ['oak', 'ridged'], ginkgo: ['plain', 'ridged'],
  saman: ['oak', 'ridged'], guamo: ['plain'], roble: ['oak', 'ridged'], encenillo: ['plain'], eucalipto: ['gum', 'mottled'], mango: ['oak'], guayabo: ['gum', 'mottled'],
  guayacan: ['plain', 'ridged'], gualanday: ['plain', 'ridged'],
  olivo: ['gnarled', 'ridged'], leccio: ['oak', 'ridged'], roverella: ['oak', 'ridged'], castagno: ['gnarled', 'ridged'], castagnoF: ['oak', 'ridged'], mimosa: ['plain'],
  faggioF: ['beech', 'lenticel'], aceroF: ['plain'], frassinoF: ['oak', 'ridged'], platane: ['oak', 'mottled'], tilleul: ['oak', 'ridged'], marronnier: ['oak', 'ridged'],
  avril: ['plain', 'lenticel'], cerisier: ['plain', 'lenticel'],
  sakura: ['gnarled', 'lenticel'], yamazakura: ['plain', 'lenticel'], kusu: ['oak', 'ridged'], keyaki: ['beech', 'mottled'], konara: ['oak', 'ridged'], momiji: ['plain', 'lenticel'],
  icho: ['plain', 'ridged'], shidare: ['gnarled', 'lenticel'],
  tawhai: ['beech', 'lenticel'], tawhairiki: ['beech', 'ridged'], maplegold: ['plain'], maplered: ['plain'], wiro: ['willow', 'ridged'],
  bjork: ['birch'], rogn: ['plain', 'lenticel'], older: ['plain', 'lenticel'],
  carballo: ['oak', 'ridged'], alcornoque: ['gnarled', 'ridged'], prinari: ['gnarled', 'ridged'], paltin: ['plain', 'ridged'], knotwilg: ['willow', 'ridged'], peuplier: ['plain', 'ridged'],
  tuliptree: ['plain', 'ridged'], sycamoreA: ['oak', 'mottled'], blackwalnut: ['oak', 'ridged'], blackoak: ['oak', 'ridged'], liveoak: ['gnarled', 'ridged'],   // [toolbox regions]
  cottonwood: ['oak', 'ridged'], aash: ['oak', 'ridged'], rolive: ['gnarled', 'ridged'], tamarisk: ['gnarled', 'ridged'], cwillow: ['willow', 'ridged'], gambel: ['gnarled', 'ridged'], selm: ['oak', 'ridged'],
};
let V2_STAMPED = false;
function stampStems() {
  if (V2_STAMPED) return; V2_STAMPED = true;
  for (const T of [SPECIES, FOREST_FORMS, PARK_SPECIES, ANDES_SPECIES, ITALIA_SPECIES, JAPAN_SPECIES, AOTEAROA_SPECIES, NORGE_SPECIES, DESERT_SPECIES, REGION_SPECIES])
    for (const [name, o] of Object.entries(T)) { const v = V2_STEMS[name]; if (v) { o.stem = v[0]; if (v[1]) o.bark2 = KIND[v[1]]; } }
}
/** The kit: every species' variants in three levels of detail, and the understory pieces. */
// the city park's trees (NYC's Central Park, user 25 Nov: "Mapped woods + real rows … London planes, elms, oaks, maples,
// tupelo in peak color"): only for a map that asks (makeUpstateTrees({ park: true })) — each is a row in the impostor atlas
const PARK_SPECIES = {
  // American elm: the Mall's cathedral — a tall trunk splitting low into a few long limbs that rise and arch out, a vase
  // with drooping tips; clear yellow in fall
  elm: { H: 26, R: 9, fork: .3, trunkR: .55, trunk: '#5a5048', bark: BARK, gnarl: .18, up: .1,
    levels: [[4, .35, .42, .55], [4, .45, .6, .28], [3, .4, .7, .14]],
    greens: ['#4f7a36', '#58843b', '#476f32'], fall: ['#d9b84a', '#cfa83c', '#e3c75e', '#c79a36'], turn: [.2, .6, .95] },
  // London plane: a broad, high crown on a straight trunk with mottled cream-and-olive bark; turns late, tawny
  plane: { H: 25, R: 8.5, fork: .38, trunkR: .6, trunk: '#9d9784', bark: BARK, leader: true, gnarl: .3, up: .04,
    levels: [[6, .38, .85, .42], [4, .3, .7, .22], [3, .35, .6, .11]],
    greens: ['#4c7234', '#557b38', '#466a30'], fall: ['#b79a48', '#a5843c', '#c4a656', '#8f7a42'], turn: [.15, .5, .85] },
  // black tupelo: a dense, flat-topped crown on short horizontal limbs; the brightest scarlet in the park
  tupelo: { H: 17, R: 5, fork: .45, trunkR: .35, trunk: '#4a3f37', bark: PLATED, leader: true, flat: true, gnarl: .3, up: .02,
    levels: [[7, .35, 1.2, .3], [3, .3, .7, .18], [3, .35, .6, .1]],
    greens: ['#3f6a30', '#477234'], fall: ['#c2241c', '#d8361f', '#a91c1a', '#e0502a'], turn: [.3, .8, 1] },
  // pin oak: a pyramid with drooping lower limbs; russet and bronze
  pinoak: { H: 22, R: 6.5, fork: .4, trunkR: .45, trunk: '#5a5048', bark: BARK, leader: true, gnarl: .35, up: -.02,
    levels: [[8, .3, 1.35, .32], [3, .3, .7, .18], [3, .35, .6, .1]],
    greens: ['#41622f', '#4a6c34'], fall: ['#9a4a24', '#b2622c', '#7e3f22'], turn: [0, .4, .8] },
  // [nyc-alive, item 3] ginkgo: a straight leader with few, steeply rising limbs and short spurs — an open, irregular cone
  // that broadens with age; the fan leaves turn all at once, an even butter yellow (no part-turned stage)
  ginkgo: { H: 18, R: 5, fork: .22, trunkR: .42, trunk: '#6b6155', bark: BARK, leader: true, gnarl: .28, up: .14,
    levels: [[6, .3, .62, .36], [3, .35, .55, .2], [3, .35, .5, .1]],
    greens: ['#5f8a3c', '#68923f', '#577f37'], fall: ['#e9cc46', '#f0d758', '#e4c43c', '#f3de6a'], turn: [.92, 1] },
};

// [central park, 19 Dec 2026] species of their own for a route's pack (packs/parkland.js): each from a tree above, at peak
const PEAK_SPECIES = {
  pelm: ['elm', { trunkR: .4, H: 23, R: 7.6, fork: .36, turn: [.78, .95], fall: ['#cfa23a', '#c08e30', '#d6b04c', '#b07f2e'] }], pplane: ['plane', { trunkR: .4, H: 23, R: 7, fork: .4, turn: [.35, .62] }],
  ppinoak: ['pinoak', { trunkR: .34, H: 20, R: 5.6, fork: .42, up: .03, turn: [.7, .9] }], predoak: ['redoak', { trunkR: .38, H: 21, R: 6.6, fork: .4, up: .04, turn: [.75, .92], fall: ['#9a4420', '#b4562a', '#8a3a22'] }],
  psugar: ['sugarmaple', { trunkR: .33, H: 19, R: 5.8, fork: .38, turn: [.82, .97], fall: ['#cb7a2c', '#c06728', '#d69838', '#ad4f22'] }], pscarlet: ['redmaple', { H: 16, R: 4.8, fork: .36, turn: [.85, .98], fall: ['#a83c28', '#b64c2c', '#8f3024', '#c06430'] }],
  ptupelo: ['tupelo', { H: 15, R: 4.4, turn: [.9, .98], fall: ['#9c3224', '#ad462c', '#862a24', '#ba5a32'] }], pginkgo: ['ginkgo', { H: 17, R: 4.6, fork: .3, turn: [.97, 1] }], plate: ['redoak', { trunkR: .36, H: 20, R: 6, fork: .4, up: .04, turn: [.1, .28], fall: ['#b89a3c', '#a38a38'] }],
};
// [km18, 12 Dec] the Valle del Cauca's trees (makeUpstateTrees({ andes: true }); KM 18, Cali's west hills): samán (the
// rain tree: a short trunk under a vast flat umbrella — the asaderos' shade), guamo (Inga, the coffee shade tree: low,
// dense, dark), roble andino (Quercus humboldtii, the Andean oak: a tall dark oval, the cloud forest's canopy), encenillo
// (Weinmannia: an irregular crown, the young leaves red-bronze), eucalyptus (the plantations by KM 18: tall, thin, pale
// trunks, grey-green tufts), and the two flowering street trees of Cali — guayacán amarillo (Handroanthus chrysanthus,
// bare limbs in solid yellow) and gualanday (Jacaranda caucana, lilac). The blossom is the tree's green here (a
// flowering species of its own, so a map sets how many are in bloom by its share in the mix).
// With them the forms the recipe can't grow (vegetation/andes-forms.js): palm, tree fern, guadua, plantain, yarumo.
const ANDES_SPECIES = {
  saman: { H: 16, R: 12, fork: .28, trunkR: .7, trunk: '#5a4e42', bark: BARK, flat: true, gnarl: .45, up: -.02, stems: 1,
    levels: [[6, .25, 1.25, .58], [4, .3, .8, .3], [3, .35, .7, .14]],
    greens: ['#4f7733', '#58803a', '#47702f'], fall: ['#4f7733', '#58803a'], turn: [0] },
  guamo: { H: 11, R: 5.5, fork: .3, trunkR: .32, trunk: '#5d554b', bark: BARK, flat: true, gnarl: .35, up: .02,
    levels: [[5, .3, 1, .45], [4, .3, .7, .25], [3, .35, .6, .12]],
    greens: ['#2f5a2c', '#376331', '#2a5228'], fall: ['#2f5a2c', '#376331'], turn: [0] },
  roble: { leaf: 1.1, H: 24, R: 6.5, fork: .4, trunkR: .5, trunk: '#4a423a', bark: BARK, leader: true, gnarl: .3, up: .05,
    levels: [[7, .3, .95, .36], [4, .3, .7, .22], [3, .35, .6, .11]],
    greens: ['#2c4f2c', '#33582f', '#284828'], fall: ['#2c4f2c', '#33582f'], turn: [0] },
  encenillo: { H: 14, R: 5, fork: .35, trunkR: .3, trunk: '#5b4a3e', bark: BARK, gnarl: .55, up: .04, stems: 2,
    levels: [[5, .35, .9, .42], [4, .35, .7, .24], [3, .35, .6, .12]],
    greens: ['#3c5e34', '#4a6236', '#5c5e38', '#44663a'], fall: ['#3c5e34', '#5a5636'], turn: [0] },
  eucalipto: { H: 28, R: 4, fork: .55, trunkR: .38, trunk: '#c9c2b0', bark: WHITE, leader: true, gnarl: .25, up: .1,
    levels: [[5, .35, .6, .32], [3, .35, .6, .2], [3, .35, .6, .1]],
    greens: ['#6f8a74', '#7a957d', '#64806a'], fall: ['#6f8a74', '#7a957d'], turn: [0] },
  // [km18 realism, 13 Dec] the barrio's yard trees: mango (a dense dark dome on a short trunk, the commonest yard tree in
  // Cali's barrios) and guayabo (guava: low, crooked, a mottled tan trunk, light green)
  mango: { H: 10, R: 5.5, fork: .28, trunkR: .36, trunk: '#4e443a', bark: BARK, gnarl: .3, up: .03,
    levels: [[6, .3, 1, .5], [4, .3, .75, .28], [3, .35, .6, .14]],
    greens: ['#1f4224', '#264a28', '#2c5230'], fall: ['#1f4224', '#3a5a2c'], turn: [0] },
  guayabo: { H: 6, R: 3.5, fork: .25, trunkR: .16, trunk: '#9a7a5a', bark: BARK, gnarl: .7, up: .05, stems: 2,
    levels: [[5, .35, .9, .45], [3, .35, .7, .26], [3, .35, .6, .12]],
    greens: ['#5a7a38', '#64843e', '#4f7032'], fall: ['#5a7a38', '#64843e'], turn: [0] },
  guayacan: { H: 13, R: 6, fork: .32, trunkR: .34, trunk: '#5e544a', bark: BARK, gnarl: .5, up: .06,
    levels: [[5, .35, .95, .45], [4, .3, .7, .24], [3, .35, .6, .12]],
    greens: ['#e9c22a', '#dcb530', '#6f8a3e', '#e2bc28'], fall: ['#e9c22a', '#f0cc35'], turn: [0] },
  gualanday: { H: 14, R: 6.5, fork: .32, trunkR: .34, trunk: '#5a5048', bark: BARK, flat: true, gnarl: .45, up: .03,
    levels: [[5, .35, 1, .46], [4, .3, .7, .24], [3, .35, .6, .12]],
    greens: ['#6f8a4a', '#9a8cb8', '#64823f', '#a596c2', '#6a8645'], fall: ['#6f8a4a', '#9a8cb8'], turn: [0] },
};

// [italy, 15 Dec 2026] the Mediterranean belt's grown trees (makeUpstateTrees({ italia: true }); packs/italia.js): the olive
// (low, gnarled, silver), holm oak (a dense dark dome, evergreen), downy oak, sweet chestnut (gold in October: two stages,
// green and turned, the turned one only in a fall scene's mix) and the Riviera's mimosa in March flower
const ITALIA_SPECIES = {
  olivo: { H: 5.5, R: 3.1, fork: .24, trunkR: .32, trunk: '#6f6557', bark: BARK, gnarl: .8, up: 0, stems: 2,
    levels: [[5, .4, .85, .45], [4, .4, .7, .25], [3, .35, .6, .12]], greens: ['#8a9778', '#98a488', '#7d8b6c'], fall: ['#8a9778', '#98a488'], turn: [0] },
  leccio: { H: 11, R: 5, fork: .28, trunkR: .34, trunk: '#4c443b', bark: BARK, gnarl: .4, up: .03,
    levels: [[6, .3, .95, .48], [4, .3, .75, .27], [3, .35, .6, .13]], greens: ['#34502f', '#3c5a35', '#2d472a'], fall: ['#34502f', '#3c5a35'], turn: [0] },
  roverella: { H: 13, R: 5.5, fork: .34, trunkR: .36, trunk: '#5e5348', bark: BARK, gnarl: .55, up: .03,
    levels: [[5, .4, .85, .46], [4, .35, .7, .26], [3, .35, .6, .13]], greens: ['#5d7b41', '#688648', '#547139'], fall: ['#a8803f', '#b58b45'], turn: [0] },
  castagno: { H: 19, R: 7.5, fork: .3, trunkR: .58, trunk: '#5c5147', bark: BARK, gnarl: .35, up: .04,
    levels: [[6, .35, .95, .46], [4, .35, .7, .26], [3, .35, .6, .13]], greens: ['#54783a', '#5f8440', '#4b6d34'], fall: ['#c99a3a', '#d4a844', '#b5822f'], turn: [0] },
  castagnoF: { H: 19, R: 7.5, fork: .3, trunkR: .58, trunk: '#5c5147', bark: BARK, gnarl: .35, up: .04,
    levels: [[6, .35, .95, .46], [4, .35, .7, .26], [3, .35, .6, .13]], greens: ['#b89a44', '#a98a3a', '#8f9144'], fall: ['#c99a3a', '#b5822f'], turn: [0] },
  mimosa: { H: 6.5, R: 3.2, fork: .28, trunkR: .15, trunk: '#6f6a5f', bark: BARK, gnarl: .4, up: .05, stems: 2,
    levels: [[5, .35, .9, .45], [4, .3, .7, .25], [3, .35, .6, .12]], greens: ['#f0cf3a', '#e6c12e', '#8f9f62', '#efd04a'], fall: ['#f0cf3a'], turn: [0] },
  // (October above Lake Como: beech in copper, field maple gold and orange, ash pale yellow)
  faggioF: { H: 18, R: 6.5, fork: .34, trunkR: .42, trunk: '#8b867c', bark: BARK, gnarl: .25, up: .05,
    levels: [[6, .35, .95, .46], [4, .35, .7, .26], [3, .35, .6, .13]], greens: ['#b8803a', '#c08a3c', '#a56a30'], fall: ['#b5652c'], turn: [0] },
  aceroF: { H: 12, R: 4.6, fork: .3, trunkR: .28, trunk: '#6b5f52', bark: BARK, gnarl: .35, up: .04,
    levels: [[5, .4, .9, .46], [4, .35, .7, .26], [3, .35, .6, .13]], greens: ['#d9ad3a', '#d39a34', '#c97c2e'], fall: ['#d9a12e'], turn: [0] },
  frassinoF: { H: 17, R: 5.5, fork: .36, trunkR: .36, trunk: '#7d7567', bark: BARK, gnarl: .25, up: .06,
    levels: [[5, .4, .85, .46], [4, .35, .7, .26], [3, .35, .6, .13]], greens: ['#c7b04a', '#b3a748', '#8f9a48'], fall: ['#c7b04a'], turn: [0] },  // [france, 15 Dec] (packs/france.js: the avenues' planes, limes and horse chestnuts; the North in April: fresh leaf, blossom)
  platane: { H: 17, R: 6.2, fork: .38, trunkR: .3, trunk: '#aaa48e', bark: BARK, gnarl: .35, up: .05,
    levels: [[6, .35, .95, .46], [4, .35, .7, .26], [3, .35, .6, .13]], greens: ['#6f8f48', '#7c9b52', '#64843f'], fall: ['#c2a24a'], turn: [0] },
  tilleul: { H: 13, R: 4.6, fork: .28, trunkR: .34, trunk: '#6a6156', bark: BARK, gnarl: .25, up: .06,
    levels: [[6, .35, .95, .48], [4, .35, .7, .27], [3, .35, .6, .13]], greens: ['#5f8440', '#6c9049', '#557a39'], fall: ['#c9b04a'], turn: [0] },
  marronnier: { H: 14, R: 5.6, fork: .25, trunkR: .42, trunk: '#5c5147', bark: BARK, gnarl: .3, up: .04,
    levels: [[6, .3, .95, .48], [4, .3, .75, .27], [3, .35, .6, .13]], greens: ['#436a34', '#4d753b', '#3b602e'], fall: ['#b5822f'], turn: [0] },
  avril: { H: 14, R: 5, fork: .32, trunkR: .32, trunk: '#6b6256', bark: BARK, gnarl: .35, up: .05,
    levels: [[5, .4, .9, .46], [4, .35, .7, .26], [3, .35, .6, .13]], greens: ['#9ab85a', '#a8c468', '#8aa94e'], fall: ['#a8c468'], turn: [0] },
  cerisier: { H: 7, R: 3.4, fork: .28, trunkR: .2, trunk: '#5a4a42', bark: BARK, gnarl: .4, up: .04,
    levels: [[5, .35, .9, .46], [4, .35, .7, .26], [3, .35, .6, .13]], greens: ['#f4ece8', '#f0dfe0', '#e6d8d0', '#b9c88a'], fall: ['#f4ece8'], turn: [0] },
};

// [japan, 16 Dec 2026] Japan in the first week of April (makeUpstateTrees({ japan: true }); packs/japan.js): the Somei-Yoshino cherry in
// full flower (a low, wide, black-limbed crown), the mountain cherry (taller, white flower among bronze young leaves), camphor,
// zelkova and konara oak in their first leaf, the green maple. The forms the recipe can't grow are vegetation/japan-forms.js
const JAPAN_SPECIES = {
  // [tokyo marquee, 19 Dec] one pale pink (petals): the cards' spread of pinks and their shading turned the crown to dark and grey patches, and Tokyo's polish had swapped the tree
  // for a block model rather than mend it; smaller sprays, a slimmer black trunk
  sakura: { bloom: 1.06, petals: true, leaf: .7, H: 9.4, R: 5, fork: .42, trunkR: .18, trunk: '#3d3431', bark: BARK, gnarl: .5, up: .08, flat: true,
    levels: [[7, .3, 1.0, .5], [5, .3, .75, .28], [4, .35, .6, .14]], greens: ['#fccdd9', '#fbd5de', '#fac7d4', '#fcdce4'], fall: ['#fccdd9', '#fbd5de'], turn: [0] },
  yamazakura: { petals: true, bloom: 1.08, leaf: .74, H: 12, R: 4.8, fork: .3, trunkR: .3, trunk: '#5a4a42', bark: BARK, gnarl: .35, up: .05,
    levels: [[5, .4, .85, .46], [4, .35, .7, .26], [3, .35, .6, .13]], greens: ['#fbd3d8', '#fac9d0', '#ecbfae', '#fbd0d7'], fall: ['#fbd3d8', '#fac9d0'], turn: [0] },
  kusu: { H: 17, R: 8, fork: .24, trunkR: .7, trunk: '#5f554a', bark: BARK, gnarl: .4, up: .03,
    levels: [[6, .3, .95, .5], [4, .3, .75, .28], [3, .35, .6, .13]], greens: ['#4f7636', '#5f863e', '#416a30', '#86a04a'], fall: ['#4f7636', '#5f863e'], turn: [0] },
  keyaki: { H: 17, R: 6.5, fork: .26, trunkR: .42, trunk: '#7a7066', bark: BARK, gnarl: .2, up: .1,
    levels: [[6, .3, .5, .52], [4, .4, .6, .27], [3, .4, .65, .13]], greens: ['#93b25a', '#a3c068', '#84a44e'], fall: ['#93b25a', '#a3c068'], turn: [0] },
  konara: { H: 14, R: 5, fork: .34, trunkR: .3, trunk: '#6b6256', bark: BARK, gnarl: .4, up: .05,
    levels: [[5, .4, .9, .46], [4, .35, .7, .26], [3, .35, .6, .13]], greens: ['#a3b86a', '#b3c67c', '#8faa5a'], fall: ['#a3b86a', '#b3c67c'], turn: [0] },
  momiji: { H: 7, R: 3.8, fork: .22, trunkR: .17, trunk: '#6a6055', bark: BARK, gnarl: .5, up: .02, flat: true, stems: 2,
    levels: [[5, .35, .95, .46], [4, .35, .75, .26], [3, .35, .6, .13]], greens: ['#a9c456', '#bcd068', '#98b54a', '#c08a4e'], fall: ['#a9c456', '#bcd068'], turn: [0] },
  // the street ginkgo in April: a narrow crown of steep limbs in fresh yellow-green
  icho: { leaf: .6, H: 10.5, R: 2.7, fork: .24, trunkR: .13, trunk: '#80776a', bark: BARK, leader: true, gnarl: .24, up: .12,
    levels: [[7, .3, .62, .4], [4, .35, .6, .22], [3, .35, .5, .11]], greens: ['#b2cc5c', '#bfd76a', '#a4c052', '#cbdd78'], fall: ['#8fae4c', '#9dbb58'], turn: [0] },
  shidare: { bloom: 1.15, petals: true, droop: true, leaf: .62, H: 8.6, R: 4.6, fork: .34, trunkR: .3, trunk: '#453a36', bark: BARK, gnarl: .45, up: .1, flat: true,
    levels: [[7, .35, .9, .5], [4, .35, .75, .28], [3, .4, .6, .15]], greens: ['#f9c3d2', '#fbcfda', '#f6b8ca', '#fddbe4'], fall: ['#f9c3d2', '#fbcfda'], turn: [0] },
};

// [new zealand, 16 Dec 2026] The South Island (makeUpstateTrees({ aotearoa: true }); packs/aotearoa.js): silver beech in flat dark layers,
// the smaller mountain beech, and the settlers' trees in late autumn — maple gold, maple red, golden willow. The forms the recipe can't
// grow are vegetation/aotearoa-forms.js
const NORGE_SPECIES = {   // [norway, 17 Dec] the fjords' birch (smaller and denser than the upstate paper birch), rowan in berry, grey alder
  bjork: { leaf: .6, H: 11, R: 3, fork: .34, trunkR: .17, trunk: '#e6e2d6', bark: WHITE, leader: true, stems: 2, gnarl: .3, up: .07,
    levels: [[5, .4, .8, .46], [4, .35, .7, .26], [3, .35, .6, .13]], greens: ['#7f9f4a', '#8fae56', '#6f8f40', '#a0b862'], fall: ['#7f9f4a', '#8fae56'], turn: [0] },
  rogn: { leaf: .66, H: 7, R: 2.6, fork: .28, trunkR: .12, trunk: '#7c776c', bark: BARK, gnarl: .3, up: .06, stems: 2, fruit: '#c8321e',
    levels: [[5, .35, .85, .46], [4, .35, .7, .26], [3, .35, .6, .13]], greens: ['#5f8640', '#6c944a', '#527638'], fall: ['#5f8640', '#6c944a'], turn: [0] },
  older: { leaf: .8, H: 9, R: 3, fork: .26, trunkR: .16, trunk: '#6f6a60', bark: BARK, gnarl: .3, up: .06, stems: 3,
    levels: [[5, .35, .8, .46], [4, .35, .7, .26], [3, .35, .6, .13]], greens: ['#567a3c', '#648a46', '#4a6c34'], fall: ['#567a3c', '#648a46'], turn: [0] },
};
const AOTEAROA_SPECIES = {
  tawhai: { leaf: .62, H: 20, R: 4.6, fork: .34, trunkR: .42, trunk: '#6b6459', bark: BARK, leader: true, flat: true, gnarl: .35, up: .02,
    levels: [[6, .4, 1.05, .46], [4, .35, .75, .26], [3, .35, .6, .13]], greens: ['#3d5a34', '#4a6a3c', '#33502f', '#5a7444'], fall: ['#3d5a34', '#4a6a3c'], turn: [0] },
  tawhairiki: { leaf: .55, H: 11, R: 3.4, fork: .28, trunkR: .24, trunk: '#4f473e', bark: BARK, leader: true, flat: true, gnarl: .5, up: .02,
    levels: [[6, .32, 1.0, .48], [4, .35, .75, .26], [3, .35, .6, .13]], greens: ['#4a5c34', '#586a3c', '#3e502e', '#6a7446'], fall: ['#4a5c34', '#586a3c'], turn: [0] },
  maplegold: { H: 13, R: 5, fork: .28, trunkR: .32, trunk: '#5c5147', bark: BARK, gnarl: .3, up: .05,
    levels: [[6, .3, .85, .48], [4, .35, .7, .27], [3, .35, .6, .13]], greens: ['#e6a92e', '#f0bf4a', '#d98d28', '#c9a23a'], fall: ['#e6a92e', '#d98d28'], turn: [0] },
  maplered: { H: 11, R: 4.4, fork: .28, trunkR: .28, trunk: '#5c5147', bark: BARK, gnarl: .3, up: .05,
    levels: [[6, .3, .85, .48], [4, .35, .7, .27], [3, .35, .6, .13]], greens: ['#c24a2a', '#d8662e', '#a83a26', '#e08a3a'], fall: ['#c24a2a', '#d8662e'], turn: [0] },
  wiro: { H: 13, R: 5.6, fork: .28, trunkR: .42, trunk: '#6a5e4e', bark: BARK, droop: true, gnarl: .3, up: .04,
    levels: [[6, .3, .75, .5], [4, .35, .7, .28], [3, .35, .6, .14]], greens: ['#dcb83e', '#e8c856', '#c8a634', '#b0a040'], fall: ['#dcb83e', '#c8a634'], turn: [0] },
};

// [out-west] the red-rock desert's trees (makeUpstateTrees({ desert: true }), Out West 26 Nov 2026): Fremont cottonwood
// by the washes and in town (a broad, open crown, gold in fall), Utah juniper and two-needle pinyon on the benches —
// short, gnarled, their foliage in loose clumps over a twisted trunk (no leaf cards: tufts, as the lodgepole's)
const DESERT_SPECIES = {
  cottonwood: { H: 19, R: 8.5, fork: .32, trunkR: .62, trunk: '#7d7266', bark: BARK, gnarl: .4, up: .02,
    levels: [[5, .45, .8, .46], [4, .35, .7, .26], [3, .35, .6, .13]],
    greens: ['#7c9a48', '#86a34e', '#6f8e42'], fall: ['#e6bd3a', '#f0cc4e', '#d9a72e', '#c9a33a'], turn: [.55, .85, 1] },
  // Kanab's town trees (user, 26 Nov): Arizona ash (a tidy round crown, dark glossy green, yellow in fall) and Russian
  // olive (small, crooked, the leaves a dusty silver-grey that barely turns)
  aash: { H: 11, R: 5.2, fork: .38, trunkR: .36, trunk: '#6f675e', bark: BARK, gnarl: .25, up: .05,
    levels: [[4, .5, .75, .5], [4, .4, .65, .3], [3, .35, .6, .15]],
    greens: ['#4f7436', '#5a7f3c', '#486a31'], fall: ['#d9c24a', '#e2cf5c', '#c7b043'], turn: [.4, .8, 1] },
  rolive: { H: 7, R: 4.2, fork: .25, trunkR: .3, trunk: '#4f453c', bark: BARK, gnarl: .7, up: -.02,
    levels: [[5, .45, .85, .45], [4, .4, .7, .25], [3, .35, .6, .12]],
    greens: ['#9aa58e', '#a9b39b', '#8f9b84'], fall: ['#a3a47e', '#aaa784', '#9a9a76'], turn: [.2, .5, .8] },
  // [plants phase 2, 27 Nov] (claude/desert-plant-life-plan.md) — the creek's thicket: tamarisk (saltcedar: feathery
  // grey-green sprays on many stems, rust-orange in fall; it lines Kanab Creek) and coyote willow (dense, thin, upright
  // stems, gold in fall); Gambel oak above ~1,800 m (clumps of small crooked trees, orange-red to brown in fall); and
  // the town's Siberian elm (the commonest street and alley tree in Utah towns, a rough rounded crown, yellow late)
  tamarisk: { H: 5, R: 3, fluff: 1.2, fork: .2, trunkR: .09, trunk: '#6a4f3e', bark: BARK, stems: 6, gnarl: .45, up: .02,
    levels: [[5, .35, .7, .45], [4, .35, .6, .25], [3, .4, .6, .12]],
    greens: ['#7d8a6a', '#86926f', '#748263'], fall: ['#b5733a', '#c4844a', '#a3683a', '#c79a5a'], turn: [.85] },
  cwillow: { H: 3.6, R: 1.5, fluff: .9, fork: .15, trunkR: .04, trunk: '#8a5a38', bark: BARK, stems: 9, gnarl: .2, up: .28,
    levels: [[4, .3, .55, .4], [3, .3, .5, .22], [2, .4, .5, .1]],
    greens: ['#7c9450', '#869c56', '#72894a'], fall: ['#c9b346', '#d4bd52', '#b9a43e'], turn: [.8] },
  gambel: { H: 6, R: 3, fork: .3, trunkR: .16, trunk: '#5c5148', bark: BARK, stems: 3, gnarl: .6, up: 0,
    levels: [[5, .4, .8, .45], [4, .35, .65, .25], [3, .35, .6, .12]],
    greens: ['#4f6c35', '#58753a'], fall: ['#b4552a', '#c46a30', '#9a4a26', '#a8743a'], turn: [.6, .9] },
  selm: { H: 13, R: 6, fork: .35, trunkR: .42, trunk: '#5e554c', bark: BARK, gnarl: .45, up: .02,
    levels: [[5, .45, .8, .46], [4, .35, .7, .26], [3, .35, .6, .13]],
    greens: ['#56773a', '#5f803f'], fall: ['#b9a84a', '#c6b553', '#a8a04a'], turn: [.5] },
};
// [toolbox regions, 21 Dec 2026] the grown broadleaves of the regions that borrowed another's (makeUpstateTrees({ regional: true }); packs
// iberia, hellas, carpathia, lowland, appalachia, sierra): the Atlantic oak of the Basque coast, Asturias and Flanders; the cork oak; the
// Greek hills' kermes oak; the Carpathian sycamore; Flanders' pollard willow and Lombardy poplar; Pennsylvania's tulip tree, sycamore and
// black walnut; California's black oak and coast live oak. The conifers are endless-trees.js EXTRA's (greekfir, aleppo, uncinata, sequoia …)
const REGION_SPECIES = {
  carballo: { H: 18, R: 7, fork: .32, trunkR: .5, trunk: '#5a5046', bark: BARK, gnarl: .55, up: .02,
    levels: [[6, .35, .95, .46], [4, .35, .72, .26], [3, .35, .6, .13]], greens: ['#4f7236', '#5a7d3c', '#466830'], fall: ['#a8803f', '#b58b45'], turn: [0] },
  alcornoque: { H: 10, R: 5.5, fork: .26, trunkR: .4, trunk: '#9a5e3e', bark: BARK, gnarl: .65, up: .01, stems: 2,
    levels: [[5, .35, .95, .46], [4, .35, .72, .26], [3, .35, .6, .13]], greens: ['#3e5a34', '#47643a', '#36502e'], fall: ['#3e5a34', '#47643a'], turn: [0] },
  prinari: { H: 5, R: 3, fork: .2, trunkR: .16, trunk: '#5a4e44', bark: BARK, gnarl: .7, up: .02, stems: 3,
    levels: [[5, .35, .9, .45], [4, .35, .7, .25], [3, .35, .6, .12]], greens: ['#3f5a32', '#4a6638', '#365030'], fall: ['#3f5a32', '#4a6638'], turn: [0] },
  paltin: { H: 20, R: 7, fork: .36, trunkR: .46, trunk: '#7a7064', bark: BARK, gnarl: .25, up: .05,
    levels: [[6, .35, .9, .46], [4, .35, .7, .26], [3, .35, .6, .13]], greens: ['#4f7a38', '#5a843e', '#477034'], fall: ['#c9a23a', '#d4ae44'], turn: [0] },
  knotwilg: { leaf: .7, H: 6.5, R: 3.2, fork: .55, trunkR: .45, trunk: '#6a6052', bark: BARK, gnarl: .3, up: .3,
    levels: [[14, .92, .35, .42], [3, .3, .4, .2], [2, .4, .4, .1]], greens: ['#8aa070', '#94a87a', '#7f966a'], fall: ['#b8b05a'], turn: [0] },
  peuplier: { leaf: .7, H: 24, R: 2.2, fork: .1, trunkR: .4, trunk: '#6f6a60', bark: BARK, leader: true, gnarl: .15, up: .25,
    levels: [[12, .1, .18, .3], [3, .3, .3, .12], [2, .4, .4, .06]], greens: ['#5f8840', '#6a9248', '#557c3a'], fall: ['#d8c040'], turn: [0] },
  tuliptree: { H: 32, R: 5.5, fork: .6, trunkR: .55, trunk: '#6b6459', bark: PLATED, leader: true, gnarl: .15, up: .1,
    levels: [[7, .58, .6, .25], [4, .3, .62, .15], [3, .35, .6, .085]], greens: ['#5f8a3c', '#6a9444', '#558034'], fall: ['#d9b83a', '#e4c44a'], turn: [0] },
  sycamoreA: { H: 26, R: 8, fork: .35, trunkR: .55, trunk: '#d8d2c2', bark: WHITE, gnarl: .45, up: .03,
    levels: [[6, .35, .9, .46], [4, .35, .72, .26], [3, .35, .6, .13]], greens: ['#6a8a42', '#74944a', '#5f803c'], fall: ['#b89a4a'], turn: [0] },
  blackwalnut: { leaf: .8, H: 22, R: 7, fork: .4, trunkR: .48, trunk: '#3e3630', bark: PLATED, gnarl: .35, up: .03,
    levels: [[5, .4, .85, .46], [4, .35, .7, .26], [3, .35, .6, .13]], greens: ['#7a9a48', '#86a452', '#6f8f40'], fall: ['#c9b84a'], turn: [0] },
  blackoak: { H: 20, R: 7.5, fork: .32, trunkR: .5, trunk: '#3f3832', bark: BARK, gnarl: .5, up: .03,
    levels: [[6, .35, .95, .46], [4, .35, .72, .26], [3, .35, .6, .13]], greens: ['#5a7a3a', '#66843f', '#4f7034'], fall: ['#b8823a'], turn: [0] },
  liveoak: { H: 12, R: 8, fork: .22, trunkR: .5, trunk: '#4f463e', bark: BARK, gnarl: .8, up: -.02, stems: 2, flat: true,
    levels: [[6, .3, 1.0, .5], [4, .35, .75, .28], [3, .35, .6, .14]], greens: ['#3d5530', '#465e36', '#36502c'], fall: ['#3d5530', '#465e36'], turn: [0] },
};
// [shrub style, 27 Nov] faceted (flat-shaded, a shade per facet, ragged lumps): the kit is built smooth for the grown
// trees' leaf clumps, and these read as bunches of balls ("circular balls … not the desired style")
const desertConifer = (seed, o, lod) => withSmooth(false, () => desertConiferBody(seed, o, lod));
function desertConiferBody(seed, o, lod) {
  // a juniper or pinyon: short, twisted trunks splitting low, the foliage in many small, dense, irregular clumps from
  // near the ground up (a ragged ovoid, flat in places, gaps you see the trunk through), darker underneath; the far
  // tier a few blobs
  const rand = randomSequence(seed), b = new Builder(), H = o.H, R = o.R;
  const stems = o.stems ?? 1;
  b.as(BARK);
  for (let s = 0; s < stems; s++) {
    const a = rand() * 6.28, lean = (stems > 1 ? .32 : .1) + rand() * .15;
    b.add(cyl(.06, o.trunkR, H * .5, lod ? 4 : 6), M(Math.cos(a) * .12, 0, Math.sin(a) * .12, 1, 1, 1, -a, 0, lean), o.trunk);
    if (!lod) for (let k = 0; k < 4; k++) { const ka = a + (rand() - .5) * 3; b.add(cyl(.025, .06, R * .75, 4), M(Math.cos(a) * H * .1, H * (.18 + rand() * .25), Math.sin(a) * H * .1, 1, 1, 1, -ka, 0, .8 + rand() * .6), o.trunk); }
  }
  b.as(0);
  // (a dead one — pinyon die-off, an old juniper gone silver: user-facing plan, P1 — bare twisted limbs, no foliage)
  if (o.dead) {
    if (lod !== 2) for (let k = 0; k < (lod ? 4 : 9); k++) { const ka = rand() * 6.28, y = H * (.2 + rand() * .45); b.add(cyl(.02, .07, R * (.6 + rand() * .5), 3), M(Math.cos(ka) * .15, y, Math.sin(ka) * .15, 1, 1, 1, -ka, 0, .6 + rand() * .7), o.trunk); }
    return b.build();
  }
  const n = lod === 2 ? 6 : lod ? 14 : 34, det = lod ? 0 : 1;   // (more, overlapping pads: one full ragged mass, not pads on sticks)
  for (let k = 0; k < n; k++) {
    // a point in a ragged ovoid (wider low on a juniper, higher on a pinyon), pushed out toward its skin
    const a = k * 2.399 + rand() * .8, t = (k + rand()) / n, y = H * (o.low ?? .2) + t * H * (.95 - (o.low ?? .2));
    const env = Math.sin(Math.min(1, t * 1.15) * Math.PI) * (o.bulge ?? 1);
    const d = R * (.2 + .62 * env) * (.6 + rand() * .4);
    const sc = (lod === 2 ? 1.6 : lod ? 1.3 : 1) * R * (.26 + rand() * .14);
    b.add(lod === 2 ? blob(0) : lump(rand), M(Math.cos(a) * d, y, Math.sin(a) * d, sc * (1.1 + rand() * .35), sc * (.5 + rand() * .2), sc * (1 + rand() * .2), rand() * 6.28), o.colors[Math.floor(rand() * o.colors.length)], .3, rand);   // (flattened ragged pads)
  }
  return b.build();
}
const utahJuniper = (v, lod) => desertConifer(7101 + v, { H: 4.6 + v * 1.1, R: 2.3 + v * .3, stems: v === 1 ? 3 : 2, low: .08, bulge: 1.1, trunkR: .22, trunk: '#76604f', colors: ['#6b7d5c', '#758764', '#5f7253', '#7d8b66', '#66765a'] }, lod);
// (dead: silver, bark-shed limbs — a pinyon or juniper killed by drought and beetles)
const deadPJ = (v, lod) => desertConifer(7251 + v, { H: 4.4 + v * 2, R: 2 + v * .4, stems: v ? 1 : 2, trunkR: .2, trunk: v ? '#a39c90' : '#9a9286', dead: true }, lod);
// ponderosa pine (the Moquith plateau above ~1,900 m): a tall straight orange-brown trunk, the crown open and flat-topped
// in clumps from half its height up
const ponderosa = (v, lod) => desertConifer(7271 + v, { H: 16 + v * 5, R: 3.8 + v * .6, low: .5, bulge: .85, trunkR: .42, trunk: '#8a5636', colors: ['#4f6b37', '#5a763d', '#466131', '#61793f'] }, lod);
// curl-leaf mountain mahogany: a many-stemmed small tree, dark leathery clumps
const mahogany = (v, lod) => desertConifer(7291 + v, { H: 3.6 + v, R: 1.9, stems: 3, low: .25, bulge: 1, trunkR: .1, trunk: '#5d4d42', colors: ['#4f5a3c', '#566142', '#4a5537'] }, lod);
const pinyon = (v, lod) => desertConifer(7201 + v, { H: 6.5 + v * 1.4, R: 2.7 + v * .3, low: .22, bulge: .95, trunkR: .26, trunk: '#5f4c3e', colors: ['#4d6a3c', '#577440', '#466237', '#5e7a45', '#53703f'] }, lod);
function sageBrush(seed, R, tones, bloom = null) {
  // big sagebrush (grey-green, silvery) or rubber rabbitbrush (yellow-green, gold in bloom): a low mound of small
  // clumps on a few woody stems
  const rand = randomSequence(seed), b = new Builder();
  b.as(BARK);
  for (let k = 0; k < 4; k++) { const a = rand() * 6.28; b.add(cyl(.015, .035, R * .7, 3), M(0, 0, 0, 1, 1, 1, -a, 0, .5 + rand() * .5), '#6b5d4c'); }
  b.as(SHRUB);
  for (let k = 0; k < 9; k++) {
    const a = k * 2.399 + rand(), d = rand() * R * .6;
    b.add(blob(0), M(Math.cos(a) * d, R * (.42 + rand() * .3), Math.sin(a) * d, R * (.32 + rand() * .14), R * (.24 + rand() * .1), R * (.32 + rand() * .14)), tones[k % tones.length], .14, rand);
  }
  if (bloom) for (let k = 0; k < 7; k++) { const a = rand() * 6.28, d = rand() * R * .5; b.add(blob(0), M(Math.cos(a) * d, R * (.75 + rand() * .2), Math.sin(a) * d, R * .16, R * .1, R * .16), bloom, .1, rand); }
  return b.build();
}
// [out-west] the desert's own plants round Kanab (user, 26 Nov: "cacti, tumbleweeds, appropriate shrubbery", chose the
// regionally accurate set — no saguaro): plains prickly pear, a cholla, banana yucca and Utah yucca, a fishhook barrel,
// cliffrose, Mormon tea; and tumbleweeds (Russian thistle) fetched up against things
const _tmpC = new THREE.Color();
function pricklyPear(seed, R = .9) {
  // flat, round pads in a sprawling clump, each on the rim of the one below at its own tilt; red-purple fruit on the rims
  const rand = randomSequence(seed), b = new Builder();
  const pads = [];
  for (let k = 0; k < 6 + Math.floor(rand() * 4); k++) pads.push({ x: (rand() - .5) * R, y: .14, z: (rand() - .5) * R * .8, a: rand() * 6.28, t: (rand() - .5) * .8 });
  for (let k = 0; k < 7; k++) { const p = pads[Math.floor(rand() * pads.length)]; pads.push({ x: p.x + (rand() - .5) * .2, y: p.y + .2 + rand() * .06, z: p.z + (rand() - .5) * .2, a: p.a + (rand() - .5) * 1.2, t: (rand() - .5) * .9 }); }
  for (const p of pads) {
    b.add(blob(1), M(p.x, p.y, p.z, .14, .17, .035, p.a, p.t, (rand() - .5) * .3), ['#6f8a4a', '#7a9152', '#64804a', '#8a9658'][Math.floor(rand() * 4)], .08, rand);
    if (rand() < .35) b.add(blob(0), M(p.x + Math.cos(p.a) * .1, p.y + .16, p.z + Math.sin(p.a) * .1, .03, .04, .03), '#8a2a48');
  }
  return b.build();
}
function cholla(seed, H = 1.4) {
  // a little tree of jointed, spiny stems — pale straw-green in the low sun (the spines catch it), dark wood below
  const rand = randomSequence(seed), b = new Builder();
  b.as(BARK).add(cyl(.05, .07, H * .2, 5), M(), '#5d4f3e'); b.as(0);
  const grow = (x, y, z, dir, len, depth) => {
    const ex = x + dir.x * len, ey = y + dir.y * len, ez = z + dir.z * len;
    const n = 3;
    for (let k = 0; k < n; k++) { const t0 = k / n, t1 = (k + 1) / n; b.add(blob(0), M(x + (ex - x) * (t0 + t1) / 2, y + (ey - y) * (t0 + t1) / 2, z + (ez - z) * (t0 + t1) / 2, .065, len / n * .6, .065, 0, Math.atan2(Math.hypot(dir.x, dir.z), dir.y) * Math.sign(dir.x || 1), 0), ['#a8a874', '#b4b07a', '#9c9c6a'][k % 3], .12, rand); }
    if (depth < 2) for (let j = 0; j < 2 + Math.floor(rand() * 2); j++) { const a = rand() * 6.28, t = .6 + rand() * .6, d = new THREE.Vector3(Math.cos(a) * Math.sin(t), Math.cos(t), Math.sin(a) * Math.sin(t)); grow(ex, ey, ez, d, len * (.75 + rand() * .2), depth + 1); }
  };
  grow(0, H * .2, 0, new THREE.Vector3(0, 1, 0), H * .3, 0);
  return b.build();
}
function yucca(seed, R = .6, stalk = false) {
  // a rosette of stiff, narrow, pointed leaves fanning out from the ground, blue-green, curling threads at the edges;
  // in fall a dry flower stalk standing out of it, its pods split open
  const rand = randomSequence(seed), b = new Builder();
  const n = 26 + Math.floor(rand() * 10);
  for (let k = 0; k < n; k++) {
    const a = k * 2.39996 + rand() * .4, up = .25 + Math.pow(rand(), .7) * 1.2, len = R * (.7 + rand() * .45);
    b.add(cone(.04, len, 3), M(0, .05, 0, 1, 1, 1, -a, 0, Math.PI / 2 - up), ['#7a8a6a', '#86956f', '#6e7f60', '#93986c'][k % 4], .1, rand);
  }
  if (stalk) {
    b.as(BARK).add(cyl(.015, .025, R * 2.4, 4), M(0, .2, 0, 1, 1, 1, 0, 0, (rand() - .5) * .15), '#8a7458'); b.as(0);
    for (let k = 0; k < 8; k++) b.add(blob(0), M((rand() - .5) * .1, .2 + R * (1.6 + k * .1), (rand() - .5) * .1, .035, .06, .035), '#9a8462');
  }
  return b.build();
}
function barrel(seed, h = .45) {
  // a fishhook barrel: a squat ribbed column, its spines a reddish haze, a ring of yellow fruit on top
  const rand = randomSequence(seed), b = new Builder();
  for (let k = 0; k < 12; k++) { const a = k / 12 * 6.283; b.add(blob(1), M(Math.cos(a) * .1, h * .5, Math.sin(a) * .1, .06, h * .5, .06), k % 2 ? '#5f7a46' : '#a0705a', .05, rand); }
  b.add(blob(1), M(0, h * .5, 0, .14, h * .5, .14), '#5a7444', .05, rand);
  for (let k = 0; k < 6; k++) { const a = k / 6 * 6.283; b.add(blob(0), M(Math.cos(a) * .07, h * .98, Math.sin(a) * .07, .025, .035, .025), '#d8b83a'); }
  return b.build();
}
function ephedra(seed, R = .6) {
  // Mormon tea: a broom of bare, jointed, yellow-green stems straight up out of the sand
  const rand = randomSequence(seed), b = new Builder();
  for (let k = 0; k < 40; k++) { const a = rand() * 6.28, d = rand() * R * .5, h = R * (.8 + rand() * .7); b.add(cyl(.008, .012, h, 3), M(Math.cos(a) * d, 0, Math.sin(a) * d, 1, 1, 1, -a, 0, (rand() - .5) * .5), ['#8f9a4e', '#a3a85a', '#7e8a48'][k % 3]); }
  return b.build();
}
function tumbleweed(seed, R = .45) {
  // Russian thistle, dead and dry: an open ball of fine tangled stems, straw to grey, a little flat where it's come to rest
  const rand = randomSequence(seed), b = new Builder();
  for (let k = 0; k < 70; k++) {
    const a = rand() * 6.28, e = Math.asin(rand() * 2 - 1), r0 = R * (.2 + rand() * .75);
    const p = new THREE.Vector3(Math.cos(a) * Math.cos(e) * r0, R * .85 + Math.sin(e) * r0 * .8, Math.sin(a) * Math.cos(e) * r0);
    b.add(cyl(.004, .007, R * (.35 + rand() * .45), 3), M(p.x, p.y, p.z, 1, 1, 1, rand() * 6.28, rand() * 3, rand() * 3), ['#b59a68', '#a68c5e', '#c2aa7a', '#8f7c5a'][k % 4]);
  }
  return b.build();
}
function redRock(seed, w, h) {
  // a sandstone boulder: a squarish red block, its top weathered paler
  const rand = randomSequence(seed), b = new Builder(); b.as(BARK);
  b.add(blob(1), M(0, h * .35, 0, w, h, w * (.7 + rand() * .3), rand() * 6), ['#a95736', '#b8673f', '#9a4c30'][Math.floor(rand() * 3)], 0, rand);
  b.add(blob(1), M(w * .05, h * .78, 0, w * .75, h * .22, w * .6, rand() * 6), '#cf9468', 0, rand);
  return b.build();
}

/** [leaf colour by limb] on while a kit with `limbColour` is being grown (grow reads it): the fall maps (CNY, SKAN, NYC). */
let LIMB_COLOUR = false;
/** [nyc-detail 5 Dec] on while a kit with `fallMute` is grown (NYC, early fall; the render grade amplifies saturation): every fall colour drawn
 *  toward gold and gentler — a red leaf goes burnt orange, an orange one amber — so no crown reads pure red. Off: the colours as authored. */
let FALL_MUTE = false;
const _mc = new THREE.Color(), _hsl = {};
function muteFall(hex) {
  if (!FALL_MUTE) return hex;
  _mc.set(hex).getHSL(_hsl);
  const h = _hsl.h < .16 ? _hsl.h + (.105 - _hsl.h) * .88 : _hsl.h;   // (reds and oranges, 0–58°, drawn toward 41° gold; the yellows stay)
  return '#' + _mc.setHSL(h, _hsl.s * (_hsl.h < .16 ? .58 : .8), Math.min(.6, _hsl.l * 1.04 + .02)).getHexString();
}

export function makeUpstateTrees({ fine = false, oldGrowth = false, park = false, bushes = false, desert = false, andes = false, italia = false, japan = false, aotearoa = false, norge = false, kaap = false, southern = false, maghreb = false, cordillera = false, austral = false, centralpark = false, regional = false, only = null, limbColour = false, shapes = true, summer = false, fallMute = false, shrubTurn = 1, trunks = null } = {}) {
  // [trunks v2, 20 Dec] trunks: 'v2' builds the kit with the shared trunk kit's trunks and limbs (trunks.js); null keeps the caller's
  if (trunks) return withTrunks(trunks, () => makeUpstateTrees({ fine, oldGrowth, park, bushes, desert, andes, italia, japan, aotearoa, norge, kaap, southern, maghreb, cordillera, austral, centralpark, regional, only, limbColour, shapes, summer, fallMute, shrubTurn }));
  LIMB_COLOUR = !!limbColour; FALL_MUTE = !!fallMute; FINE_LOOK = !!fine;
  try { return makeKit({ oldGrowth, park, bushes, desert, andes, italia, japan, aotearoa, norge, kaap, southern, maghreb, cordillera, austral, centralpark, regional, only, shapes, summer, shrubTurn }); } finally { LIMB_COLOUR = false; FALL_MUTE = false; FINE_LOOK = false; }
}

/** shapes: the main hardwoods in SHAPES forms (false: one each — phones, whose atlas memory is a quarter of a laptop's). */
function makeKit({ oldGrowth = false, park = false, bushes = false, desert = false, andes = false, italia = false, japan = false, aotearoa = false, norge = false, kaap = false, southern = false, maghreb = false, cordillera = false, austral = false, centralpark = false, regional = false, only = null, shapes: manyShapes = true, summer = false, shrubTurn = 1 } = {}) {
  // [plants phase 0, 27 Nov] `only`: the species a map actually plants (its tree mix, its snag). Every species and shrub
  // built is a row of the impostor atlas, whose memory is fixed, so a row nobody sees costs every tree that is seen
  // its sharpness: Out West built 85 rows and drew ~28 (the upstate hardwoods, conifers and understory never appear)
  const want = (name) => !only || only.has(name);
  stampStems();   // ([trunks v2] fields only trunks v2 reads)
  return withSmooth(true, () => {
    const species = {};
    for (const [name, o] of Object.entries(SPECIES)) {
      if (!want(name)) continue;
      const k = Object.keys(SPECIES).indexOf(name);
      const shapes = manyShapes && SHAPED.has(name) ? SHAPES : 1, variants = [];
      for (let sh = 0; sh < shapes; sh++) { const os = shapeOf(o, sh); o.turn.forEach((turn, v) => { const ov = varyForm(os, v, sh, k); variants.push([0, 1, 2].map((lod) => grow(4001 + k * 37 + v * 7 + sh * 1009, ov, lod, turn))); }); }
      species[name] = { h: o.H, r: o.R, variants, turn: o.turn, wet: !!o.droop, shapes, stages: o.turn.length };
    }
    // [trunks v2, 20 Dec] the character trees of the trunk kit (trunk-species.js): built when a scene names one, or for
    // every kit built with trunks v2 on — and always on trunks v2 themselves
    const v2on = trunksV2(), asked = (name) => (only ? only.has(name) : v2on);   // (read before the build below turns it on)
    withTrunks('v2', () => {
      Object.entries(TRUNK_GROWN).forEach(([name, o], k) => {
        if (!asked(name)) return;
        species[name] = { h: o.H, r: o.R, variants: o.turn.map((turn, v) => [0, 1, 2].map((lod) => grow(7101 + k * 61 + v * 19, varyForm(o, v, 0, k + 40), lod, turn))), turn: o.turn, stages: o.turn.length };
      });
      Object.entries(TRUNK_CONIFERS).forEach(([name, o], k) => {
        if (!asked(name)) return;
        species[name] = { h: o.h, r: o.r, variants: [0, 1].map((v) => [0, 1, 2].map((lod) => MOUNTAIN_BUILDERS.conifer(7301 + k * 31 + v, o.make(v), lod))), turn: [0, 0] };
      });
    });
    // the forest-grown forms: only where a map has old growth (each variant a row in the impostor atlas)
    if (oldGrowth) for (const [name, o] of Object.entries(FOREST_FORMS)) {
      const k = Object.keys(FOREST_FORMS).indexOf(name);
      species[name] = { h: o.H, r: o.R, variants: o.turn.map((turn, v) => [0, 1, 2].map((lod) => grow(4701 + k * 41 + v * 9, o, lod, turn))), turn: o.turn, forest: true };
    }
    if (park) for (const [name, o] of Object.entries(PARK_SPECIES)) {
      if (!want(name)) continue;   // ([osn-v3] a map planting a few of them: Osnabrück's town trees; NYC passes no `only`)
      const k = Object.keys(PARK_SPECIES).indexOf(name);
      species[name] = { h: o.H, r: o.R, variants: o.turn.map((turn, v) => [0, 1, 2].map((lod) => grow(4901 + k * 43 + v * 11, o, lod, turn))), turn: o.turn };
    }
    if (andes) {
      // [km18, 12 Dec] the Valle del Cauca's grown trees and its modelled forms
      for (const [name, o] of Object.entries(ANDES_SPECIES)) {
        if (!want(name)) continue;
        const k = Object.keys(ANDES_SPECIES).indexOf(name);
        species[name] = { h: o.H, r: o.R, variants: [0, 1].map((v) => [0, 1, 2].map((lod) => grow(5301 + k * 53 + v * 17, varyForm(o, v, 0, k), lod, 0))), turn: [0, 0] };
      }
      Object.assign(species, makeAndesForms(want));
    }
    if (italia) {
      for (const [name, o] of Object.entries(ITALIA_SPECIES)) {
        if (!want(name)) continue;
        const k = Object.keys(ITALIA_SPECIES).indexOf(name);
        species[name] = { h: o.H, r: o.R, variants: (FINE_LOOK ? [0, 1, 2, 3] : [0, 1]).map((v) => [0, 1, 2].map((lod) => grow(5501 + k * 53 + v * 17, FINE_LOOK ? varyForm(ageOf(o, v), v, 0, k) : varyForm(o, v, 0, k), lod, 0))), turn: FINE_LOOK ? [0, 0, 0, 0] : [0, 0] };
      }
      Object.assign(species, makeItaliaForms(want, FINE_LOOK));
    }
    if (japan) {
      for (const [name, o] of Object.entries(JAPAN_SPECIES)) {
        if (!want(name)) continue;
        const k = Object.keys(JAPAN_SPECIES).indexOf(name);
        species[name] = { h: o.H, r: o.R, variants: [0, 1].map((v) => [0, 1, 2].map((lod) => grow(5701 + k * 53 + v * 17, varyForm(o, v, 0, k), lod, 0))), turn: [0, 0] };
      }
      Object.assign(species, makeJapanForms(want));
    }
    if (aotearoa) {
      for (const [name, o] of Object.entries(AOTEAROA_SPECIES)) {
        if (!want(name)) continue;
        const k = Object.keys(AOTEAROA_SPECIES).indexOf(name);
        species[name] = { h: o.H, r: o.R, variants: [0, 1].map((v) => [0, 1, 2].map((lod) => grow(5901 + k * 53 + v * 17, varyForm(o, v, 0, k), lod, 0))), turn: [0, 0] };
      }
      Object.assign(species, makeAotearoaForms(want));
    }
    if (maghreb) Object.assign(species, makeMaghrebForms(want));
    if (cordillera) Object.assign(species, makeCordilleraForms(want));
    if (southern) Object.assign(species, makeSouthernForms(want));
    if (austral) Object.assign(species, makeAustralForms(want));
    // [central park, 19 Dec 2026] (owner: "peak fall") the park's trees at their height of colour, one stage each: the limbs high enough to ride under
    if (centralpark) for (const [name, [from, o]] of Object.entries(PEAK_SPECIES)) {
      if (!want(name)) continue;
      const k = Object.keys(PEAK_SPECIES).indexOf(name), q = { ...(PARK_SPECIES[from] || SPECIES[from]), ...o };
      species[name] = { h: q.H, r: q.R, variants: q.turn.map((turn, v) => [0, 1, 2].map((lod) => grow(6301 + k * 53 + v * 17, varyForm(q, v, 0, k), lod, turn))), turn: q.turn.map(() => 0) };
    }
    if (kaap) Object.assign(species, makeKaapForms(want));
    if (norge) {
      for (const [name, o] of Object.entries(NORGE_SPECIES)) {
        if (!want(name)) continue;
        const k = Object.keys(NORGE_SPECIES).indexOf(name);
        species[name] = { h: o.H, r: o.R, variants: [0, 1].map((v) => [0, 1, 2].map((lod) => grow(6101 + k * 53 + v * 17, varyForm(o, v, 0, k), lod, 0))), turn: [0, 0] };
      }
      Object.assign(species, makeNorgeForms(want));
    }
    if (regional) for (const [name, o] of Object.entries(REGION_SPECIES)) {   // [toolbox regions, 21 Dec]
      if (!want(name)) continue;
      const k = Object.keys(REGION_SPECIES).indexOf(name);
      species[name] = { h: o.H, r: o.R, variants: (FINE_LOOK ? [0, 1, 2, 3] : [0, 1]).map((v) => [0, 1, 2].map((lod) => grow(6501 + k * 53 + v * 17, FINE_LOOK ? varyForm(ageOf(o, v), v, 0, k) : varyForm(o, v, 0, k), lod, 0))), turn: FINE_LOOK ? [0, 0, 0, 0] : [0, 0] };
    }
    if (desert) {
      for (const [name, o] of Object.entries(DESERT_SPECIES)) {
        if (!want(name)) continue;
        const k = Object.keys(DESERT_SPECIES).indexOf(name);
        species[name] = { h: o.H, r: o.R, variants: o.turn.map((turn, v) => [0, 1, 2].map((lod) => grow(5101 + k * 47 + v * 13, o, lod, turn))), turn: o.turn };
      }
      if (want('juniper')) species.juniper = { h: 5.5, r: 2.5, variants: [0, 1].map((v) => [0, 1, 2].map((lod) => utahJuniper(v, lod))), turn: [0, 0] };
      if (want('pinyon')) species.pinyon = { h: 7.5, r: 3, variants: [0, 1].map((v) => [0, 1, 2].map((lod) => pinyon(v, lod))), turn: [0, 0] };
      if (want('deadpj')) species.deadpj = { h: 5, r: 2.2, variants: [0, 1].map((v) => [0, 1, 2].map((lod) => deadPJ(v, lod))), turn: [0, 0] };
      if (want('ponderosa')) species.ponderosa = { h: 20, r: 4.2, variants: [0, 1].map((v) => [0, 1, 2].map((lod) => ponderosa(v, lod))), turn: [0, 0] };
      if (want('mahogany')) species.mahogany = { h: 4, r: 1.9, variants: [0].map((v) => [0, 1, 2].map((lod) => mahogany(v, lod))), turn: [0] };
      // (Lombardy poplar: the town's windbreaks and motel rows — a narrow column, gold in fall)
      if (want('poplar')) species.poplar = { h: 16, r: 1.7, variants: [0, 1].map((v) => [0, 1, 2].map((lod) => MOUNTAIN_BUILDERS.conifer(7281 + v, { H: 14 + v * 3, R: 1.6, colors: v ? ['#c9a838', '#d4b445', '#b8983a'] : ['#a9a43c', '#b8ad45', '#9a9838'], trunk: '#5b5048',
        trunkBase: .25, droop: 0, jag: .35, seg: 6, layers: 9, crown: .06, top: 'leader', under: 2 }, lod))), turn: [0, 0] };
    }
    if (want('whitepine')) species.whitepine = { h: 29, r: 7, variants: [0, 1].map((v) => [0, 1, 2].map((lod) => whitePine(v, lod))), turn: [0, 0] };
    if (want('hemlock')) species.hemlock = { h: 22, r: 4.2, variants: [0, 1].map((v) => [0, 1, 2].map((lod) => hemlock(v, lod))), turn: [0, 0] };
    if (want('spruce')) species.spruce = { h: 20, r: 3.6, variants: [0, 1].map((v) => [0, 1, 2].map((lod) => spruce(v, lod))), turn: [0, 0] };
    // yard evergreens: Colorado blue spruce (a blue-grey cone) and arborvitae (a narrow dark-green column)
    if (want('bluespruce')) species.bluespruce = { h: 10, r: 2.8, variants: [0, 1].map((v) => [0, 1, 2].map((lod) => MOUNTAIN_BUILDERS.conifer(5401 + v, { H: 9 + v * 2, R: 2.8, colors: ['#62818a', '#6d8d94', '#57747c'], trunk: '#4d3b2e',
      trunkBase: .22, droop: .25, jag: .25, seg: 7, layers: 9, crown: .02, top: 'leader', under: 3 }, lod))), turn: [0, 0] };
    if (want('arborvitae')) species.arborvitae = { h: 6, r: 1.1, variants: [0, 1].map((v) => [0, 1, 2].map((lod) => MOUNTAIN_BUILDERS.conifer(5501 + v, { H: 5.5 + v, R: 1.1, colors: ['#3f5f33', '#4a6b3a', '#36552e'], trunk: '#4d3b2e',
      trunkBase: .1, droop: .05, jag: .15, seg: 6, layers: 8, crown: .3, top: 'leader', under: 2 }, lod))), turn: [0, 0] };
    // every species' near and mid tiers as { wood, leaves } (leaves: the leaf-cluster cards, null for the conifers)
    for (const s of Object.values(species)) for (const t of s.variants) for (const k of [0, 1]) if (t[k].isBufferGeometry) t[k] = { wood: t[k], leaves: null };
    // (a desert map plants none of the upstate understory: its own is added below)
    const understory = desert && only ? {} : {
      // the shrubs grown as the trees are (user, 23 Nov: "confirm shrubs are included in the new tree generating"): several
      // thin stems from the ground, short twiggy branching, leaf-cluster cards — not the old solid blobs
      // ([alp trees] `summer`: the shrubs all green — a midsummer map swapping its pack's shrubs onto these)
      // ([10 Dec audit] `shrubTurn`: the share of the early-fall turn a map's shrubs show — Long Valley's late summer, .2:
      //  summer greens, a few early-turning leaves; its sumacs mostly green with a red or orange top)
      dogwood: grow(6101, SHRUBS.dogwood, 0, summer ? 0 : .55 * shrubTurn),
      viburnum: grow(6171, SHRUBS.viburnum, 0, summer ? 0 : .7 * shrubTurn), spicebush: grow(6181, SHRUBS.spicebush, 0, summer ? 0 : .8 * shrubTurn), hazel: grow(6191, SHRUBS.hazel, 0, summer ? 0 : .5 * shrubTurn),
      // (an eastern red cedar: a young dark column of the old fields and fence lines, bronzed a little in fall)
      redcedar: MOUNTAIN_BUILDERS.conifer(6195, { H: 4.6, R: 1.05, colors: ['#3a5230', '#45603a', '#4c5a32'], trunk: '#5a3e2e', trunkBase: .12, droop: .05, jag: .3, seg: 6, layers: 8, crown: .25, top: 'leader', under: 2 }, 0),          // red-osier dogwood / honeysuckle: red stems, wine-red turning
      buckthorn: grow(6111, SHRUBS.buckthorn, 0, summer ? 0 : .15 * shrubTurn),      // buckthorn / honeysuckle thicket: stays green late
      goldenrod: MOUNTAIN_BUILDERS.spikes ? MOUNTAIN_BUILDERS.spikes(6121, 9, .9, '#6f8650', '#e2b931', '#d9a92c', .35) : shrubClump(6121, ['#d9b334'], 3, .6, .9),
      sumac: sumac(6131, .25 * shrubTurn - .8 * (1 - shrubTurn), shrubTurn < 1), sumac2: sumac(6132, -.8 * (1 - shrubTurn), shrubTurn < 1), sumac3: sumac(6133, -.25 * shrubTurn - .8 * (1 - shrubTurn), shrubTurn < 1),
      fern: fern(6141), fern2: fern(6142),
      rock: rock(6161, .55, .4), rock2: rock(6162, .9, .55),
      sapling: grow(6151, { ...SPECIES.sugarmaple, H: 5, R: 1.6, trunkR: .07, fluff: .6 }, 0, .3 * shrubTurn),
      saplingPine: whitePine(0, 1).scale(.24, .2, .24),
      log: MOUNTAIN_BUILDERS.log(0), stump: MOUNTAIN_BUILDERS.stump(0), stump2: MOUNTAIN_BUILDERS.stump(1),
    };
    if (oldGrowth) Object.assign(understory, {
      herb: herb(6231), seedling: grow(6241, { ...SPECIES.sugarmaple, H: 1.4, R: .5, trunkR: .02 }, 1, .2),
      beechSapling: grow(6251, { ...FOREST_FORMS.beechF, H: 4.5, R: 1.5, trunkR: .06, fork: .3, fluff: .6 }, 0, .1),
    });
    if (desert) Object.assign(understory, {
      // [shrub style, 27 Nov] the small shrubs as picture cards (shrubCards), the woody ones faceted (facetedShrub)
      sage: shrubCards(7301, 'sage', .75, 1.1, ['#8d8f78', '#9a9b82', '#83866f']), sage2: shrubCards(7302, 'sage', 1.05, 1.4, ['#918f76', '#a3a184', '#888a70']),
      rabbitbrush: shrubCards(7311, 'broom', .7, 1.2, ['#8a9a5a', '#95a060'], '#e0b830'),
      cliffrose: facetedShrub(7331, 1.3, 2.2, ['#6f7a56', '#7c8660', '#66704f'], '#e8dcc0'),
      pricklyPear: pricklyPear(7341), pricklyPear2: pricklyPear(7342, 1.3), cholla: cholla(7351), yucca: yucca(7361), yuccaStalk: yucca(7362, .65, true),
      barrel: barrel(7371), ephedra: ephedra(7381), tumbleweed: tumbleweed(7391), tumbleweed2: tumbleweed(7392, .6),
      // [plants phase 2] the shrubs the plan found missing (claude/desert-plant-life-plan.md): broom snakeweed (small
      // round mounds, gold in fall bloom — every roadside and grazed flat), four-wing saltbush (pale grey, tan seed
      // wings), blackbrush (dark grey, low), sand sagebrush (silvery, feathery: the dunes' own), antelope bitterbrush
      // and green manzanita (the upper benches); one shape each, their kin by the instance colour (phase 1)
      snakeweed: shrubCards(7401, 'broom', .38, .55, ['#7f8a52', '#8a9358'], '#d6b22c'), snakeweed2: shrubCards(7402, 'broom', .3, .42, ['#858d55', '#7c874e'], '#cfa92a'),
      saltbush: shrubCards(7411, 'twig', .85, 1.2, ['#9c9f89', '#a7aa93', '#92967f']),
      blackbrush: shrubCards(7421, 'twig', .55, .7, ['#4f5149', '#5a5b51', '#46483f']),
      sandsage: shrubCards(7431, 'sage', .9, 1, ['#a3a892', '#aeb39c', '#989e87']),
      bitterbrush: shrubCards(7441, 'twig', 1.05, 1.5, ['#5e6a47', '#69754f', '#55613f']),
      manzanita: facetedShrub(7451, .95, 1.4, ['#55704a', '#607a52', '#4d6743']),
      redrock: redRock(7321, .7, .5), redrock2: redRock(7322, 1.4, .9),
    });
    if (bushes) for (const [name, o] of Object.entries(PARK_BUSHES)) understory[name] = angledBush(o.seed, FALL_MUTE ? { ...o, tones: o.tones.map(muteFall) } : o);   // ([nyc-detail] the burgundy bush mutes with the crowns)
    // the old growth's fallen trunks: 3D models drawn by old-growth.js (not cards, so not in the engine's atlas)
    const logs = oldGrowth ? { bigLog: bigLog(6201, { L: 16, r: .52 }), nurseLog: bigLog(6211, { L: 13, r: .6, nurse: true }), tipup: bigLog(6221, { L: 17, r: .5, tipup: true }), log: MOUNTAIN_BUILDERS.log(1) } : {};
    return { species, understory, logs };
  });
}

/**
 * The leaf-cluster texture: four clusters (one per quarter), each a spray of small pointed leaves in light greys
 * (vertex colour tints them by species and season), a little darker toward the middle, on transparent ground.
 */
export function makeLeafTexture(size = 512, fine = false) {
  // [vegetation] painterly clusters (fidelity plan, step 6): fewer, larger leaves that merge into one soft mass, lit
  // from above (a light top, a shaded underside) with little leaf-to-leaf contrast and no midribs — the old 130 small
  // leaves a quadrant, each its own shade with a dark rib, read as single-pixel noise once photographed into the
  // impostor atlas and seen from the road
  // (two squares tall since 27 Nov: the leaf clusters below, the desert shrubs' pictures above — leaf-cards.js LEAF_V)
  const cv = document.createElement('canvas'); cv.width = size; cv.height = size * 2;
  const g = cv.getContext('2d'), rand = randomSequence(777), h = size / 2;
  // [tree pilot, 20 Dec 2026] fine: each cluster a handful of twigs, the leaves half as large and set along them, the twigs at the rim running out past the mass — a crown's
  // edge is leaves against the sky, not a scalloped cloud. Shade by the twig (its place in the mass), only a little by the leaf: no pixel noise far off (the fault of the 130 loose leaves before)
  if (fine) for (let q = 0; q < 4; q++) {
    const cx = (q % 2) * h + h / 2, cy = size + Math.floor(q / 2) * h + h / 2; g.save(); g.beginPath(); g.rect(cx - h / 2 + 2, cy - h / 2 + 2, h - 4, h - 4); g.clip();
    const leaf = (x, y, a, L, v, w) => { g.save(); g.translate(x, y); g.rotate(a); const c = Math.round(255 * Math.min(1, v)); g.fillStyle = `rgb(${c},${c},${c})`; g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(L * .45, -L * w, L, 0); g.quadraticCurveTo(L * .45, L * w, 0, 0); g.fill(); g.restore(); };
    const twigs = []; for (let k = 0; k < 34; k++) { const back = k < 13, r = Math.pow(rand(), .6) * h * (back ? .2 : .27), a = k * 2.39996 + rand() * .8; twigs.push({ x: cx + Math.cos(a) * r, y: cy + Math.sin(a) * r * .9, a: a + (rand() - .5) * .9, len: h * (.15 + rand() * .1), back, lit: rand() }); }
    twigs.sort((p, o2) => (o2.back - p.back) || p.y - o2.y);
    for (const t of twigs) { const up = 1 - (t.y - cy + h / 2) / h, v0 = t.back ? .46 + .14 * t.lit : (.72 + .34 * up) * (.8 + .34 * t.lit), n = 9; for (let i = 0; i <= n; i++) { const f = i / n, x = t.x + Math.cos(t.a) * t.len * f, y = t.y + Math.sin(t.a) * t.len * f, L = h * (.083 - .02 * f) * (.85 + rand() * .3); for (const sd of i === n ? [0] : [-1, 1]) leaf(x, y, t.a + sd * (.95 - .3 * f) + (rand() - .5) * .4, L, v0 * (.95 + .08 * rand()), .34); } }
    g.restore();
  }
  else for (let q = 0; q < 4; q++) {
    const ox = (q % 2) * h, oy = size + Math.floor(q / 2) * h;
    // [tree-look 30 Nov] fix 2 — a cluster with depth (the near crowns read as flat cut-outs, one tone to the edge): a
    // back layer of leaves in shade first, a little wider and lower, so the lit leaves in front lie over darker ones and
    // the cluster's edge breaks up into leaves at two depths
    for (let k = 0; k < 34; k++) {
      // ([crown outline, 30 Nov] inside the front leaves' reach (.42 → .32) and lighter (.5 → .74): wider and darker,
      //  the back leaves peeked out round every cluster as a dark rim — an outline on the crowns)
      const r = Math.pow(rand(), .55) * h * .32, a = rand() * 6.28, x = ox + h / 2 + Math.cos(a) * r, y = oy + h / 2 + Math.sin(a) * r * .9 + h * .03;
      const v = Math.round(255 * (.74 + .1 * rand())), L = h * (.12 + rand() * .06), W = L * (.55 + rand() * .2);
      g.save(); g.translate(x, y); g.rotate(a + (rand() - .5) * 1.2); g.fillStyle = `rgb(${v},${v},${v})`;
      g.beginPath(); g.moveTo(-L * .5, 0); g.quadraticCurveTo(0, -W, L * .5, 0); g.quadraticCurveTo(0, W, -L * .5, 0); g.fill(); g.restore();
    }
    const leaves = [];
    for (let k = 0; k < 52; k++) {   // ([tree-look] 62 → 52: the back layer shows between them)
      const r = Math.pow(rand(), .6) * h * .38, a = rand() * 6.28, x = ox + h / 2 + Math.cos(a) * r, y = oy + h / 2 + Math.sin(a) * r;
      leaves.push({ x, y, r, a, L: h * (.13 + rand() * .06), w: .55 + rand() * .2, rot: a + (rand() - .5) * 1.2, n: rand() });
    }
    leaves.sort((p, q2) => p.y - q2.y);   // (drawn top to bottom: the lit upper leaves overlap the shaded lower ones' tips)
    for (const l of leaves) {
      const up = 1 - (l.y - oy) / h;                               // 1 at the cluster's top, 0 at its foot
      const v = Math.round(255 * (.8 + .2 * up) * (.94 + .06 * l.n) * (.9 + .1 * (1 - l.r / (h * .4))));
      g.save(); g.translate(l.x, l.y); g.rotate(l.rot);
      g.fillStyle = `rgb(${v},${v},${v})`;
      const L = l.L, W = L * l.w;
      g.beginPath(); g.moveTo(-L * .5, 0); g.quadraticCurveTo(0, -W, L * .5, 0); g.quadraticCurveTo(0, W, -L * .5, 0); g.fill();
      g.restore();
    }
  }
  drawShrubCells(g, size, randomSequence(911));
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  return t;
}

/**
 * [shrub style, 27 Nov — user: the desert shrubs were "circular balls, not consistent with the desired style"; chose
 * pictures for the small shrubs] The upper half of the leaf texture: four shrub pictures, each a cell h × h with the
 * plant's foot on the cell's bottom edge, drawn light and neutral so a card's vertex colour gives the species:
 *   sage  (SHRUB_CELL.sage)  big and sand sagebrush: a broad, ragged mound of short silvery sprigs on crooked stems
 *   broom (.broom)           snakeweed and rabbitbrush: a fan of fine upright stems
 *   tips  (.tips)            their flower heads alone (a second card in the bloom's colour, over the broom)
 *   twig  (.twig)            saltbush, blackbrush, bitterbrush: a dense twiggy clump of small leaves
 * Canvas y is down; the texture is flipped, so the top half of the canvas is the top half of v.
 */
function drawShrubCells(g, size, rand) {
  const h = size / 2, cell = (u0, v0) => [u0 * size, (1.5 - v0) * size];   // (SHRUB_CELL [u0, v0] → the cell's canvas corner)
  const grey = (v) => `rgb(${v},${v},${Math.round(v * .97)})`;
  const sprig = (x, y, len, a, w, v) => {   // a short tapered sprig from (x, y) at angle a (0: straight up)
    const tx = x + Math.sin(a) * len, ty = y - Math.cos(a) * len, nx = Math.cos(a) * w, ny = Math.sin(a) * w;
    g.fillStyle = grey(v); g.beginPath(); g.moveTo(x - nx, y - ny); g.lineTo(tx, ty); g.lineTo(x + nx, y + ny); g.closePath(); g.fill();
  };
  // sage: crooked stems, then ~900 sprigs whose tips fill a broad, flat-topped, ragged dome (darker low and inside)
  { const [ox, oy] = cell(0, 1.5), cx = ox + h / 2, foot = oy + h - 2;
    g.strokeStyle = 'rgb(118,104,90)';
    for (let k = 0; k < 7; k++) { const x = cx + (rand() - .5) * h * .3; g.lineWidth = 2 + rand() * 2; g.beginPath(); g.moveTo(x, foot); g.quadraticCurveTo(x + (rand() - .5) * h * .3, foot - h * .2, x + (rand() - .5) * h * .55, foot - h * (.3 + rand() * .2)); g.stroke(); }
    for (let k = 0; k < 900; k++) {
      const t = rand(), ax = (rand() * 2 - 1), dome = Math.sqrt(Math.max(0, 1 - ax * ax)) * (.85 + rand() * .3);
      const x = cx + ax * h * .46, y = foot - (h * .12 + dome * h * .62) * Math.pow(t, .5);
      const v = Math.round(150 + 95 * Math.pow(t, .7) * (.8 + .2 * rand()));
      sprig(x, y, h * (.03 + rand() * .05), (rand() - .5) * 1.4 + ax * .5, 1 + rand() * 1.4, v);
    } }
  // broom: ~140 fine stems fanning from a narrow foot, a little curved, lighter up top
  { const [ox, oy] = cell(.5, 1.5), cx = ox + h / 2, foot = oy + h - 2;
    for (let k = 0; k < 140; k++) {
      const spread = (rand() - .5) * 2, top = foot - h * (.55 + rand() * .35), tx = cx + spread * h * .4;
      g.strokeStyle = grey(Math.round(165 + rand() * 70)); g.lineWidth = .8 + rand() * 1.1;
      g.beginPath(); g.moveTo(cx + spread * h * .06, foot); g.quadraticCurveTo(cx + spread * h * .12, (foot + top) / 2, tx, top); g.stroke();
      if (rand() < .6) sprig(tx, top + h * .05, h * .05, spread * .6, 1.2, 225);
    } }
  // tips: the flower heads alone, in the broom's top third — small round clusters in a ragged band
  { const [ox, oy] = cell(0, 1), cx = ox + h / 2, foot = oy + h - 2;
    for (let k = 0; k < 420; k++) {
      const spread = (rand() - .5) * 2, y = foot - h * (.55 + rand() * .38), x = cx + spread * h * .42 * (.6 + .4 * (foot - y) / h);
      g.fillStyle = grey(Math.round(200 + rand() * 55)); g.beginPath(); g.arc(x, y, 1.4 + rand() * 2.2, 0, Math.PI * 2); g.fill();
    } }
  // twig: zigzag twigs to a dense, irregular, wider-than-tall clump of small leaves
  { const [ox, oy] = cell(.5, 1), cx = ox + h / 2, foot = oy + h - 2;
    g.strokeStyle = 'rgb(110,98,86)';
    for (let k = 0; k < 18; k++) { let x = cx + (rand() - .5) * h * .2, y = foot; g.lineWidth = 1.2 + rand(); g.beginPath(); g.moveTo(x, y); for (let j = 0; j < 4; j++) { x += (rand() - .5) * h * .22; y -= h * (.08 + rand() * .07); g.lineTo(x, y); } g.stroke(); }
    for (let k = 0; k < 700; k++) {
      const ax = rand() * 2 - 1, up = rand(), dome = Math.sqrt(Math.max(0, 1 - ax * ax));
      const x = cx + ax * h * .45 + (rand() - .5) * 8, y = foot - h * (.06 + dome * .56 * Math.pow(up, .6)) + (rand() - .5) * 8;
      const v = Math.round(140 + 105 * up * (.75 + .25 * rand()));
      g.fillStyle = grey(v); g.beginPath(); g.ellipse(x, y, 2.4 + rand() * 2.4, 1.3 + rand() * 1.3, rand() * Math.PI, 0, Math.PI * 2); g.fill();
    } }
}

/**
 * [shrub style] A small desert shrub as picture cards (the leaf material's camera-facing clumps: leaf-cards.js) — a
 * main card, two smaller ones beside and behind it a shade darker (depth), and for a bloomer a card of its flower heads
 * in the bloom's colour — on a few woody stems. cell: a SHRUB_CELL name; R its half-width, H its height (m).
 */
function shrubCards(seed, cell, R, H, tones, bloom = null) {
  const rand = randomSequence(seed), C = cardArrays(), n = new THREE.Vector3(), p = new THREE.Vector3(), [u0, v0] = SHRUB_CELL[cell];
  const col = (hex, k) => new THREE.Color(hex).multiplyScalar(k);   // (THREE.Color takes sRGB hex to linear itself)
  const card = (x, z, w, hgt, hex, k, cu = u0, cv = v0) => { p.set(x, hgt, z); n.set(x / R, .6, z / R).normalize(); pushCard(C, p, w, hgt, (rand() - .5) * .12, true, n, cu, cv, col(hex, k)); };
  for (let q = 0; q < 2; q++) { const a = rand() * 6.283 + q * 3.14, d = R * (.35 + rand() * .2); card(Math.cos(a) * d, Math.sin(a) * d, R * (.7 + rand() * .15), H * (.38 + rand() * .08), tones[(q + 1) % tones.length], .82); }
  card(0, 0, R, H * .5, tones[0], 1);
  if (bloom) { const [bu, bv] = SHRUB_CELL.tips; card(0, .01, R * 1.02, H * .52, bloom, 1, bu, bv); }
  const wood = new Builder(); wood.as(BARK);
  for (let k = 0; k < 3; k++) { const a = rand() * 6.28; wood.add(cyl(.012, .03, H * .45, 3), M(0, 0, 0, 1, 1, 1, -a, 0, .35 + rand() * .4), '#6b5d4c'); }
  return { wood: wood.build(), leaves: cardGeometry(C) };
}

/** [shrub style] A woody shrub, faceted (house style: flat-shaded, each facet its own shade): a few flattened, ragged
 *  lumps — not round balls — over short crooked stems. Cliffrose, manzanita. */
function facetedShrub(seed, R, H, tones, bloom = null) {
  return withSmooth(false, () => {
    const rand = randomSequence(seed), b = new Builder();
    b.as(BARK);
    for (let k = 0; k < 5; k++) { const a = rand() * 6.28; b.add(cyl(.02, .05, H * .55, 3), M(0, 0, 0, 1, 1, 1, -a, 0, .4 + rand() * .45), '#5e4c3e'); }
    b.as(SHRUB);
    const n = 5 + Math.floor(rand() * 3);
    for (let k = 0; k < n; k++) {
      const a = k * 2.399 + rand(), d = R * (.15 + rand() * .45), s = R * (.38 + rand() * .2);
      b.add(lump(rand), M(Math.cos(a) * d, H * (.35 + rand() * .35), Math.sin(a) * d, s * (1 + rand() * .3), s * (.5 + rand() * .2), s, rand() * 6.28), tones[k % tones.length], .3, rand);
    }
    if (bloom) for (let k = 0; k < 4; k++) { const a = rand() * 6.28, d = rand() * R * .5; b.add(lump(rand), M(Math.cos(a) * d, H * (.85 + rand() * .1), Math.sin(a) * d, R * .2, R * .07, R * .2, rand() * 6.28), bloom, .15, rand); }
    return b.build();
  });
}
/** A ragged low-poly lump: an icosahedron (20 faces) with each corner pushed in or out — a facet mass, not a ball. */
function lump(rand) {
  const g = new THREE.IcosahedronGeometry(1, 0), p = g.attributes.position, seen = new Map();
  for (let i = 0; i < p.count; i++) {
    const key = `${p.getX(i).toFixed(3)},${p.getY(i).toFixed(3)},${p.getZ(i).toFixed(3)}`;   // (a shared corner moves once: no cracks)
    if (!seen.has(key)) seen.set(key, .72 + rand() * .5);
    const k = seen.get(key); p.setXYZ(i, p.getX(i) * k, p.getY(i) * k, p.getZ(i) * k);
  }
  return g;
}

/** The early-fall pick among a species' variants (green / turning / turned): about a quarter of the trees in colour. */
export function fallVariant(sp, r, peak = false) {
  const n = sp.stages ?? sp.variants.length;
  if (peak) return n === 2 ? (r < .2 ? 0 : 1) : r < .12 ? 0 : r < .42 ? 1 : 2;   // (peak foliage — NYC: most of the canopy turned)
  if (n === 2) return r < .5 ? 0 : 1;
  return r < .66 ? 0 : r < .86 ? 1 : 2;
}

/** [tester feedback 29 Nov] A species' variant for a fall stage (fallVariant, or 0) and one of its shapes (r: 0–1). */
export function pickVariant(sp, stage, r) {
  const shapes = sp.shapes || 1, stages = sp.stages ?? sp.variants.length;
  return Math.min(sp.variants.length - 1, Math.floor(r * shapes) * stages + stage);
}
