// Brick courses, roof tiles and weathered plaster or concrete on the plain-coloured models of a street kit, worked out from where a wall stands, so a kit needs no pictures. [roubaix treatment, 25 Dec 2026]
//
//   scene "roadKit": { "walls": true }      the kit marks its faces in the colours' fourth byte: 254 brick, 253 tiles or slates, 252 plaster, stone or concrete (tools/roubaix/forms.py K.pack); all else stays plain
//   wallSkin(material)      patches a streetKitMaterial before it is first drawn
// Near by every brick has a tone of its own; from where they are too fine to see only the soot and the stains are left, so nothing flickers.

export const WALLS = /* glsl */`{ float kwA = vC4.a * 255.; if (kwA < 254.5 && kwA > 251.5) {
    vec3 kwN = normalize(cross(dFdx(vKw), dFdy(vKw))); vec2 kwH = normalize(abs(kwN.y) > .92 ? vec2(1., 0.) : vec2(-kwN.z, kwN.x)); float kwU = dot(vKw.xz, kwH), kwV = abs(kwN.y) > .92 ? dot(vKw.xz, vec2(-kwH.y, kwH.x)) : vKw.y, kwP = max(length(fwidth(vKw)), .0004), kwK = 1.;
    vec2 q = vec2(kwU, kwV) * .33, i = floor(q), f = fract(q); f = f * f * (3. - 2. * f); float soot = mix(mix(ktH(i), ktH(i + vec2(1., 0.)), f.x), mix(ktH(i + vec2(0., 1.)), ktH(i + 1.), f.x), f.y); q = vec2(kwU * 1.9, kwV * .42); i = floor(q); f = fract(q); f = f * f * (3. - 2. * f); float run = mix(mix(ktH(i + 7.), ktH(i + vec2(8., 7.)), f.x), mix(ktH(i + vec2(7., 8.)), ktH(i + 8.), f.x), f.y);
    if (kwA > 253.5) { float row = floor(kwV / .098), u = kwU / .29 + .5 * mod(row, 2.), col = floor(u), near = 1. - smoothstep(.010, .040, kwP); vec2 e = vec2((.5 - abs(fract(u) - .5)) * .29, (.5 - abs(fract(kwV / .098) - .5)) * .098); float joint = 1. - smoothstep(.004, .010 + kwP, min(e.x, e.y)), h = ktH(vec2(col, row));
      kwK = mix(1., .74 + .46 * h, near) * (.84 + .26 * soot) * (.93 + .12 * run); diffuseColor.rgb = mix(diffuseColor.rgb * kwK, vec3(.36, .33, .29) * (.8 + .3 * soot), joint * near * .55); }
    else if (kwA > 252.5) { float s = abs(kwN.y) > .92 ? kwV : vKw.y / max(.25, sqrt(1. - kwN.y * kwN.y)), row = floor(s / .24), u = kwU / .22 + .5 * mod(row, 2.), near = 1. - smoothstep(.020, .075, kwP); float lip = smoothstep(.0, .30, fract(s / .24)), side = smoothstep(.02, .09, .5 - abs(fract(u) - .5)); kwK = mix(1., (.62 + .38 * lip) * (.86 + .14 * side) * (.86 + .28 * ktH(vec2(floor(u), row))), near) * (.84 + .28 * soot); diffuseColor.rgb *= kwK; }
    else diffuseColor.rgb *= (.90 + .15 * soot) * (.94 + .10 * run); } }`;
export function wallSkin(m) {
  const base = m.onBeforeCompile, key = m.customProgramCacheKey; m.onBeforeCompile = (s, r) => { base(s, r); const at = 'diffuseColor.rgb *= vC4.rgb * vC4.a;'; if (!s.fragmentShader.includes(at)) throw new Error('kit-walls: the street kit has changed its colour line'); s.fragmentShader = s.fragmentShader.replace(at, `${at}\n${WALLS}`); };
  m.customProgramCacheKey = () => `${key.call(m)}-walls`; return m;
}
