"""One transform from the drawing frame to the game, shared by the exporter and the check.

Bank frame and sea level as in the district's galata_site.py. The quay frame is bank(-72,-42) turned 28 degrees (the drawing set-out).
"""
from math import cos, sin, radians
FROZEN = 'c949377d3879dd5e9ab819b13b23c12851a7edb89b1a7b74a2f4821a060da9a8'
SEA = -34.2
BANK = -38. - 33.5
def rot(x, y, a): a = radians(a); return x*cos(a) - y*sin(a), x*sin(a) + y*cos(a)
FORT = rot(-293.55, -1565.98, -33.5)
def bank(u, v): x, y = rot(u, v, BANK); return FORT[0] + x, FORT[1] + y
YAW = BANK + 28.                          # game yaw of quay X
def drawing(x, y):                        # drawing X, Y (seaward) in metres
    a, b = rot(x, y, 28.); return bank(-72. + a, -42. + b)
def game(x, y, z): return (*drawing(x, -y), z + SEA)       # Blender X, Y (inland), Z
