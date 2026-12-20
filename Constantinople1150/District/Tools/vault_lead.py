"""Lead skin on the Great Church. See Docs/FirstHillRelief.md.

Only the weather face uses the polar chart. The tesserae on the underside
and the stone rebates around each opening have independent coordinates.
"""
from functools import lru_cache
from math import atan2,hypot,pi
from pathlib import Path
import sys
import numpy as np

from court_paving import ramp,noise
from chasing import outputs
import stonework as sw

SHEET='VaultLead'
SPAN=5.387


def register():
    from district_surfaces import material
    stamp=tuple(sw.digest(Path(__file__).with_name(src+'.py').read_bytes())
                for src in ('court_paving','chasing'))
    return material(sys.modules[__name__],stamp,SHEET,2048)


def make(stamp,n):
    """Original scale-independent casting marks under a thin grey patina.

    No painted seams. The existing radial rolls and horizontal joints
    already stand above the barrel. All noise fields tile at both edges.
    """
    rng=np.random.default_rng(sw.seedfor(SHEET))
    def field(k):
        return noise(n,k,rng)
    wash=.56*field(4)+.44*field(11)+.29*field(27)+.13*field(78)
    grain=field(246)
    dust=field(671)
    drag=field(47)
    bloom=ramp((wash+.24*drag+.093*grain+.06*dust-.15)*1.16)
    film=ramp(.42+.354*field(14)+.17*field(73)+.14*grain+.068*dust)
    pits=ramp((.67*dust+.47*grain+.3*drag-1.49)*1.61)
    light=4.1*wash+6.1*grain+3.1*dust+8.3*bloom+8.*film-16.*pits
    rgb=np.stack((105.+light+3.3*film,113.+light+2.*film,118.+light-3.7*bloom),axis=2)
    # Millimetres of undulation and shallow hammer marks. The lead loses
    # specularity where the grey carbonate film is thickest.
    mm=3.93*field(11)+1.68*drag+.59*field(108)+.23*grain+.108*dust-.46*pits
    ox=.61*film+.39*bloom
    return outputs(rgb,mm,251.-32.*pits,130.+61.*ox+5.*grain+4.*dust,
                   187.-121.*ox-25.*pits,(SPAN,SPAN))


@lru_cache(maxsize=12)
def meridian(radius,rise):
    # Distance from the crown along the ellipsoidal shell.
    t=np.linspace(0.,pi/2,2049)
    return np.r_[0.,np.cumsum(np.hypot(radius*np.diff(np.sin(t)),
                                       rise*np.diff(np.cos(t))))]


def chart(base,radius,rise):
    arcs=meridian(radius,rise)
    def at(x,y,z):
        rho=hypot(x,y)
        if rho<1.e-8:
            return .5,.5
        t=atan2(rho*rise,max(z-base,0.)*radius)*(4096/pi)
        i=min(int(t),2047)
        scale=(arcs[i]+(arcs[i+1]-arcs[i])*(t-i))/(rho*SPAN)
        return .5+float(x*scale),.5-float(y*scale)
    return at


def review():
    # Reproduce the recorded eyes in metres. Above the dome, compare the
    # roof joins and the lower window arches in both directions of light.
    poses=[
        ('WestArches',-68.8455,18.8027,17.4716,-14.851,-45.5812,82.),
        ('Milion',-110.473,117.2583,8.745,-3.5672,-7.4685,82.),
        ('EastEaves',50.2032,-42.5641,29.9957,-11.5144,135.469,82.),
        ('EasternCap',46.0417,-1.0423,45.8381,-10.4627,167.5897,82.),
        ('WestCap',-49.331,10.26,45.9,-11.4,-14.8,72.),
        ('HighRoll',-7.62,18.458,54.1,-14.,-71.,65.),
        ('AboveApse',41.3,12.52,33.7,-18.,-129.,64.),
        ('CourtRidge',-99.99,103.95,15.96,-18.,18.,69.),
    ]
    sw.inspection('RoofFlight',[sw.stop(label,x,y,z-1.699,pitch,yaw,2.4)+[fov]
                                for label,x,y,z,pitch,yaw,fov in poses])
