"""Surface studies for walking the three eastern wards on First Hill.

These are invented finishes, not identified pavements. Work in metres. The
colour, DirectX normal and packed occlusion/roughness/metallic images all
describe the same chips, joints and aggregate. No image sources are needed.
"""
import numpy as np
import cv2

# repeat in metres, course count, slab count, dry bed sRGB, dressed stone
# sRGB endpoints and a third hue mixed into individual courses.
STREETS={
    'Porters': (3.84,19,12,(72,74,66),(109,121,122),(167,159,142),(153,130,109)),
    'Dyers':   (6.19,37,20,(95,83,67),(123,101,84),(173,151,123),(151,150,126)),
    'Cypress': (4.80,11, 7,(75,71,54),(130,131,120),(188,180,157),(121,136,130)),
}


def ramp(x):
    t=np.clip(x,0.,1.)
    return t*t*(3.-2.*t)


def mix(a,b,t):
    return a+(b-a)*t[...,None]


def noise(n,cells,rng):
    """Bicubic random field sampled on a torus, including the derivatives."""
    g=rng.standard_normal((cells,cells),dtype='f')
    t=(np.arange(n,dtype='f')+.5)*(cells/n)
    return cv2.remap(g,*np.meshgrid(t,t),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)


def relief(rgb,mm,n,metres,ao,rough):
    # Millimetres of physical relief, downsampled over a finite pixel.
    scale=n/(2000.*metres)
    dx=(np.roll(mm,1,axis=1)-np.roll(mm,-1,axis=1))*scale
    dy=(np.roll(mm,1,axis=0)-np.roll(mm,-1,axis=0))*scale
    nrm=np.dstack([dx,dy,np.ones_like(mm)])
    nrm*=127.5/np.sqrt(1.+dx*dx+dy*dy)[...,None]
    arm=np.dstack([ao,rough,np.zeros_like(rough)])
    return (np.uint8(np.clip(rgb+.5,2,245)),np.uint8(np.clip(128.+nrm,0,255)),
            np.uint8(np.clip(arm+.5,0,255)),(metres,metres))


def cuts(u,v,rng,nx,ny,metres,key):
    # The masons vary each course and reset the head joints at every row.
    h=rng.uniform(.81,1.25,ny).astype('f')
    if key=='Dyers':
        h[[2,7,16,20,32]]*=1.28
    h/=h.sum()
    row=np.r_[np.float32(0.),np.cumsum(h)]
    row[-1]=1.
    j=np.searchsorted(row,v,side='right')-1
    lo=v-row[j]
    dy=np.minimum(lo,h[j]-lo)
    w=rng.uniform(.61,1.44,(ny,nx)).astype('f')
    w/=w.sum(axis=1)[:,None]
    shift=rng.random(ny,dtype='f')
    t=(u+shift[j])%1.+j.astype('f')
    joins=(np.arange(ny,dtype='f')[:,None]+np.cumsum(w,axis=1))
    joins[:,-1]=np.arange(1,ny+1,dtype='f')
    left=np.r_[np.float32(0.),joins.ravel()[:-1]]
    k=np.minimum(len(left)-1,np.searchsorted(joins.ravel(),t,side='right')).astype('i')
    x=t-left[k]
    dx=np.minimum(x,w.ravel()[k]-x)
    if key=='Cypress':
        # Split a few flags diagonally and bed the pieces independently.
        split,slant,pos=rng.random((3,nx*ny),dtype='f')[:,k]
        crack=x-w.ravel()[k]*(.32+.36*pos)+(.5-slant)*(lo-.5*h[j])
        split=split>.71
        dx=np.where(split,np.minimum(dx,np.abs(crack)+.005/metres),dx)
        k=k+nx*ny*((crack>0.)&split)
    return dx*metres,dy*metres,k,j


def make(key,n):
    metres,ny,nx,earth,light,dark,accent=STREETS[key]
    rng=np.random.default_rng(11500100+ny)
    f=lambda cells:noise(n,cells,rng)
    rnd=lambda size:rng.random(size,dtype='f')
    large=f(4)
    mid=f(15)
    cloud=f(45)
    grit=f(n//5)
    sand=rng.standard_normal((n,n),dtype='f')
    u,v=np.meshgrid(*[(np.arange(n,dtype='f')+.5)/n]*2)
    bend={'Cypress':.014,'Dyers':.019}.get(key,.006)
    u=(u+(f(9)*bend+f(44)*.0024+grit*.00086)/metres)%1.
    v=(v+(f(7)*bend*.73+f(42)*.0028+f(208)*.0015)/metres)%1.
    x,y,block,course=cuts(u,v,rng,nx,ny,metres,key)
    size=2*nx*ny
    var=rnd((7,size))
    margin=.004+.004*var[0,block]
    radius=(.019 if key=='Porters' else .011)+.01*var[2,block]
    corner=np.hypot(np.maximum(0.,radius-x),np.maximum(0.,radius-y))
    gap=np.where(corner>0.,radius-corner,np.minimum(x,y))-margin
    grit2=f(133)
    chips=ramp((grit2+.38*cloud-1.03)*1.8)
    gap+=.0015*grit+.00056*sand-.009*chips
    top=ramp((gap+.0028)/.0065)
    bevel=ramp((gap+.004)/(.013+var[1,block]*.012))
    rim=top*(1.-bevel)
    shade=var[3,block]
    rgb=mix(np.array(light,'f'),np.array(dark,'f'),shade)
    if key=='Dyers':
        # Broken groups of replacement stone, never a repeating ruler line
        # across a whole courtyard. Let the courses wander with the bedding.
        repair=var[4,block]+.12*large+.126*mid+.054*cloud
        alternate=.07+.59*ramp(3.6*(repair-.578))
    else:
        alternate=.59*(var[4,block]>.82)
    rgb=mix(rgb,np.array(accent,'f'),alternate)
    vein=ramp((.091-abs(f(11)+.25*f(37)+.077*grit2))*11.)
    pit=ramp((sand+.8*grit-2.06)*1.38)
    dapple=.52*large+.42*mid+.28*cloud
    chips*=1.-ramp(gap/.031)
    # Scuff/water marks follow hollows within the stones.
    worn=.41*dapple+.46*grit2+.28*grit
    damp=ramp((.24 if key=='Porters' else .055)-dapple*.85+.42*(1.-bevel))
    rgb=mix(np.array(earth,'f'),rgb,top)
    rgb+=(12*dapple+3.5*cloud+6.4*grit2+4.*grit+4.6*sand+6.4*rim+
          11.*vein-23.*pit-13.*chips-16.*damp)[...,None]

    green=ramp(.2+1.2*mid+.69*cloud+.52*grit+.43*sand)*ramp(1.-gap/.034)
    if key=='Cypress':
        rgb=mix(rgb,np.array([79.,92.,48.],'f')+(
            10*grit+11*sand+15*cloud)[...,None],green*.79)
    elif key=='Porters':
        rgb=mix(rgb,np.array([58.,83.,74.],'f')+(7*grit+8*sand)[...,None],green*.51)
    else:
        # Wash settles in porous beds. Retain raw clay patches in the high spots.
        dye=ramp((.07-large-.75*mid+.21*grit)*.85)*(.096+.34*(1.-bevel))
        rgb=mix(rgb,np.array([56.,77.,97.],'f')+(7*grit+5*sand)[...,None],dye)
    grain=ramp((grit+.43*sand-1.26)*2.)*(1.-top)
    rgb+=(grain*49)[...,None]
    mm=(8.6+3*var[5,block])*bevel+2.1*top+1.32*grain-.79*pit-.91*chips
    mm+=.19*sand+.32*grit+.41*grit2+.69*cloud+.55*worn
    ao=180+74*bevel+12*rim+15*grain-19*pit-5*chips-4*grit
    rough=(178 if key!='Cypress' else 201)+25*var[6,block]+16*grit2+9*sand
    rough+=21*(1.-bevel)-damp*(95 if key=='Porters' else 59)-8*rim
    return relief(rgb,mm,n,metres,ao,rough)
