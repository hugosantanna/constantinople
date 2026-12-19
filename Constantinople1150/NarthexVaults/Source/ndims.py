"""Inner narthex of Hagia Sophia, ground level: the nine groin-vaulted bays
and the eight transverse arches between them.  Plan and levels are the ones
Codex's district uses (District/Tools/narthex.py hall_vaults, precinct.py):
hall between church X -48.19 and -38.35, vault 8.496 wide on its centre line
at X -43.27, springing 8.45, vault rise 3.713, arch rise 3.316, arch 0.822
thick, bay divisions from the door centres.

Frame, metres, right-handed: church coordinates.  X toward the apse, Y to the
north, Z up, origin under the dome.  (The district's Y points south; the
narthex is symmetric about the long axis, so either sign places it.)"""
import math
HALL_X = -43.27
W = (-38.35 - -48.19) - 1.344        # 8.496 across the hall
H = W / 2
SPRING = 8.45
RISE = 3.713
ARCH_RISE = 3.316
ARCH_T = 0.822
BAND = 0.27
CENTRES = (-27.18, -20.874, -14.203, -7.166, 0., 7.166, 14.203, 20.874, 27.18)
AXES = [-30.85] + [(a + b) / 2 for a, b in zip(CENTRES, CENTRES[1:])] + [30.85]
BAYS = [((a + b) / 2, b - a) for a, b in zip(AXES, AXES[1:])]     # (centre Y, length along the hall)
TEX_D = 6.9                           # the one hero map is drawn for a bay this long
XN_MAX = 0.999


def vault_z(xn, yn):
    """Soffit of a groin vault at normalised position in its bay."""
    return SPRING + RISE * math.sqrt(max(0.0, 1 - min(xn * xn, yn * yn)))


def param(t):
    t0 = math.acos(XN_MAX) / math.pi
    return -math.cos(math.pi * (t0 + t * (1 - 2 * t0)))
