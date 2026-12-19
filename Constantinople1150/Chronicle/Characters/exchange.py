"""Workshop patterns for the people of the Exchange.

The cap, belt, repairs and individual faces are fictional designs. The same
district cloth and skin are used as for the first six actors, with additional
layers fitted to their final proportions. Lengths below are millimetres on
the standard body unless the actor's fitting grid is sampled directly.
"""
from __future__ import annotations

from math import pi, tau

import numpy as np

from kit import LR, between, colour, ease, stonework, tailor, unit
import groom
import market_cloth
import whiskers


ROLES = ('petros','changer','maria')
CUTS = {'petros':'capped','changer':'receding','maria':'veiled'}
BROWS = {
    'changer': groom.Style(14.7,18.2,9.9,25.9,6.9,203,1.23,.417,.72),
    'maria': groom.Style(15.3,18.9,12.6,25.1,5.4,198,.83,.018,1.07),
    'petros': groom.Style(10.2,13.1,10.2,26.7,8.1,275,-1.52,.032,.87),
}
SKIN = {'petros':[.69,.57,.46],'changer':[.72,.588,.493],'maria':[.95,.834,.786]}


def nose(o):
    """A ridge healed slightly to the left. Preserve the nostrils and lip."""
    i = o.pieces['visible'][0]
    mat,v,w,uv,f,c,n = o.buffers[i]
    centre = np.mean(o.a.eye,axis=0)
    mm = .001*o.k
    x,y,z = ((v-centre)/mm).T
    front = ease((y-16.)/15.)
    bridge = np.exp(-((z+24.)/14.)**2-(x/12.)**2)*front
    tip = np.exp(-((z+40.)/7.)**2-(x/9.)**2)*front
    points = v.copy()
    points[:,0] += mm*(3.1*bridge-.48*tip)
    points[:,1] += mm*1.55*bridge
    points[:,2] -= mm*.8*tip
    flush = bridge+.48*tip
    tint = c*(1.+flush[:,None]*[.069,-.042,-.053])
    previous = tailor.normals(v,f)
    smooth = unit(n+tailor.normals(points,f)-previous)
    o.buffers[i] = mat,points,w,uv,f,tint,smooth


def rolled_cap(o, shade):
    """Four wool panels, a folded edge and a small patch of fresh stitching."""
    mm = .001*o.k
    origin = np.mean(o.a.eye,axis=0)-[0.,74.*mm,0.]
    a = np.arange(112)*tau/112.
    rib = -.18 + .24*np.cos(8.*a-.11)
    pattern = np.array([
        # rise, width, depth, change across the brow, side, back
        [13.,75.,94.,23.,0.,0.], [12.,85.,104.,23.,0.,0.],
        [13.,90.,110.,23.,0.,0.], [18.,92.,113.,23.,0.,0.],
        [28.,92.,113.,22.,0.,0.], [36.,91.,112.,21.,0.,-1.],
        [40.,89.,111.,21.,0.,-1.], [41.,86.,109.,21.,0.,-1.],
        [37.,84.,107.,21.,0.,-1.], [44.,85.,108.,21.,0.,-1.],
        [55.,88.,108.,20.,-1.,-1.], [73.,86.,104.,17.,-3.,-2.],
        [93.,78.,93.,12.,-6.,-4.], [109.,69.,83.,8.,-9.,-6.],
        [121.,55.,68.,4.,-13.,-9.], [127.,35.,43.,1.,-18.,-12.],
        [128.,17.,21.,0.,-20.,-13.], [127.,.32,.36,0.,-21.,-14.]])
    h,b,d,rise,side,back = pattern.T[:,:,None]
    tension = np.cos(4.*a+h*.012)
    bulge = (1.5*np.sin(7.*a-.023*h)+1.15*np.cos(3.*a+.039*h)+rib
             +.93*tension)*ease(b/52.)
    bulge -= 1.31*np.cos(4.*a)**12*ease((h-41.)/28.)
    x = -(b+bulge)*np.sin(a)+side
    y = (d+bulge)*np.cos(a)+back
    z = h+rise*(np.cos(a)+.18*np.sin(a))+.27*bulge
    z -= 3.1*np.sin(a+.3)*ease((h-92.)/27.)*ease(b/17.)
    points = origin+mm*np.stack([x,y,z],-1)
    base = colour(shade)
    tint = base*(.89+.051*bulge+.035*np.sin(11.*a-.3*h))[...,None]
    tint[:8] *= [.74,.78,.82]
    tint[3] *= 1.17
    o.sheet('Homespun',points,'head',tint,tag='cap',scale=.286)
    for i in [2,6]:
        rim = points[i,np.arange(113)%112]
        o.tube('Homespun',rim,'head',mm*1.33,base*.68,n=6,tag='cap')
    for j in (14,42,70,98):
        path = points[8:,j]
        o.tube('Homespun',path,'head',mm*.81,base*.74,n=4,tag='cap')
    # This short repair crosses the folded band. Both threads sit just
    # outside the original surface and follow the wearer's head.
    for j in range(9,19):
        r = np.array([-np.sin(a[j]),np.cos(a[j]),0.])
        run = np.array([points[3,j],points[4,j],points[5,j+1]]) + r*(.88*mm)
        o.tube('Homespun',run,'head',mm*.64,o.band*.84,n=4,tag='cap')


def keeper(o):
    """A folded, punched belt with a copper-alloy ring and tongue."""
    from costume import panel, stitches
    grid,v,w,_ = panel(o,'girdle')
    mid = .5*(v[grid[2]]+v[grid[3]])
    weights = .5*(w[grid[2]]+w[grid[3]])
    groom.replace(o,'girdle','buckle')
    k = o.k
    mm = .001*k
    count = len(mid)-1
    az = np.linspace(0.,tau,count+1)
    outward = unit((mid-[0.,.021*k,0.])*[1.,1.,0.])
    z = np.array([-34.,-32.,-30.,-27.,-23.,-15.,-1.,9.,14.,17.,18.])
    r = np.array([4.,10.,14.,14.,12.,7.,3.,3.,5.,4.,-3.])
    p = mid[None] + mm*(outward[None]*r[:,None,None]+z[:,None,None]*[0.,0.,1.])
    p[:,:,2] += mm*(2.3*np.sin(az+.4)+.8*np.cos(4.*az))
    tone = np.array([.46,.67,.91,.82,.73,.84,.86,.71,.83,.93,.55])[:,None,None]
    tone = o.band*tone*(1.+.056*np.cos(7.*az+.16*z[:,None]))[:,:,None]
    o.sheet('Cobbler',p,weights[None],tone,cyclic=False,tag='waist')
    for i in (3,8):
        path = p[i]+1.21*mm*outward
        o.tube('Cobbler',path,weights,mm*1.37,o.leather*1.05,n=5,tag='waist')
        stitches(o,path[1:23],weights[1:23],o.band*1.02,'waist',.011)
    # The strap ends tucked into a loop to the side of the buckle.
    band = p[3:10,-17:]+mm*3.8*outward[-17:]
    band[0,:,2] += mm*3.
    band[:,0,2] += mm*np.linspace(8.,-8.,len(band))
    band[:,:2] -= mm*outward[None,-17:-15]*2.46
    o.sheet('Cobbler',band,weights[None,-17:],o.leather*1.19,cyclic=False,tag='waist')
    for i in (-13,-10,-7):
        at = band[2,i]+mm*.88*outward[i]
        o.bead('Cobbler',at,weights[i],mm*np.array([2.45,2.65,2.45]),o.leather*.184,n=8,m=5,tag='waist')
    for j in (-15,-5):
        path = band[:,j]+1.34*mm*outward[j]
        path[[0,-1]] -= mm*3.06*outward[j]
        o.tube('Cobbler',path,weights[j],mm*3.91,o.band*.70,n=6,flatten=1.34,tag='waist')
    center = p[5,0]+mm*np.array([0.,9.5,5.4])
    a = np.linspace(0.,tau,43)
    shape = np.stack([28.*np.cos(a),-2.*np.cos(a)-6.5*np.sin(a),19.*np.sin(a)],axis=-1)
    metal = colour(0xa57749)
    o.tube('CopperThin',center+mm*shape,weights[0],mm*3.28,metal,n=7,tag='waist')
    prong = np.array([[-28.,1.,0.],[-27.,6.,0.],[-9.,6.1,-1.],[11.,-2.,-2.]])
    o.tube('CopperThin',center+mm*prong,weights[0],mm*2.48,metal*.74,n=6,tag='waist')


def sleeves(o):
    """A dense upper sleeve over a lighter close-fitting undersleeve."""
    from costume import panel
    for which in range(2):
        index = o.pieces['sleeves'][which]
        mat,v,w,uv,f,c,n = o.buffers[index]
        grid,_,_,_ = panel(o,'sleeves',which)
        tint = c.copy()
        shade = np.array([.83,.77,.65])*colour(0xc4ae80)
        tint[grid[:19]] *= shade/np.maximum(o.dye,.001)
        tint[grid[:9]] = o.leather*(.89+.11*np.sin(1.7*np.arange(9)))[:,None,None]
        tint[grid[[3,5,18]]] = o.band
        o.buffers[index] = mat,v,w,uv,f,tint,n
        # Add the turned hem over the upper arm at a shallow angle.
        patch = grid[18:21]
        outer = v[patch]+n[patch]*np.array([.0028,.0042,.0021])[:,None,None]*o.k
        o.sheet('Homespun',outer,w[patch],o.dye*.87,cyclic=False,tag='cuff')
        o.tube('Homespun',outer[0],w[patch[0]],.0027*o.k,o.band*.71,n=5,tag='cuff')


def face_hair(o):
    """A broad auburn beard for Petros and silvered cheeks for Menas."""
    rng = np.random.default_rng(stonework.seedfor(o.name+' whiskers'))
    face = groom.Shell(o.buffers[o.pieces['visible'][0]])
    whiskers.beard(o,face,rng)
    whiskers.moustache(o,face,rng)
    origin = np.mean(o.a.eye,axis=0)
    mm = .001*o.k
    for key in o.pieces['beard']+o.pieces['moust']:
        mat,v,w,uv,f,c,n = o.buffers[key]
        p = v.copy()
        x,y,z = ((v-origin)/mm).T
        dye = c.copy()
        low = ease((-z-76.)/43.)
        if o.name=='petros':
            broad = ease((abs(x)-13.)/28.)
            p[:,0] -= mm*1.94*low*x/43.
            p[:,1] += mm*4.2*low
            p[:,2] -= mm*low*(6.6-4.7*broad+1.51*np.sin(.139*x)+.87*np.sin(.476*x))
            dye *= 1.+(.125*low+.077*np.sin(.19*x))[:,None]
        else:
            p[:,0] -= mm*low*6.5*x/47.
            p[:,2] -= mm*low*(13.3*ease((54.-abs(x))/51.)+.91*np.cos(.53*x+.3))
            silver = .26+.26*ease((abs(x)-14.)/27.)+.09*np.cos(.678*x+.21*z)
            dye = between(dye,colour(0xaba18d),silver)
        o.buffers[key] = mat,p,w,uv,f,dye,unit(n+tailor.normals(p,f)-tailor.normals(v,f))
    temples(o,face,rng)


def temples(o,face,rng):
    """Link the cap hair to the beard with fine, asymmetric sideburns."""
    origin = np.mean(o.a.eye,axis=0)
    mm = .001*o.k
    for _,g in LR:
        amount = 178 if o.name=='petros' else 112
        t = np.linspace(0.,1.,6)[None,:]
        root = rng.uniform(-18.,24.,(amount,1))
        z = root-t*rng.uniform(6.,18.,(amount,1))
        lift = np.sin(pi*t)
        depth = rng.normal(-50.4,3.7,(amount,1))
        y = (depth+2.7*np.sin(z*.143+g*1.2)+1.7*np.cos(t*6.+root)
             +.14*(-z-4.)).clip(-62.,-37.)
        ray = origin+mm*np.stack([np.full_like(z,117.*g),y,z],-1)
        p,w,n,uv = face.sample(ray,[-g,0.,0.])
        groom.shade(o,uv,.59,1.79)
        p += mm*n*(.027+lift*rng.uniform(.33,1.71,(amount,1)))[...,None]
        radius = rng.uniform(.145,.54,(amount,1))*(.12+.92*lift)
        dye = o.hair*rng.uniform(.88,1.95,(amount,1))
        if o.name=='changer':
            dye = between(dye,colour(0xbca888),rng.uniform(.13,.69,amount))
        groom.strands(o,'beard',p,w,n,radius,dye[:,None])
        # A few days of untidy growth above the trimmed cheek line.
        a = rng.uniform(.43,1.40,(amount,1))
        edge = np.interp(a,[.43,.54,.73,.94,1.23,1.40],[-65.,-62.,-58.,-52.,-40.,-29.])
        z = edge+rng.uniform(-1.,7.,(amount,1))-t*rng.uniform(1.71,6.33,(amount,1))
        az = g*a+.008*np.sin(t*pi+root)
        outward = np.stack([np.sin(az),np.cos(az),0.*az],axis=-1)
        ray = origin+mm*(np.stack([0.*z,0.*z-53.,z],axis=-1)+137.*outward)
        p,w,n,uv = face.sample(ray,-outward)
        p += mm*n*(.13+.46*t+.18*lift)[...,None]
        groom.shade(o,uv,.117,1.09)
        radius = rng.uniform(.084,.23,(amount,1))*(1.-.86*t)
        groom.strands(o,'beard',p,w,n,radius,dye[:,None])


def closing(o):
    """A faced opening from neck to sternum with three looped ties."""
    from costume import panel, stitches
    grid,v,w,n = panel(o,'tunic')
    count = grid.shape[1]-1
    band = grid[-10:-3,np.arange(-2,3)%count]
    points = v[band].copy()
    normal = n[band]
    weights = w[band]
    mm = .001*o.k
    points += mm*(2.9*normal + [0.,.8,.3])
    tint = np.array([.54,.84,.61,.84,.54])[None,:,None]*o.dye
    o.sheet('Homespun',points,weights,np.broadcast_to(tint,points.shape),cyclic=False,tag='facing')
    for j in [0,2,4]:
        seam = points[:,j] + normal[:,j]*.64*mm
        o.tube('Homespun',seam,weights[:,j],mm*(1.34 if j==2 else .76),
               o.dye*.49,n=5,tag='facing')
        if j!=2:
            stitches(o,seam,weights[:,j],o.dye*1.44,'facing',.0045)
    for i,t in [(0,.32),(0,.84),(1,.38)]:
        row = between(points[i],points[i+1],t)
        anchor = between(weights[i],weights[i+1],t)
        width = np.linspace(0.,1.,15)
        for sign in (1,-1):
            path = between(row[1],row[3],width)
            path[:,1] += mm*(.52+3.*np.sin(pi*width))
            path[:,2] += mm*sign*(.42+3.3*np.sin(pi*width))
            path[:,1] -= mm*sign*.5
            wt = between(anchor[1],anchor[3],width)
            o.tube('Homespun',path,wt,mm*.93,o.band*.79,n=4,tag='facing')
        center = row[2]+[0.,.0053*o.k,.0]
        o.bead('Cobbler',center,anchor[2],mm*np.array([6.2,3.8,4.1]),o.leather*1.19,n=12,m=7,tag='facing')


def dress(o,tone):
    """Finish the costume after fitting the standard skin, hair and sleeves."""
    if o.name=='petros':
        rolled_cap(o,tone['accent'])
        keeper(o)
        sleeves(o)
        closing(o)
        face_hair(o)
    elif o.name=='changer':
        market_cloth.changer(o,tone['accent'])
        face_hair(o)
    elif o.name=='maria':
        market_cloth.maria(o,tone['accent'])
