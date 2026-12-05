// Building kit: the Osnabrück look of the facade shader (detail pass 2, 4 Dec 2026). Patches applied to the kit's facade shader
// when the scene has a trim sheet (facade-material.js makeFacadeMaterial(.., { trim: true })) — the shared shader is untouched.
//
//   bkInterior   windows with depth: a room 45 cm behind the glass (parallax), a curtain or a net across most, drapes at the sides,
//                a dim or lamplit back wall; the sky still mirrors in the glass (the existing recess and reflection stay).
//   bkFachwerk   North German half-timber: posts (Ständer) on the bay lines, so the windows sit between them; the storey's sill beam
//                and top plate; a rail under the windows and one over them; short braces (Fußstreben and Kopfstreben) leaning from the
//                posts toward the bay's middle — oak (the trim sheet's timber cell) on a limewashed infill. Replaces the parallel
//                diagonal stripes. Gables: tie beams every 1.55 m and posts on the middle line.
//   bkShopfront  a shop's ground floor: pilasters, stallriser, display window with a transom and shelves of goods, a fascia board
//                with a gold line and letters, a glazed door in the door bay.
//   F.SOLID      (flag 8192) every window of the face exists (none left out by the hash), so the geometry trims of assemble.js
//                (architraves, sills, heads) meet them.
// Looks, not geometry: sources in north-german.js.

import { HASH_GLSL } from '../../materials/glsl-noise.js';

export const OSN_FACADE_GLSL = /* glsl */`
  ${HASH_GLSL}
  float bkSeg(vec2 p, vec2 a, vec2 b, float w, float px) {
    vec2 pa = p - a, ba = b - a; float t = clamp(dot(pa, ba) / dot(ba, ba), 0., 1.);
    return 1. - smoothstep(w * .5, w * .5 + px, length(pa - ba * t));
  }
  // the room behind a window's glass (qi: the window plane's coordinates shifted by the view's parallax at the room's depth)
  vec3 bkInterior(vec2 qi, vec2 hw, float h, float h2, vec3 glass, float px) {
    float down = hw.y - qi.y;
    vec3 room = mix(bkLin(vec3(.17, .14, .12)), bkLin(vec3(.6, .5, .35)), step(.84, h2) * .85 + .08 * h);
    room *= (.62 + .38 * smoothstep(-hw.y, hw.y, qi.y)) * (.55 + .45 * smoothstep(0., .4, down));       // the ceiling's edge, a lighter wall up high
    room = mix(room, bkLin(vec3(.78, .74, .68)), (1. - smoothstep(0., .03, abs(qi.x - (h - .5) * hw.x))) * step(.7, h2) * .35 * step(-hw.y * .2, -qi.y));   // a bookshelf's edge / a door frame
    float has = step(.28, fract(h * 7.31));
    float drop = mix(.3, 1., fract(h2 * 5.7));
    float net = has * .8 * smoothstep(hw.y - 2. * hw.y * drop - .05, hw.y - 2. * hw.y * drop + .05, qi.y);   // a net curtain from the head down a part of the window
    float drape = has * step(.55, fract(h2 * 9.1)) * smoothstep(hw.x * .42, hw.x * .56, abs(qi.x));        // drapes drawn back at the sides
    float fold = .5 + .5 * sin(qi.x / hw.x * 3.1 + h * 31.);
    vec3 cc = mix(bkLin(vec3(.78, .75, .69)), mix(bkLin(vec3(.62, .56, .44)), bkLin(vec3(.42, .2, .19)), step(.82, fract(h * 3.7))), step(.5, fract(h2 * 3.3)));
    cc *= .85 + .15 * fold;
    return mix(room, cc, clamp(max(net * .9, drape), 0., 1.));
  }

  // Fachwerk (pass 3): oak-brown timber (a soft #5a4030, no green, no red) on a cream infill. Posts (Ständer) on the bay lines, a sill beam and top plate
  // at every storey, a rail under and over the windows, and short braces (Fuß- and Kopfstreben) at the corner bays and the odd bay — never a lattice.
  // A wall without windows (vWin.x = 0) takes the storey height 3 m and bays of 2.2 m, a mid rail and corner braces only. A gable (vWin.x = 0, flags
  // set) is framed above the eaves: a king post, two quarter posts, a sill and a collar tie, braces under the collar.
  // One albedo read (the plaster cell, only when the trim sheet is on); the beams and the whole pattern are ALU, so the Light tier keeps its half-timber.
  vec3 bkFachwerk(vec3 base, float u, float v, float L, float px, float seed, float wear) {
    bool gab = vWin.x <= 0. && vWin.w > .5;
    bool blank = vWin.x <= 0. && !gab;
    float fh = gab ? 100. : (blank ? 3. : vWin.x);
    float bw = blank ? max(L / max(floor(L / 2.2 + .5), 1.), 1.) : (vWin.y > 0. ? vWin.y : 1.9);
    float y = v - vWin.z;                                    // up from the ground floor's level (a gable: from the eaves)
    float pw = .15, hr = fh - .62;
    float post, rails, brace;
    if (gab) {
      float dx = abs(u - L * .5);
      post = max(1. - smoothstep(pw * .5, pw * .5 + px, dx), 1. - smoothstep(pw * .5, pw * .5 + px, abs(dx - L * .28)));
      rails = max(1. - smoothstep(.1, .1 + px, abs(y - .08)), 1. - smoothstep(.065, .065 + px, abs(y - 1.4)));
      brace = bkSeg(vec2(dx, y), vec2(.1, 1.34), vec2(.95, .14), .085, px);
    } else {
      float f = fract(u / bw), xm = min(f, 1. - f) * bw;
      float vf = mod(y, fh), bi = floor(u / bw), nb = floor(L / bw + .5);
      post = 1. - smoothstep(pw * .5, pw * .5 + px, xm);
      rails = 1. - smoothstep(.12, .12 + px, min(vf, fh - vf));                                   // the floor line: sill beam over top plate
      if (!blank) rails = max(rails, max(1. - smoothstep(.055, .055 + px, abs(vf - .72)), 1. - smoothstep(.055, .055 + px, abs(vf - hr))));   // the rail under the windows and the one over them
      else rails = max(rails, 1. - smoothstep(.055, .055 + px, abs(vf - 1.05)));                   // a parapet rail
      float corner = step(bi, .5) + step(nb - 1.5, bi);
      float odd = step(hw21(vec2(bi + floor(y / fh) * 7., seed)), .2);
      float on = clamp(corner + odd * (blank ? 0. : 1.), 0., 1.);
      vec2 pb = vec2(xm, vf);                                                                      // braces lean from the post toward the bay's middle
      brace = on * max(bkSeg(pb, vec2(pw * .5, .12), vec2(pw * .5 + .5, blank ? 1.0 : .7), .085, px),
                       bkSeg(pb, vec2(pw * .5, blank ? 2.88 : hr + .06), vec2(pw * .5 + .4, fh - .12), .085, px));
    }
    float inB = clamp(max(max(post, rails), brace), 0., 1.);
    float hs = hw21(vec2(seed, 9.));
    vec3 beam = bkLin(vec3(.353, .251, .188)) * (.86 + .28 * hs);                                      // soft oak-brown (#5a4030)
    float gr = vn2(rails > post ? vec2(u * .9, v * 16.) : vec2(u * 16., v * .7));
    beam *= .88 + .24 * gr;
    vec3 plaster = mix(base, bkLin(vec3(.86, .82, .7)), .45) * (uTsOn > .5 ? bkTs(3, u, v, wear * .3) : vec3(1.));   // the limewashed infill: cream
    float shade = .9 + .1 * smoothstep(0., pw * .5, gab ? abs(u - L * .5) : min(fract(u / bw), 1. - fract(u / bw)) * bw);   // the post's rounded edge
    vec3 c = mix(plaster, beam * shade, inB);
    float fine = 1. - smoothstep(.09, .3, px);
    return mix(mix(base, beam, .18), c, fine);                                                         // far off: the infill with its share of beam
  }

  // a shop's ground floor in one bay: cu the bay's centre offset (m), fv the height above the pavement (m), bw the bay width
  vec4 bkShopfront(vec3 wall, float u, float v, float L, float px, float seed, float cu, float fv, float bw, float bi, bool doorBay, vec3 trim, vec3 acc) {
    vec2 q = vec2(cu, fv);
    float h = hw21(vec2(bi, seed * 17.));
    float hs = hw21(vec2(seed, 5.));
    // the fascia: a board across the whole front with a gold line and letters (the name of the shop)
    vec3 fc = hs < .25 ? bkLin(vec3(.09, .24, .17)) : hs < .5 ? bkLin(vec3(.38, .1, .12)) : hs < .72 ? bkLin(vec3(.1, .17, .3)) : hs < .88 ? bkLin(vec3(.1, .1, .11)) : bkLin(vec3(.88, .84, .74));
    bool lightFascia = hs >= .88;
    float fascia = bkBox(vec2(u, fv), vec2(.2, 2.72), vec2(L - .2, 3.3), px);
    vec3 fcol = fc;
    float gold = (1. - smoothstep(.012, .012 + px, abs(fv - 2.79))) + (1. - smoothstep(.012, .012 + px, abs(fv - 3.23)));
    fcol = mix(fcol, bkLin(vec3(.78, .6, .22)), clamp(gold, 0., 1.) * .8);
    // letters: one 0.2 m cell each, five bars chosen by the cell's hash (a word from a third to two thirds of the board)
    {
      float lc = floor(u / .22); float lx = fract(u / .22), ly = (fv - 2.88) / .28;
      float inWord = step(L * .18, u) * step(u, L * .82) * step(.12, hw21(vec2(lc, seed + 3.))) * step(0., ly) * step(ly, 1.);
      float g1 = hw21(vec2(lc, seed)), g2 = hw21(vec2(lc * 1.7, seed + 1.)), g3 = hw21(vec2(lc, seed + 2.));
      float bar = max(max(step(.5, g1) * (1. - smoothstep(.1, .1 + px / .22, abs(ly - .93))), step(.4, g2) * (1. - smoothstep(.1, .1 + px / .22, abs(ly - .5)))),
                      step(.3, g3) * (1. - smoothstep(.1, .1 + px / .22, abs(ly - .07))));
      float stem = max(step(.35, g1 * g2 + g3 * .3) * (1. - smoothstep(.12, .12 + px / .22, abs(lx - .2))), step(.45, g3) * (1. - smoothstep(.12, .12 + px / .22, abs(lx - .8))));
      float let = clamp(max(bar * step(.15, lx) * step(lx, .85), stem), 0., 1.) * inWord * (1. - smoothstep(.07, .2, px));
      fcol = mix(fcol, lightFascia ? bkLin(vec3(.1, .1, .12)) : bkLin(vec3(.93, .84, .55)), let);
    }
    vec3 c = wall; float a = 0.;
    c = mix(c, fcol, fascia); a = max(a, fascia);
    // pilasters at the bay edges, a stallriser below the window
    float pil = bkBox(q, vec2(-bw * .5, 0.), vec2(-bw * .5 + .24, 2.72), px) + bkBox(q, vec2(bw * .5 - .24, 0.), vec2(bw * .5, 2.72), px);
    vec3 pc = mix(trim * 1.05, acc, .5);
    c = mix(c, pc, clamp(pil, 0., 1.)); a = max(a, pil);
    float sw = bw * .5 - .3;
    if (doorBay) {
      // a glazed door in a recess: frame, glass over a kick plate, a transom, a long handle
      float dw = .62, dh = 2.3;
      float recess = bkBox(q, vec2(-dw - .16, 0.), vec2(dw + .16, 2.62), px);
      vec3 fr = mix(trim * .8, bkLin(vec3(.16, .22, .2)), .5);
      c = mix(c, fr, recess);
      float gl = bkBox(q, vec2(-dw + .08, .55), vec2(dw - .08, dh - .08), px) + bkBox(q, vec2(-dw, 2.36), vec2(dw, 2.56), px);
      vec3 inside = mix(bkLin(vec3(.2, .15, .1)), bkLin(vec3(.8, .62, .35)), .25 + .3 * smoothstep(.5, 2., fv));
      inside = mix(inside, mix(uBkHor, uBkZen, .3), .22);
      c = mix(c, inside, clamp(gl, 0., 1.));
      c = mix(c, bkLin(vec3(.78, .64, .3)), bkBox(q, vec2(dw - .2, 1.0), vec2(dw - .16, 1.45), px));
      c = mix(c, fr * 1.2, bkBox(q, vec2(-.02, .55), vec2(.02, dh - .08), px));
      return vec4(c, max(max(recess, fascia), pil));
    }
    float riser = bkBox(q, vec2(-sw - .06, 0.), vec2(sw + .06, .6), px);
    c = mix(c, mix(acc * .8, trim, .35), riser);
    float glass = bkBox(q, vec2(-sw, .6), vec2(sw, 2.62), px);
    // the display: a dim shop, warm light from within, shelves and goods in blocks of colour, the sky mirrored over it
    float shelf = 0.;
    vec3 gd = mix(bkLin(vec3(.13, .1, .08)), bkLin(vec3(.62, .46, .28)), .25 + .45 * smoothstep(.6, 2.4, fv));
    for (int s = 0; s < 3; s++) {
      float sy = .95 + float(s) * .52;
      shelf = max(shelf, 1. - smoothstep(.02, .02 + px, abs(fv - sy)));
      float cellw = .1 + .08 * hw21(vec2(float(s), seed)), cx = floor((cu + 4.) / cellw);
      float goods = step(.18, hw21(vec2(cx, float(s) + seed * 9.))) * step(sy + .02, fv) * step(fv, sy + .12 + .22 * hw21(vec2(cx, seed)));
      vec3 gc = mix(bkLin(vec3(.62, .22, .18)), mix(bkLin(vec3(.8, .72, .5)), bkLin(vec3(.25, .4, .55)), step(.5, hw21(vec2(cx, 3.)))), step(.4, hw21(vec2(cx, 7. + float(s)))));
      gd = mix(gd, gc * (.7 + .5 * h), goods * (1. - smoothstep(.1, .25, px)));
    }
    gd = mix(gd, bkLin(vec3(.35, .27, .18)), shelf * .8);
    vec3 Vw = normalize(cameraPosition - vWP);
    float dn = max(dot(Vw, vWN), .2);
    vec3 R = reflect(-Vw, vWN);
    vec3 sky = mix(uBkHor, uBkZen, smoothstep(0., .55, R.y));
    gd = mix(gd, sky, clamp(.1 + (.06 + .94 * pow(1. - dn, 4.)) * .3, 0., .32));
    gd = max(gd, bkLin(vec3(.2, .16, .12)));   // (a shop's lit inside: never black, even in the street's shade)
    float tran = (1. - smoothstep(.02, .02 + px, abs(fv - 2.0))) + (1. - smoothstep(.02, .02 + px, abs(cu)));   // the transom bar and a mullion
    gd = mix(gd, trim * .9, clamp(tran, 0., 1.) * .9);
    c = mix(c, gd, glass);
    float frm = bkBox(q, vec2(-sw - .06, .54), vec2(sw + .06, 2.68), px) - glass;
    c = mix(c, trim * .85, clamp(frm, 0., 1.));
    return vec4(c, max(max(glass, fascia), pil));
  }
`;

/** Edits of the kit's shaders for Osnabrück: [exact old text, new text] pairs (loud when one is missing). */
export const OSN_EDITS_FRAG = [
  // 1. the helpers, before the windows
  ['  vec4 bkWindows(vec3 wall, float u, float v, float L, float px, float seed, float wear) {', `${OSN_FACADE_GLSL}\n  vec4 bkWindows(vec3 wall, float u, float v, float L, float px, float seed, float wear) {`],
  // 2. the SOLID flag: every window of a trimmed face exists
  ['    bool lintels = mod(floor(flags / 2048.), 2.) > .5;', '    bool lintels = mod(floor(flags / 2048.), 2.) > .5;\n    bool solid = mod(floor(flags / 8192.), 2.) > .5;'],
  ['    if ((noGround && fi < .5) || (sparse && h < .45) || (!gable && fi > 0. && h > .985)) return vec4(c, 0.);',
   '    if ((noGround && fi < .5) || (!solid && ((sparse && h < .45) || (!gable && fi > 0. && h > .985)))) return vec4(c, 0.);'],
  // 3. a shop's ground floor, and its glazed door
  ['    bool isDoor = !gable && fi < .5 && abs(bi - doorBay) < .5 || upperDoor && fi > .5 && fi < 1.5 && abs(bi - doorBay) < .5;',
   '    bool isDoor = !gable && fi < .5 && abs(bi - doorBay) < .5 || upperDoor && fi > .5 && fi < 1.5 && abs(bi - doorBay) < .5;\n    if (shop && fi < .5 && !gable && !barn && uTsOn > .5) return bkShopfront(wall, u, v, L, px, seed, cu, fv, bw, bi, isDoor, trim, acc);'],
  // 4. the room behind the glass
  ['    vec3 g = bkGlass(q, hw, h2, px);',
   `    vec3 g = bkGlass(q, hw, h2, px);
    if (uTsOn > .5) {   // [osn pass 2] the room 45 cm behind the glass: parallax, curtains, a dim or lamplit wall
      vec3 Vi = normalize(cameraPosition - vWP), ti = normalize(vec3(vWN.z, 0., -vWN.x) + 1e-5); float dni = max(dot(Vi, vWN), .2);
      g = bkInterior(q + vec2(dot(Vi, ti), Vi.y) / dni * .45, hw, h, h2, g, px) * mix(1., .8, step(.985, h));
    }`],
];
export const OSN_EDITS_MAIN = [
  // the Fachwerk
  [`      else if (code == 10) {
        float post = bkLine(u, 1.2, .18, px), beam = bkLine(v - vWin.z, vWin.x > 0. ? vWin.x : 2.9, .2, px);
        float br = bkLine(fract(u / 1.2) * 1.2 - mod(v, 2.9) * .41, 1.2, .16, px);
        c = mix(base, bkLin(vec3(.3, .2, .14)), clamp(post + beam + br * .8, 0., 1.) * detW);
      }`, `      else if (code == 10) { c = bkFachwerk(base, u, v, L, px, seed, wear); }   // [osn pass 2] North German framing (facade-osnabrueck.js)`],
];
