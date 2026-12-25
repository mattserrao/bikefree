"""What was wrong and goes: loose crags, kerb blocks in the lane, buried decks and lodge, map houses that looked like Alpine barns; boards that face the rider, verges without a hard gravel edge."""


def apply(S, api):
    P = S['place']; gone = ('wu_block', 'wu_shimen', 'wu_shimenb', 'wu_deck', 'wu_bencht', 'wu_portal', 'wu_shrine', 'wu_memo', 'wu_tea', 'wu_truck', 'wu_scooters', 'wu_coach', 'wu_station', 'wu_lodge', 'wu_cafe', 'wu_mast', 'wu_stone', 'wu_kar', 'wu_karb', 'wu_taxi')
    P[:] = [p for p in P if p['asset'] not in gone]
    for b in S['boards']: b['front'] = True
    S['treelineM'] = 2985
    S['weather'].update(labels={'clear': 'Late sun over a sea of cloud', 'clouds': 'Mist on the ridge', 'rain': 'Afternoon rain'}, mist={'fromM': -1500, 'rampM': 900, 'toM': 5200, 'fadeM': 1900, 'amount': .42, 'closeM': 160, 'grey': .25})
