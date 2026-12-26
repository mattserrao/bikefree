"""Where the farms, stalls and finds stand beside the road: one list, read by the parts that place them (places.py) and by fields.py, which leaves the crops out there.        pure
(metre, side + right, metres from the road's middle, metres to keep clear round it)"""
FARMS = [(1180, 1, 17, 17), (1720, -1, 17, 17), (2270, 1, 17, 17), (3360, -1, 17, 17), (3990, 1, 17, 17), (6920, -1, 17, 17), (7480, 1, 17, 17), (8260, -1, 17, 17), (9760, 1, 17, 17), (10260, -1, 17, 17), (12240, 1, 17, 17), (14720, 1, 17, 17), (16180, -1, 17, 17), (17640, 1, 17, 17)]
FINDS = {'yunta': (3640, 1, 12, 24), 'tejedora': (9600, 1, 8.5, 21), 'salineros': (5704, 1, 8.8, 9), 'choclo': (12560, -1, 9, 17), 'secadero': (2080, -1, 11, 10), 'gavillas': (7180, 1, 13, 12), 'gavillas2': (8520, -1, 13, 12), 'gavillas3': (14440, 1, 12, 12), 'secadero2': (15180, 1, 11, 10), 'puente': (10790, -1, 9, 14)}
def clear(): return FARMS + list(FINDS.values())
