"""Where the great things lie, in metres east and north of the start (way.py): the ice, its lobe at the road."""
# (x, y, half its width, height of its middle): from the firn down over the cliff to the valley floor, about as it hung there in 1900
ICE = {'Rhonegletscher': [(2660., 8300., 900., 2830.), (2640., 7300., 640., 2690.), (2580., 6500., 440., 2575.), (2480., 5950., 350., 2475.), (2395., 5550., 315., 2400.), (2335., 5270., 295., 2345.), (2300., 5080., 275., 2292.), (2262., 4900., 235., 2200.), (2232., 4700., 200., 2065.), (2205., 4520., 170., 1945.), (2180., 4370., 135., 1862.), (2162., 4270., 95., 1812.)],
       'Lappen': [(2330., 5130., 130., 2286.), (2430., 5045., 112., 2276.), (2515., 4965., 92., 2259.), (2578., 4899., 72., 2240.), (2618., 4854., 54., 2225.)]}      # the lobe that reaches the bend at km 13.1
FOOT = {'Rhonegletscher': 1772., 'Lappen': 2192.}
RAG = {'Rhonegletscher': 26., 'Lappen': 7.}
EDGE = {'Rhonegletscher': .07, 'Lappen': .22}      # how much lower the ice lies at its margin (part of its height over FOOT)

BREAK = dict(at=(2604., 4866.), head=226., fromM=13042, toM=13150)      # the tower that goes over: its foot, which way it falls, when
GROTTO = dict(at=(2623., 4849.), look=138.)      # the cave the hotel has cut every spring: its mouth, which way it looks
