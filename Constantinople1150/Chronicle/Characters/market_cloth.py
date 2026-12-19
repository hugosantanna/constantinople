"""Work clothes for Menas at the exchange and Maria at the washhouse.

Fictional work clothes with restrained edging. Use the same skin weights
as the underlying tunic to keep the facing aligned in a long stride.
"""
from __future__ import annotations

from math import pi, tau

import numpy as np

from kit import LR, between, colour, ease, unit
from occupations import cuff
from tailoring import kerchief_fit


def folded_edge(o,grid,v,w,n,dye,side):
    """A turned facing caught down with a narrow chain of lozenges."""
    from costume import stitches
    mm = .001*o.k
    count = grid.shape[1]-1
    # Interrupt it beneath the leather belt, including the loop of fabric
    # that turns back over the top of the girdle.
    for rows in (grid[:-17],grid[-13:-3]):
        columns = np.arange(2,6) if side>0 else np.arange(-5,-1)
        patch = rows[:,columns%count]
        wt = w[patch]
        rise = np.array([1.4,3.7,4.5,1.8]) if side>0 else np.array([1.8,4.5,3.7,1.4])
        path = v[patch]+mm*n[patch]*rise[None,:,None]
        shade = np.broadcast_to(dye,path.shape).copy()
        shade[:,[1,2]] = o.leather*.96
        shade *= (1.+.083*np.cos(np.arange(len(shade))*3.1))[:,None,None]
        o.sheet('Homespun',path,wt,shade,cyclic=False,tag='facing',scale=.16)
        for i in [0,3]:
            edge = path[:,i]+mm*.84*n[patch[:,i]]
            o.tube('Brocade',edge,wt[:,i],mm*.86,o.band*.78,n=4,tag='facing')
            stitches(o,edge+mm*.96*n[patch[:,i]],wt[:,i],o.band,'facing',.0081)
        # Carry the embroidery through the folds by distance along the seam.
        middle = path[:,1:3].mean(1)
        distance = np.r_[0.,np.cumsum(np.linalg.norm(np.diff(middle,axis=0),axis=1))]
        repeat = max(1,round(distance[-1]/(.031*o.k)))
        u = np.linspace(0.,repeat,repeat*6+1)
        row = np.interp(u*distance[-1]/repeat,distance,np.arange(len(path)))
        a = np.minimum(np.floor(row).astype(int),len(rows)-2)
        def at(x):
            return between(x[a],x[a+1],row-a)
        t = .49-.42*np.abs(2.*(u%1.)-1.)
        for g in (1,-1):
            f = .5+g*(t-.064)
            curve = between(at(path[:,1]),at(path[:,2]),f)
            curve += mm*1.21*at(n[patch[:,1]])
            anchor = between(at(wt[:,1]),at(wt[:,2]),f)
            o.tube('Brocade',curve,anchor,mm*1.21,o.band*.88,n=4,tag='facing')


def changer(o,accent):
    from costume import panel
    evergreen = colour(accent)
    for tag in ('tunic','sleeves'):
        for which,idx in enumerate(o.pieces[tag]):
            material,v,w,uv,f,c,n = o.buffers[idx]
            grid,_,_,_ = panel(o,tag,which)
            tint = c.copy()
            if tag=='tunic':
                # Preserve the underlying brick-coloured robe in the opening.
                selected = grid[8:-4,3:-3]
                tint[selected] *= evergreen/np.maximum(1.e-5,o.dye)
                tint[grid[[3,4,6,8]]] = evergreen
                tint[grid[-4]] = o.leather*.84
                tint[grid[-3]] = o.band*.93
                tint[grid[-2:]] = o.dye
            else:
                selected = grid[8:]
                tint[selected] *= evergreen/np.maximum(1.e-5,o.dye)
                tint[grid[[2,6]]] = o.dye*.78
                tint[grid[[3,5,7]]] = o.band*.76
            o.buffers[idx] = material,v,w,uv,f,tint,n
    grid,v,w,n = panel(o,'tunic')
    for _,g in LR:
        folded_edge(o,grid,v,w,n,evergreen,g)


def headcloth(o,accent):
    """Wrap the loose corners into a twist, high and clear of the wash."""
    k = o.k
    eye = np.mean(o.a.eye,axis=0)
    natural = colour(accent)
    linen = natural*np.array([.74,.86,1.11])
    a = np.linspace(-pi,pi,137)[None,:]
    rise = np.linspace(0.,1.,39)[:,None]
    q = np.sin(rise*.49994*pi)
    neck = ((1.-np.cos(a))/2.)**1.1
    side = np.sin(a)
    wave = .0021*np.cos(17.*a+6.3*rise)+.0016*np.sin(22.*a-6.*rise)
    # The longest edge gathers around the hairline. Raise the centre of one
    # side to give the two temples a different number of exposed curls.
    hem = .041-.153*neck+.011*side+.012*np.sin(2.6*a+.56)*(1.-neck)
    x = -(.096+wave+.008*neck)*side*np.cos(rise*.49994*pi)-.009*q
    y = -.074-.024*q+(.116+.013*neck+wave)*np.cos(a)*np.cos(rise*.49994*pi)
    z = (hem-.005*side)*(1.-q)+(.116+.57*wave*(1.-q*q))*q
    p = kerchief_fit(o,eye+k*np.stack([x,y,z],-1))
    centre = eye+k*np.array([0.,-.077,.018])
    radial = unit(p-centre)
    # A new skull shape can push a tuft through the upper brim. Trace the
    # clearance on this actual head, and let the knit band follow the result.
    inner = o.cast(centre,radial)
    clearance = k*(.009+.006*ease((rise-.16)/.24)+.47*wave*(1.-q))
    gap = inner+clearance-np.linalg.norm(p-centre,axis=-1)
    p += radial*np.maximum(.0026*k,np.minimum(.029*k,gap))[...,None]
    o.sheet('Homespun',p,'head',linen*(.89+19.*wave)[...,None],
            cyclic=False,scale=.2,tag='kerchief')
    # Wind a narrower second strip over the first. The overlap and fold
    # run in diagonally opposite directions and end behind her right ear.
    t = np.linspace(0.,1.,21)[:,None]
    band = .71+1.14*np.sin(2.*a-.61)+.39*np.sin(a+1.04)+t*(6.8+1.33*side)
    band += 2.74*neck
    band = np.clip(band,.06,18.)
    row = np.floor(band).astype(int)
    col = np.arange(len(a[0]))
    base = between(p[row,col],p[row+1,col],band-row)
    normal = unit(base-eye+k*np.array([0.,.077,-.018]))
    billow = .0051+.0028*np.cos(17.*t+1.9*np.sin(a+t))+.00079*np.sin(31.*t-4.*a)
    outer = base+normal*k*billow[...,None]
    edge = linen*(.77+47.*billow)[...,None]
    edge[[3,4,16]] = o.dye*1.29
    edge[[2,5,15,17]] = o.band*.91
    o.sheet('Homespun',outer,'head',edge,cyclic=False,scale=.22,tag='kerchief')
    for j in [0,4,16,-1]:
        o.tube('Homespun',outer[j],'head',k*.00148,
               o.dye if j in (4,16) else linen*.69,n=5,tag='kerchief')
    # Tuck the ends into a compact knot with three visible folds.
    anchor = eye+k*np.array([-.042,-.185,-.026])
    u = np.linspace(-pi,pi,58,endpoint=False)[None,:]
    h = np.linspace(-.499*pi,.499*pi,18)[:,None]
    r = np.cos(h)*(.037+.0026*np.sin(11.*u+6.*h)+.0031*np.sin(7.*u))
    knot = np.stack([r*np.cos(u),r*1.39*np.sin(u),.057*np.sin(h)+.013*r],axis=-1)
    o.sheet('Homespun',anchor+k*knot,'head',linen*.77,tag='kerchief',scale=.189)
    for j in range(3):
        f = np.linspace(-.9,1.47*pi,37)
        xyz = np.stack([.038*np.cos(f),.053*np.sin(f),.016*(j-1)+.0061*np.cos(f+j)],-1)
        o.tube('Homespun',anchor+k*xyz,'head',.0051*k,linen*(.66+.09*j),n=8,tag='kerchief')


def maria(o,accent):
    """A pale, narrow band on the plum sleeve is the witness's clue."""
    headcloth(o,accent)
    cuff(o,accent)
    from costume import panel
    for which,idx in enumerate(o.pieces['sleeves']):
        m,v,w,uv,f,c,n = o.buffers[idx]
        grid,_,_,_ = panel(o,'sleeves',which)
        tint = c.copy()
        tint[grid[:3]] = o.dye*.72
        tint[grid[6:9]] = o.dye*.82
        tint[grid[[3,5]]] = colour(accent)*.87
        tint[grid[4]] = colour(accent)*1.11
        o.buffers[idx] = m,v,w,uv,f,tint,n
    # Wet work darkens the creases at both cuffs.
    for idx in o.pieces['cuff'][:-4]:
        m,v,w,uv,f,c,n = o.buffers[idx]
        o.buffers[idx] = m,v,w,uv,f,np.broadcast_to(o.dye*.74,c.shape),n
