#!/usr/bin/env python3
"""Long Valley — the north shore desert's three rides (9 Dec 2026; Project doc claude/long-valley-desert-plan.md) written
into tools/city/longvalley-routes.json from the desert's junctions (tools/longvalley/desert.py), so they follow the ways
when the layout moves. Run before tools/pgh_routes.mjs (the build's routes step reads that file).

  lv-traversee-dunes   Traversée des Dunes: north along the coast on Route des Dunes, the Voie des Colonnes through the
                       ruined city, the circuit's north side under the tombs, home through the erg on the Piste des
                       Caravanes (a lollipop: the coast road out and back)
  lv-montee-oasis      Montée de l'Oasis: over the Col des Sables to the finish at the Temple d'Ammara, and back (user:
                       "out and back")
  lv-circuit-oasis     Circuit de l'Oasis: laps of the oasis

    python3 tools/longvalley/desert_routes.py
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import layout as LY

KX = 111320 * math.cos(math.radians(44.30))


def ll(p): return [round(44.30 + p[1] / 110540, 7), round(-3.50 + p[0] / KX, 7)]


def main():
    J = LY.DESERT_J
    KB_AVOID = ["Chemin du Moulin", "Chemin des Moulins", "Pavé des Moulins", "Rue du Faubourg", "Rue de l'Écluse", "Rue des Halles", "Côte de la Ville-Close",
                "Rue des Remparts", "Rue Basse", "Quai de la Brume", "Pont Vieux"]
    line = {"near": [44.3262801, -3.4834569]}
    boul = {"near": [44.3266872, -3.495858], "prefer": ["Boulevard de la Brume"]}
    quai_n = {"near": ll(J['JQ']), "prefer": ["Quai des Lanternes"], "avoid": ["Rue Haute", "Rue de la Halle"]}
    quai_s = {"near": [44.3266872, -3.495858], "prefer": ["Quai des Lanternes"], "avoid": ["Rue Haute", "Rue de la Halle"] + KB_AVOID}
    back = {"near": [44.3262801, -3.4834569], "prefer": ["Boulevard de la Brume"], "avoid": KB_AVOID}
    AV = ["Circuit de l'Oasis (ouest)", "Circuit de l'Oasis (sud)"]
    R = [
        {"id": "lv-traversee-dunes", "name": "Traversée des Dunes", "tags": ["flat", "desert", "coast", "ruins", "views"],
         "note": "North out of Port-Lanterne onto the desert shore: Route des Dunes along the sand rampart above the surf and the sea fog, round the Grande Dune, through the ruined Cité des Sables on the Voie des Colonnes' old paving, under the red cliffs' tombs to the Oasis d'Ammara, and home through the erg on the Piste des Caravanes past the colossal head",
         "way": [line, boul, quai_n, {"near": ll(J['F']), "prefer": ["Route des Dunes"]}, {"near": ll(J['C']), "prefer": ["Route des Dunes"]},
                 {"near": ll(J['D']), "prefer": ["Voie des Colonnes"]}, {"near": ll(J['E']), "prefer": ["Circuit de l'Oasis (nord)"], "avoid": AV},
                 {"near": ll(J['F']), "prefer": ["Piste des Caravanes"]}, {"near": ll(J['JQ']), "prefer": ["Route des Dunes"]}, quai_s, back],
         "outAndBack": True, "sprint": {"near": [44.3262801, -3.4834569], "beforeM": 18, "name": "Kerbrume", "lengths": [1000, 300]}},
        {"id": "lv-montee-oasis", "name": "Montée de l'Oasis", "tags": ["climb", "desert", "ruins", "out-and-back", "race"],
         "note": "Up the desert coast to the foot of the Col des Sables, then the climb between the hoodoos and the sandstone ridge to the col, down past the Butte du Col into the oasis's hollow to the finish at the Temple d'Ammara — and back the same way",
         "way": [line, boul, quai_n, {"near": ll(J['B']), "prefer": ["Route des Dunes"]}, {"near": ll(J['E']), "prefer": ["Montée des Sables"]},
                 {"near": ll(J['T']), "prefer": ["Circuit de l'Oasis (sud)"]}, {"near": ll(J['E']), "prefer": ["Circuit de l'Oasis (sud)"]},
                 {"near": ll(J['B']), "prefer": ["Montée des Sables"], "avoid": ["Piste des Caravanes", "Route des Dunes"]},
                 {"near": ll(J['JQ']), "prefer": ["Route des Dunes"]}, quai_s, back],
         "outAndBack": True, "sprint": {"near": ll(J['T']), "beforeM": 0, "name": "Temple d'Ammara", "lengths": [1000, 300]}},
        {"id": "lv-circuit-oasis", "name": "Circuit de l'Oasis", "tags": ["laps", "short", "desert", "ruins"],
         "note": "Laps of the Oasis d'Ammara: out under the red cliffs and the Nabataean tombs cut in them, past the caravans resting at the water, the Temple d'Ammara on the pool's bank and the palms",
         "way": [{"near": ll(J['D'])}, {"near": ll(J['E']), "prefer": ["Circuit de l'Oasis (nord)"], "avoid": AV},
                 {"near": ll(J['T']), "prefer": ["Circuit de l'Oasis (sud)"]}, {"near": ll(J['D']), "prefer": ["Circuit de l'Oasis (ouest)"]}]},
    ]
    p = os.path.join(ROOT, 'tools', 'city', 'longvalley-routes.json')
    d = json.load(open(p))
    ids = {r['id'] for r in R}
    d['routes'] = [r for r in d['routes'] if r['id'] not in ids] + R
    json.dump(d, open(p, 'w'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
    print(f'  wrote {len(R)} desert rides → tools/city/longvalley-routes.json')


if __name__ == '__main__':
    main()
