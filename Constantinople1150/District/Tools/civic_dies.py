"""Thresholds in the campaign. See Docs/FirstHillRelief.md.

Mathematical carving patterns on weathered timber and metal. The geometry
and the dies share a local frame. The work is original and interpretive.
"""
from math import tau
from pathlib import Path

import numpy as np

from regional_plaster import _field
from stonework import digest,seedfor
import chasing
import vestibule_dies as west
from chasing import Plate,outputs,ramp,mix
from vestibule_dies import bead,cable,boss

SIZES={'WaterOak':(1.932,1.792),'Cypress':(1.521,.491),'GraveWood':(.48,1.81),
       'Tread':(2.73,2.73),'Rosette':(.492,.492),'Chalke':(.862,.862),
       'Peacock':(.72,.72),'Water':(.632,.632),'Laurel':(.625,.625)}


def stamp():
    import regional_plaster
    return digest(b''.join(Path(m.__file__).read_bytes() for m in
                          (chasing,west,regional_plaster)))[:16]


def timber(key,n):
    oak=key=='WaterOak'
    rng=np.random.default_rng(seedfor(key+' sunk lines'))
    u,v,g=_field(rng,n)
    width,height=SIZES[key]
    rough=key=='GraveWood'
    count=12 if oak else 1 if rough else 6
    # Adzed boards have their own grain and knots. The joints on the
    # waterworks door are separate real boards and need no painted joints.
    i=np.clip((u*count).astype('i'),0,count-1)
    x=u*count-i-.5
    kn=rng.random((count,3),dtype='f')[i]
    dx=x+.61*(kn[:,:,1]-.5)
    dy=((v-kn[:,:,0]+.5)%1.-.5)*(count*height/width)
    r=np.hypot(dx+.04*g(17,4)+.13*dy,dy*.591)
    knot=np.exp(-r*7.58)*(kn[:,:,2]>.52)
    twist=g(13,5)*.024+g(33,8)*.0068
    grain=u*count+twist+.47*knot*np.sign(dx)*r
    rings=(.5+.5*np.sin(tau*((13 if oak else 16)*grain+.24*g(47,7))))**3
    fibre=g(691,61)*.64+g(371,32)*.55
    knotline=knot*np.cos(86*r)
    stain=g(21,11)+.4*g(51,20)+.42*fibre
    cleft=ramp((g(202,16)+.46*fibre-1.83)*3.4)
    gloss=ramp((.24-np.hypot((u-.5)*1.83,v-.416))*6.1) if oak else 0.
    foot=ramp((v-.58+.047*stain)*3.8)*ramp((1.-v)*130) if oak else 0.
    seam=0 if oak or rough else ramp((abs(x)-.477+.002*stain)*61.)
    h=(.23*fibre+.37*twist+.48*g(37,12)-.37*rings-1.42*cleft+1.47*knotline)
    if rough:h*=.43
    h-=3.76*seam
    light=rng.uniform(-14,14,count).astype('f')[i]+7.9*fibre+4.11*stain+17*knotline
    if rough:
        cut=np.zeros_like(h)
        body=mix(np.array([116,91,74],'f'),np.array([71,79,77],'f'),ramp(.36+.26*stain))
    elif oak:
        # Two currents meet below the paired handles. A very shallow
        # incised water mark runs across the staves but not over the iron.
        a=u-.5
        d=v-.655+.023*np.sin(tau*a*6)
        cut=np.maximum(cable(d-.017,.0037),cable(d+.017,.0037))
        cut*=ramp((.426-abs(a))*28)
        body=mix(np.array([130,92,58],'f'),np.array([92,97,84],'f'),
                 ramp(.19+.236*stain+.42*foot-.52*gloss))
        light+=gloss*29-foot*16
    else:
        # A shallow, continuous cypress frieze on each of the two small
        # panel registers. Chip-carved olives and incised crossing stems.
        xx=(u-.5)*width
        yy=(v-.5)*height
        a=u*tau*4
        cut=cable(abs(yy)-.112*abs(np.sin(a)),.0091)
        for wave in (-1,1):
            turn=a+wave*.034
            cut+=.78*cable(yy-wave*.126*np.sin(turn),.0041)
        buds=np.hypot(((u+.0625)% .125-.0625)*width,yy)
        cut=np.maximum(cut,.7*cable(buds-.028,.006))
        cut+=cable(abs(yy)-.163,.006)+cable(abs(yy)-.185,.0046)
        cut*=ramp((.749-abs(xx))*40.)
        body=mix(np.array([97,78,61],'f'),np.array([68,77,70],'f'),ramp(.31+.28*stain))
    light-=34.*cut+32*cleft+11.1*rings+38.*seam
    rgb=body+light[...,None]
    h-=3.27*cut
    rough=173.+14.*fibre+9.2*rings+15*cut-46.*gloss
    return outputs(rgb,h,248-45*cut-64*seam-52*cleft,rough,np.zeros_like(h),SIZES[key])


def tread(n):
    # Grey-white marble. A diagonal bedding plane cuts through the tile
    # periodically. Intermittent veins, pitting and tiny tooling strokes
    # sit under the broader almost-smooth polish of the court traffic.
    rng=np.random.default_rng(511870)
    u,v,g=_field(rng,n)
    cut=g(8,12)
    cloud=.61*g(4,6)+.31*g(17)+.17*g(48)
    salt=g(391)
    plane=u+v*2+.043*cloud+.013*cut+.006*g(44)
    seam=np.sin(plane*tau)
    smoke=ramp(.57-seam*.55+cloud*.22)
    lamina=ramp((np.sin(tau*(5*plane+.11*g(12)))+.36*g(27)-.38)*1.47)*smoke
    vein=ramp((.041-abs(seam+.17*cut))/.055)*ramp(cloud+.25)
    pits=ramp((salt+.45*g(145)-1.94)*3.2)
    quartz=ramp((salt-.98)*2.4)*.73
    body=mix(np.array([198,196,184],'f'),np.array([154,158,157],'f'),smoke)
    rgb=body+(6*cloud+2.72*salt-18*lamina-23*vein-25*pits+5*quartz)[...,None]
    h=.51*cloud+.34*cut-.741*vein-2.28*pits+.23*salt+.136*quartz
    return outputs(rgb,h,248-34*pits,128+18*cloud+14*lamina+22*pits+5*salt,
                   np.zeros_like(h),SIZES['Tread'])


def rosette(n):
    p=Plate(n,.492,4353)
    x=(p.u-.5)*2
    y=(p.v-.5)*2
    r=np.hypot(x,y)
    p.add(boss(x*1.45,y*1.45,12),4.4,True)
    p.add(cable(r-.773,.036)+cable(r-.935,.034),2.46,True)
    a=(np.arctan2(y,x)*36/tau+.5)%1.-.5
    p.add(bead(a*.147,r-.851,.051),3.56,True)
    return p.finish('Salt')


def bands(key,n):
    p=Plate(n,SIZES[key],7716 if key=='Water' else 4792)
    u=p.u
    y=(p.v*4%1.-.5)*2
    j=(p.v*4).astype('i')
    p.add(cable(abs(y)-.842,.048),2.38,True)
    p.add(cable(abs(y)-.726,.032),-.89)
    if key=='Water':
        # Breaking waves, twin-strand ironwork, chased silver currents and
        # angular chevrons for the sheltered face of the crypt's iron work.
        wave=tau*(u*3)
        line=cable(y-.442*np.sin(wave),.102)
        back=cable(y+.442*np.sin(wave),.102)
        p.add((j==0)*np.maximum(line,back),3.88,True)
        p.add((j==0)*bead(((u% (1/6))*6-.5)*2,y,.179),3.48,True)
        a=tau*u*4
        p.add((j==1)*cable(y-.345*np.sin(a),.159),1.84,True)
        p.add((j==1)*cable(y+.335*np.sin(a),.099),-1.46)
        p.silver((j==2)*np.clip(cable(y-.29*np.sin(a),.083)+
                           cable(y-.168-.29*np.sin(a),.039),0,1),-.62)
        tooth=abs((u*7%1.)*2-1.)
        p.add((j==3)*cable(abs(y)-.146-.39*tooth,.083),1.76,True)
        return p.finish('Salt')
    # Each leaf grows from the centre of the strand. Etched veins and
    # bead-like fruit survive at the scale of the lower bronze wreath.
    t=(u*5)%1.
    for side in (-1,1):
        y0=y*side
        for shift in (-1.,0.,1.):
            xi=t+shift
            main=(xi-.5)*1.51+(y0-.342)*1.17
            minor=(y0-.342)*4.07-(xi-.5)*1.92
            leaf=np.sqrt(np.maximum(0.,1.-main*main-minor*minor))
            p.add(leaf*(1.-.31*cable(minor,.118)),3.16,True)
    p.add(cable(y,.062),2.13,True)
    p.add(bead(((t+.5)%1.-.5)*2,y,.104),2.51,True)
    return p.finish('Vermeil')


def plaquette(key,n):
    p=Plate(n,SIZES[key],888 if key=='Chalke' else 237)
    x,y=(p.u-.5)*2,(p.v-.5)*2
    r=np.hypot(x,y)
    edge=abs(x)+abs(y)
    p.add(cable(edge-.927,.018)+cable(edge-.756,.016),3.11,True)
    p.add(cable(edge-.701,.013),-1.61)
    line=((x*11+.5)%1.-.5)/11
    p.add(bead(line,edge-.838,.031),3.75,True)
    if key=='Chalke':
        # Palmettes around the actual forged central stud. Fine thrown
        # tendrils finish in each of the four corners of the lozenge.
        axis=np.maximum(abs(x),abs(y))
        across=np.minimum(abs(x),abs(y))
        a=np.arctan2(across,axis)
        p.add(np.clip(boss(x*2.38,y*2.38,16),0,1),5.41,True)
        p.add(cable(r-.439,.018),2.36,True)
        for j in range(3):
            u=axis-.414
            length=.242-.039*j
            v=across-.046*j-u*.099*j
            leaf=np.maximum(0.,1.-((u-length*.5)/(length*.5))**2-(v/.033)**2)
            p.add(np.sqrt(leaf),4.3-j*.48,True)
        p.add(bead(a*.224-.122,r-.462,.021),3.21,True)
        return p.finish('Plate')
    # Peacock-tail eyes alternate with a silver wave in the hall. This is
    # a decorative reference to the silk canopy, not a reconstructed emblem.
    p.add(cable(r-.459,.022)+cable(r-.398,.018),3.53,True)
    p.silver(cable(r-.488-.026*np.sin(12*np.arctan2(y,x)),.011),-.78)
    for j in range(4):
        f=np.abs(x)-.263
        g=np.abs(y)
        angle=j*.5235988
        m=f*np.cos(angle)+g*np.sin(angle)
        d=g*np.cos(angle)-f*np.sin(angle)
        limb=bead(m-.106,d*1.59,.104)
        p.add(limb,2.33,True)
    axis=np.maximum(abs(x),abs(y))
    shift=np.minimum(abs(x),abs(y))
    eye=np.hypot((axis-.605)*.782,shift)
    p.add(cable(eye-.066,.016),2.31,True)
    p.add(bead(eye,0,.041),2.55)
    p.add(cable(edge-.84,.021),-.914)
    return p.finish('Niello')


def make(request,n):
    key,_stamp=request
    if key in ('WaterOak','Cypress','GraveWood'):return timber(key,n)
    if key=='Tread':return tread(n)
    if key=='Rosette':return rosette(n)
    if key in ('Chalke','Peacock'):return plaquette(key,n)
    if key in ('Water','Laurel'):return bands(key,n)
    raise KeyError(key)
