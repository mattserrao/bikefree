// Osnabrück detail pass 4: small kit-built props shared by the Hauptbahnhof, Schlossgarten and Schoeller-east heroes
// (extras-station.js, extras-garden.js, extras-works.js): people, bikes, racks, benches, bins, bollards, railings, cars.
// Everything goes into one MeshBuilder (the heroes' shared 'Landmarks' mesh: no draw calls of its own). Conventions:
// box(x, yBottom, z, across, height, along, yaw): local z (along) points the way (sin yaw, cos yaw).
import * as THREE from '../../../../../vendor/three.js';
import { hash } from '../../core/mesh-builder.js';

export const col = (S, c) => { S.color(new THREE.Color(c)); };
export const TAU = Math.PI * 2;
export const dirOf = (yaw) => ({ x: Math.sin(yaw), z: Math.cos(yaw) });
const SKIN = ['#d9a984', '#c58f6a', '#e6bf9a', '#8d5e3f', '#f0cfae'];
const SHIRT = ['#8b3a3a', '#37526b', '#c9a44c', '#4d6b4a', '#e8e1d2', '#7a5a8a', '#c76f3a', '#3f6f78'];
const TROUSER = ['#2f3a4a', '#4a4036', '#5f6b78', '#262626', '#6a5a46'];

/** A person: pose 'stand' | 'sit' (on an edge, legs hanging, facing yaw) | 'lie' (on the back, head toward yaw's direction). y: the surface. */
export function person(S, x, y, z, yaw, pose, seed) {
  const sk = SKIN[Math.floor(hash(seed * 3.1) * SKIN.length)], sh = SHIRT[Math.floor(hash(seed * 5.7) * SHIRT.length)], tr = TROUSER[Math.floor(hash(seed * 9.3) * TROUSER.length)];
  const f = dirOf(yaw), a = { x: Math.cos(yaw), z: -Math.sin(yaw) };
  const at = (u, v) => ({ x: x + a.x * u + f.x * v, z: z + a.z * u + f.z * v });
  if (pose === 'stand') {
    col(S, tr); for (const o of [-.09, .09]) { const p = at(o, 0); S.box(p.x, y, p.z, .13, .82, .15, yaw); }
    col(S, sh); const t = at(0, 0); S.box(t.x, y + .8, t.z, .4, .58, .22, yaw);
    col(S, sk); S.cylinder(t.x, y + 1.4, t.z, .1, .22, 6);
  } else if (pose === 'sit') {
    col(S, tr); for (const o of [-.1, .1]) { const p = at(o, .22); S.box(p.x, y + .02, p.z, .14, .15, .46, yaw); const c = at(o, .43); S.box(c.x, y - .42, c.z, .12, .46, .13, yaw); }
    col(S, sh); const t = at(0, 0); S.box(t.x, y + .15, t.z, .4, .56, .22, yaw);
    col(S, sk); S.cylinder(t.x, y + .73, t.z, .1, .22, 6);
  } else {   // lie: head toward +f, on the back
    col(S, tr); for (const o of [-.1, .1]) { const p = at(o, -.55); S.box(p.x, y, p.z, .15, .13, .8, yaw); }
    col(S, sh); const t = at(0, .05); S.box(t.x, y, t.z, .42, .17, .55, yaw);
    col(S, sk); const h = at(0, .42); S.box(h.x, y, h.z, .2, .2, .22, yaw);
  }
}

/** A bicycle standing with its length along yaw: two wheels, frame, bars, saddle. */
export function bike(S, x, y, z, yaw, c = '#3a4a5a') {
  const f = dirOf(yaw);
  col(S, '#1d1d1f'); for (const o of [-.52, .52]) S.box(x + f.x * o, y, z + f.z * o, .045, .66, .66, yaw + Math.PI / 2 * 0);
  col(S, c);
  S.beam(new THREE.Vector3(x - f.x * .5, y + .32, z - f.z * .5), new THREE.Vector3(x + f.x * .1, y + .6, z + f.z * .1), .045, .045);
  S.beam(new THREE.Vector3(x + f.x * .1, y + .6, z + f.z * .1), new THREE.Vector3(x + f.x * .48, y + .34, z + f.z * .48), .045, .045);
  S.box(x - f.x * .1, y + .62, z - f.z * .1, .08, .05, .26, yaw);
  S.box(x + f.x * .45, y + .86, z + f.z * .45, .5, .04, .05, yaw);
}

/** A row of inverted-U hoops (n of them, 0.7 m apart along yaw), bikes in about `fill` of the slots, alternating sides. */
export function rackRow(S, x, y, z, yaw, n, fill, seed) {
  const f = dirOf(yaw), a = { x: Math.cos(yaw), z: -Math.sin(yaw) };
  for (let k = 0; k < n; k++) {
    const e = (k - (n - 1) / 2) * .72, px = x + f.x * e, pz = z + f.z * e;
    col(S, '#8a8e92');
    for (const o of [-.28, .28]) S.box(px + a.x * o, y, pz + a.z * o, .035, .78, .035, yaw);
    S.box(px, y + .76, pz, .6, .035, .035, yaw);
    if (hash(seed + k * 7.3) < fill) bike(S, px, y, pz, yaw + Math.PI / 2, ['#a23a3a', '#2f5d8a', '#3b6b45', '#c9a43c', '#555a60', '#6a4a7a'][Math.floor(hash(seed + k * 3.7) * 6)]);
  }
}

/** Micaceous-iron-grey galvanised bench with a curved seat (an arc of slats) and back; faces yaw. rows: benches in a row along its width. */
export function curvedBench(S, x, y, z, yaw, rows = 1) {
  const f = dirOf(yaw), a = { x: Math.cos(yaw), z: -Math.sin(yaw) };
  for (let r = 0; r < rows; r++) {
    const cx = x + a.x * (r - (rows - 1) / 2) * 2.1, cz = z + a.z * (r - (rows - 1) / 2) * 2.1;
    col(S, '#6c7074');
    for (const o of [-.78, .78]) { const p = { x: cx + a.x * o, z: cz + a.z * o }; S.box(p.x, y, p.z, .06, .44, .5, yaw); }
    // seat: three slats, the outer ones raised a little, so the seat reads as curved from the side
    col(S, '#7a7e82');
    for (let k = -1; k <= 1; k++) { const p = { x: cx + f.x * k * .15, z: cz + f.z * k * .15 }; S.box(p.x, y + .44 + (k ? .02 : 0), p.z, 1.9, .05, .15, yaw); }
    S.box(cx - f.x * .24, y + .56, cz - f.z * .24, 1.9, .26, .045, yaw);
    S.box(cx - f.x * .2, y + .72, cz - f.z * .2, 1.9, .05, .04, yaw);
  }
}

/** A round grey bin. */
export function roundBin(S, x, y, z) { col(S, '#5f6468'); S.cylinder(x, y, z, .27, .86, 10); col(S, '#464a4d'); S.cylinder(x, y + .84, z, .29, .06, 10); }

export function bollard(S, x, y, z, c = '#33373a') { col(S, c); S.cylinder(x, y, z, .08, .95, 6); col(S, '#d8d4c8'); S.cylinder(x, y + .85, z, .085, .06, 6); }

/** A low railing (post .04 m every 2 m, two rails) along a polyline [{x, z}], heights from `H`. */
export function railing(S, pts, H, closed = false, h = .62, c = '#40454a') {
  const n = pts.length, m = closed ? n : n - 1;
  col(S, c);
  for (let i = 0; i < m; i++) {
    const a = pts[i], b = pts[(i + 1) % n], len = Math.hypot(b.x - a.x, b.z - a.z); if (len < .05) continue;
    const k = Math.max(1, Math.round(len / 2));
    for (let j = 0; j <= k; j++) { if (j === k && !closed && i < m - 1) continue; const t = j / k, x = a.x + (b.x - a.x) * t, z = a.z + (b.z - a.z) * t; S.box(x, H(x, z), z, .045, h, .045, 0); }
    const A = new THREE.Vector3(a.x, H(a.x, a.z) + h, a.z), B = new THREE.Vector3(b.x, H(b.x, b.z) + h, b.z);
    S.beam(A, B, .04, .04); S.beam(A.clone().setY(A.y - .28), B.clone().setY(B.y - .28), .03, .03);
  }
}

/** A saloon car (taxi when `taxi`): body, cabin, wheels, roof sign. */
export function car(S, x, y, z, yaw, c = '#e8dfc4', taxi = false) {
  col(S, c); S.box(x, y + .28, z, 1.8, .6, 4.3, yaw);
  col(S, '#2b3138'); const f = dirOf(yaw); S.box(x - f.x * .1, y + .86, z - f.z * .1, 1.55, .5, 2.2, yaw);
  col(S, c); S.box(x - f.x * .1, y + 1.34, z - f.z * .1, 1.5, .06, 2.0, yaw);
  col(S, '#18181a'); const a = { x: Math.cos(yaw), z: -Math.sin(yaw) };
  for (const u of [-.85, .85]) for (const v of [-1.35, 1.35]) S.box(x + a.x * u + f.x * v, y, z + a.z * u + f.z * v, .22, .56, .6, yaw);
  if (taxi) { col(S, '#f3c431'); S.box(x - f.x * .1, y + 1.4, z - f.z * .1, .55, .17, .22, yaw); }
}

/** A tapered cone / bush (pyramid of n sides). */
export function tuft(S, x, y, z, w, h, c) { col(S, c); S.pyramid(x, y, z, w, h, w, hash(x * 3.3 + z) * 3); }

/** The shared setup of the three heroes: a kit builder (one mesh, one draw call), local projection, free-ground test, finish(). */
export function kitOf(ctx, name) {
  const { city, L, local } = ctx;
  if (!city.trimSheet) return null;
  const S = city.kitBuilder(), extras = city.route?.scene?.extras || null;
  if (!extras) return null;
  S.cur.aTS = [0, 0];
  const P = (ll) => local(ll[0], ll[1]), ring = (pts) => pts.map(P), H = (x, z) => L.heightAt(x, z);
  const free = (x, z, r = .6) => !city.buildingNear(x, z, r) && !L.inRouteTube(x, L.heightAt(x, z) + 1, z);
  const finish = () => {
    S.keepOutOf(L.inRouteTube, { whole: true });
    if (!S.count) return 0;
    const mesh = new THREE.Mesh(city.own(S.geometry()), city.kitMaterial); mesh.receiveShadow = true; mesh.name = name; city.group.add(mesh);
    return S.count;
  };
  return { S, extras, P, ring, H, free, finish, city, L };
}
