"""The water of the ride: the sea in Loch Kishorn and Applecross Bay where the survey had filled them with land, the tarns, the burns."""


def apply(S, api):
    # the coast's own mapped line says what is sea: the survey's tiles hold Loch Kishorn, Loch Carron and Applecross Bay as slopes up to 66 m high
    S['terrainBuild'].update(coastline='w', coastlineAll=False, seaPoints=[[57.3850, -5.6290], [57.3560, -5.6700], [57.3560, -5.5600], [57.4330, -5.8260], [57.3300, -5.7400]], padM=9000, fineM=1150, lakes=True, osmWater=True, minLakeHa=1.0, lakeOffRoadM=24, lowLandM=3.2)
