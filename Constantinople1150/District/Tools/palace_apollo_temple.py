"""The broken portico beneath the Roman vault, a gameplay invention.

The enclosing cavern, the crossing, the flat court and the lyre belong to
the enclosing ruin. This module only places the sanctuary fragment.
"""
import stonework as sw
from mason import Frame
from palace_apollo_order import order
from palace_apollo_crown import crown
from palace_apollo_cella import cella
from palace_apollo_roof import roof
from palace_apollo_paving import paving


ORIGIN=(10.,314.,-17.86)


def _frame(name,proxy=False):
    return Frame(sw.Piece('FH_Apollo'+name,'Proxy' if proxy else 'Art'),*ORIGIN)


def build(world):
    q=_frame('Body',True)
    p=_frame('Order')
    order(p,q)
    p.mesh.save()
    p=_frame('Pediment')
    crown(p,q)
    p.mesh.save()
    p=_frame('Chamber')
    cella(p,q)
    p.mesh.save()
    p=_frame('Cover')
    roof(p,q)
    p.mesh.save()
    p=_frame('Threshold')
    paving(p)
    p.mesh.save()
    q.mesh.save()
    # Reflected light at the portico, high breach and broken returns. The
    # central beam and the lyre are controlled by the enclosing encounter.
    for x,y,z,lum,reach,k in ((8.789,-1.261,8.61,205,541,3750),
                             (1.92,-3.37,7.226,591,811,7010),
                             (5.428,4.218,1.841,139,621,3810),
                             (-5.391,4.051,4.236,321,675,6680)):
        sw.lamp(p.pt(x,y,z),'SkyFill',lum,reach,k)
    return dict(centre=ORIGIN,frontX=17.1,columns=8,fractures=3,
                axisY=314.,lanesY=[311.,314.,317.],height=11.328,
                floor=-17.86,pavingRise=.017,lights=4,
                openCourt=[[3.65,310.15],[9.35,317.85]])
