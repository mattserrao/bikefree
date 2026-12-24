"""Siena's road in metres, as the app counts them: it measures the ride on an earth of 6,371 km and lays it out on one of 6,378 km (sea_slope.Way), so a metre of the ride is a little more than one on the ground."""
from sea_slope import Way
W = Way('siena'); K = 111195 / 111319.49; RODE = 1 / K
at = lambda m, right=0.: W.at(m * RODE, right)
ele = lambda m: W.ele(m * RODE)
head = lambda m: W.head(m * RODE)
near = lambda la, lo: (lambda r, m, s, h: (r, m * K, s, h))(*W.near(la, lo))
