// Dams from the map ("places.dams", tools/build_places.py): a concrete wall along the mapped crest line, from the
// gorge floor up to a crest a little above the reservoir, battered on the downstream face, with a parapet and a
// walkway. Built for the Barrage du Sautet (Alpe d'Huez stage); any route with mapped dams can switch it on with
// "dams": { "crestM": { "Barrage du Sautet": 772 } } (optional crest heights by name; default: the lower abutment).
// [hetchhetchy] Without a places file: "dams": { "lines": [{ "name", "pts": [[lat, lon], …] }], "centred": true, "crestWidthM": 11 } (the
// crest line the road takes, the wall either side of it).
import * as THREE from '../../../../vendor/three.js';

export class Dams {
  constructor(parent, places, landscape, proj, config = {}, kit = null) {
    this.group = new THREE.Group(); this.group.name = 'Dams'; parent.add(this.group);
    // ([hh dam] "model": a Blender-built dam from the scene's kit (tools/build_dam_assets.py — "dams": { "model":
    //  "dam-oshaughnessy", "modelLengthM": 146 }), set on the crest line: its X along the line, stretched to its length,
    //  +Z downstream (the lower side), its crest walkway at crestM. The walls below aren't built for it.)
    const asset = config.model && kit?.assets?.[config.model];
    if (asset) {
      for (const dam of places.dams || []) {
        if (dam.pts.length < 2) continue;
        const a = proj.toLocal(...dam.pts[0]), b = proj.toLocal(...dam.pts.at(-1));
        const dx = b.x - a.x, dz = b.z - a.z, ux = dx / (Math.hypot(dx, dz) || 1), uz = dz / (Math.hypot(dx, dz) || 1);
        // (its ends run on extendM into the rock shoulders either side — terrainBuild abutments — so no end stands free)
        const len = Math.hypot(dx, dz) + 2 * (config.extendM || 0);
        const mx = (a.x + b.x) / 2, mz = (a.z + b.z) / 2;
        let nx = -uz, nz = ux;   // across; downstream is away from the reservoir (or, with no water known, the lower side)
        const wet = (x, z) => (landscape.shoreAt ? landscape.shoreAt(x, z) < 0 : false);
        const upstreamHere = wet(mx + nx * 60, mz + nz * 60) && !wet(mx - nx * 60, mz - nz * 60);
        const lowerThere = !landscape.shoreAt && landscape.heightAt(mx + nx * 120, mz + nz * 120) > landscape.heightAt(mx - nx * 120, mz - nz * 120);
        if (upstreamHere || lowerThere) { nx = -nx; nz = -nz; }
        const crest = config.crestM?.[dam.name] ?? landscape.heightAt(a.x, a.z);
        const mesh = new THREE.Mesh(asset.geometry, asset.material);
        // basis: model X → along the line, Y → up, Z → downstream
        const m = new THREE.Matrix4().makeBasis(new THREE.Vector3(ux, 0, uz), new THREE.Vector3(0, 1, 0), new THREE.Vector3(nx, 0, nz));
        if (m.determinant() < 0) m.makeBasis(new THREE.Vector3(-ux, 0, -uz), new THREE.Vector3(0, 1, 0), new THREE.Vector3(nx, 0, nz));
        mesh.quaternion.setFromRotationMatrix(m);
        mesh.scale.set(len / (config.modelLengthM || len), 1, 1);
        mesh.position.set(mx, crest, mz);
        mesh.name = `Dam · ${dam.name}`; mesh.castShadow = mesh.receiveShadow = true;
        this.group.add(mesh); this.model = mesh;
        // [hh dam] the crest deck (user, 30 Nov: "the road is floating"): the model's crest is open between its parapets —
        // the road ribbon was the only surface, over the hollow wall. A slab between the parapets, its top just under
        // the road (crestM), full length to the end piers, 2.5 m deep (it reads as the crest from the abutments).
        if (config.centred && config.crestWidthM) {
          const w = config.crestWidthM - 1, deck = new THREE.Mesh(new THREE.BoxGeometry(len, 2.5, w), this.deckMaterial ||= new THREE.MeshStandardMaterial({ color: '#c9c4b8', roughness: .9 }));
          deck.quaternion.copy(mesh.quaternion); deck.position.set(mx, crest - .02 - 1.25, mz);
          deck.name = `Dam crest · ${dam.name}`; deck.receiveShadow = true;
          this.group.add(deck); this.deck = deck;
        }
        // no trees or plants on its footprint: the crest, and the battered face out to its toe (~100 m downstream)
        const toe = config.footprintM ?? 110, plant = landscape.canPlant;
        landscape.canPlant = (x, z) => {
          const rx = x - mx, rz = z - mz, along = rx * ux + rz * uz, down = rx * nx + rz * nz;
          if (Math.abs(along) < len / 2 + 6 && down > -10 && down < toe) return false;
          return !plant || plant(x, z);
        };
      }
      return;
    }
    const pos = [], col = [], idx = [];
    const C = new THREE.Color('#bdb8ad'), D = new THREE.Color('#a9a499'), P = new THREE.Color('#cfcbc2');
    const add = (v, c) => { pos.push(...v); col.push(c.r, c.g, c.b); return pos.length / 3 - 1; };
    const quad = (a, b, c, d, k) => { const i = add(a, k), j = add(b, k), m = add(c, k), n = add(d, k); idx.push(i, j, m, i, m, n); };
    for (const dam of places.dams || []) {
      if (dam.pts.length < 2) continue;
      const P0 = dam.pts.map(([la, lo]) => proj.toLocal(la, lo));
      const ends = [P0[0], P0.at(-1)].map((p) => landscape.heightAt(p.x, p.z));
      const crest = config.crestM?.[dam.name] ?? Math.min(...ends) - .5;
      let floor = crest;
      if (config.centred) for (let i = 0; i < P0.length - 1; i++) for (let t = 0; t <= 1; t += .1) floor = Math.min(floor, landscape.heightAt(P0[i].x + (P0[i + 1].x - P0[i].x) * t, P0[i].z + (P0[i + 1].z - P0[i].z) * t));   // ([hetchhetchy] along the crest, not just its points)
      else for (const p of P0) floor = Math.min(floor, landscape.heightAt(p.x, p.z));
      const depth = crest - floor;
      if (depth < 4) continue;   // a weir or a mapped line on flat ground: nothing to build
      const thick = config.crestWidthM ?? Math.max(3, depth * .12);   // ([hetchhetchy] the crest's width when a road runs over it)
      for (let i = 0; i < P0.length - 1; i++) {
        let a = P0[i], b = P0[i + 1];
        const dx = b.x - a.x, dz = b.z - a.z, L = Math.hypot(dx, dz) || 1;
        const nx = -dz / L, nz = dx / L;   // across the wall
        // ([hetchhetchy] "centred": the line is the road over the crest — the wall stands either side of it, the road
        //  on its walkway between the parapets)
        if (config.centred) { a = { x: a.x - nx * thick / 2, z: a.z - nz * thick / 2 }; b = { x: b.x - nx * thick / 2, z: b.z - nz * thick / 2 }; }
        const ga = landscape.heightAt(a.x, a.z) - 3, gb = landscape.heightAt(b.x, b.z) - 3;
        // upstream face (vertical) and the battered downstream face, both from the ground to the crest
        quad([a.x, ga, a.z], [b.x, gb, b.z], [b.x, crest, b.z], [a.x, crest, a.z], C);
        const bat = Math.max(thick, (crest - Math.min(ga, gb)) * .35);
        quad([b.x + nx * bat, gb, b.z + nz * bat], [a.x + nx * bat, ga, a.z + nz * bat], [a.x + nx * thick, crest, a.z + nz * thick], [b.x + nx * thick, crest, b.z + nz * thick], D);
        // the crest walkway and parapets
        quad([a.x, crest, a.z], [b.x, crest, b.z], [b.x + nx * thick, crest, b.z + nz * thick], [a.x + nx * thick, crest, a.z + nz * thick], P);
        for (const off of [0, thick]) quad([a.x + nx * off, crest, a.z + nz * off], [b.x + nx * off, crest, b.z + nz * off], [b.x + nx * off, crest + 1.1, b.z + nz * off], [a.x + nx * off, crest + 1.1, a.z + nz * off], P);
      }
    }
    if (!pos.length) return;
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
    g.setIndex(idx); g.computeVertexNormals();
    this.mesh = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .85, side: THREE.DoubleSide }));
    this.mesh.name = 'Dam walls'; this.mesh.castShadow = true; this.mesh.receiveShadow = true;
    this.group.add(this.mesh);
  }

  dispose() { this.mesh?.geometry.dispose(); this.mesh?.material.dispose(); this.deck?.geometry.dispose(); this.deckMaterial?.dispose(); this.group.removeFromParent(); }
}
