"""Apse working dimensions in metres, in the nave frame (+X to the altar).

Van Nice, pls 11, 19, 29, 31 and 33. Mango and Hawkins pp.117, 125,
134–35, 150–51, figs A–C. Regularized curves through the survey,
not millimetre transcriptions. In particular the lower corners are
averaged, the five lights are made symmetric and the barrel and roof are
fitted to this model. H is the vertical semi-axis above the springing.
"""
from math import pi,hypot,atan2,cos,sin,sqrt,asin

X=37.283
BASE=23.106
R=6.354
H=6.416
SKIN=1.781
STEP=28.52
REVEAL=(1.505,1.407,.669,.153,4,6)
# Lower sill under an upright marble grille, as before the 1847 repairs.
# Inclination is set by the difference in level between sill and grille.
GRILLE_RISE=.422
MOSAIC_HEIGHT=4.89
MOSAIC_WIDTH=3.18

def centre_angle():
    """Aim the chord between halo and footstool 30 degrees above horizontal."""
    # tan(chord angle)=(H/R)*cot(t), where t is measured from the springing.
    return atan2(H*sqrt(3.),R)

def arc(theta):
    # Simpson rule from the crown to the given angle.
    step=(pi/2-theta)/96.
    def rate(t):return hypot(R*sin(t),H*cos(t))
    return step*(rate(theta)+R+sum((2 if i%2==0 else 4)*rate(theta+i*step) for i in range(1,96)))/3.

def angle_at_depth(m):
    lo=0.;hi=pi/2
    for i in range(35):
        mid=.5*(lo+hi)
        if arc(mid)<m:hi=mid
        else:lo=mid
    return .5*(lo+hi)

def centre_length():
    # Hold the midpoint of the *angles* at centre_angle(), including for an
    # eccentric section. Solving for the half span keeps the chord exact.
    lo=0.;hi=.455
    c=centre_angle()
    for i in range(26):
        d=.5*(lo+hi)
        if arc(c-d)-arc(c+d)<MOSAIC_HEIGHT:lo=d
        else:hi=d
    return .5*(arc(c-d)+arc(c+d))

CENTRE=centre_length()
