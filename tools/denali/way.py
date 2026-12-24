"""One set of metres for all of Denali's parts. [denali treatment, 24 Dec 2026]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sea_slope import Way as _Way, R

RODE = 6371008.8 / 6378137      # (the app counts a ride's metres on a sphere of 6,371,009 m and lays the world out on one of 6,378,137: 30 m apart at Polychrome)


class Way(_Way):
    """sea_slope's Way with the metres ridden: at(m, right), ele(m), near(lat, lon) → (metres off, metres ridden, −1 left or 1 right, the road's height)"""
    def __init__(s): super().__init__('denali'); s.end = s.total * RODE
    def i(s, m): return super().i(m / RODE)
    def near(s, lat, lon): r, m, side, h = super().near(lat, lon); return r, m * RODE, side, h
