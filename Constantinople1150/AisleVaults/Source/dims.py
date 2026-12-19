"""Dimensions of the end compartments of the aisles (the four outer quadrants
between the main piers and the east and west ends), ground level.

Plan values are the ones Codex's district already uses for these bays
(District/Tools/transept.py, outer_wings): column grid at church X 20.192
and 33.864, at 20.822 and 30.861 from the long axis.  Levels and the vault
formula are those of the released SouthAisleBay so the two meet.

Local frame, metres, right-handed: X toward the apse, Y away from the long
axis of the church (toward the window wall), Z up, floor at 0.  Origin at
the foot of the column nearest the main pier and the nave (church X 20.192,
20.822 from the axis).  Modelled as the NORTH-EAST quadrant."""
import math
CHURCH_X0, AXIS_Y0 = 20.192, 20.822
BAY_L = 33.864 - 20.192          # 13.672, column centre to column centre along the aisle
BAY_W = 30.861 - 20.822          # 10.039, across the aisle
ARCH_T = 0.96
ARCH_IN = ARCH_T / 2
SPRING, SHOULDER, CROWN, TOP = 7.72, 11.787, 12.577, 12.787
COL_R = 0.47
SPAN_X = BAY_L - 2 * COL_R       # clear between shafts
SPAN_Y = BAY_W - 2 * COL_R
VAULT_E = 0.9165
XN_MAX_X = 1 - ARCH_IN / (BAY_L / 2)
XN_MAX_Y = 1 - ARCH_IN / (BAY_W / 2)
# strips round the compartment, to the faces Codex's district uses
X_PIER = 18.926 - CHURCH_X0      # -1.266: toward the main pier
X_END = 38.312 - CHURCH_X0       # 18.120: toward the end wall
Y_WALL = 35.324 - AXIS_Y0        # 14.502: window wall
Y_NAVE = 17.411 - AXIS_Y0        # -3.411: nave side (left to the district: the exedra cuts in here)


def vault_h(xn, yn):
    f, g = 1 - xn * xn, 1 - yn * yn
    return math.sqrt(max(0.0, f * g + VAULT_E ** 2 * (f + g - 2 * f * g)))


def vault_z(x, y):
    xn = (x - BAY_L / 2) / (BAY_L / 2)
    yn = (y - BAY_W / 2) / (BAY_W / 2)
    return SPRING + (CROWN - SPRING) * vault_h(xn, yn)


def vault_param(t, xn_max):
    t0 = math.acos(xn_max) / math.pi
    return -math.cos(math.pi * (t0 + t * (1 - 2 * t0)))
