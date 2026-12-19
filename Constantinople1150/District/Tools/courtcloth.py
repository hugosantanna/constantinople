"""Gathered curtains. New cut and trim, same repeat as the Zeuxippos looms.

UV follows the flat textile before pleating. The tie can be drawn to either
jamb. Leave the opening on the outside of the fold, clear of the door leaf.
"""
from mason import *
from math import exp

def hanging(p,x,y,z,width,drop,pattern=0,side=0,folds=7,seed=59):
    f=p.sub(x,y,z)
    n=folds*9
    w=width
    curved=side!=0
    hem=min(.048,.072/w)
    casing=min(.051,.147/drop)
    accent='Indigo' if pattern in (0,3) else 'Cinnabar'
    repeat=max(1,round(width/.92))
    rows=max(1,round(drop*repeat/width))
    def pt(u,t):
        angle=tau*u*folds+t*.331+.096*sin(seed*.29+u*13.+t*4.22)
        drawn=exp(-((t-.638)/.249)**2) if curved else 0.
        bunch=1.-.617*drawn
        # The lower hem swings outward very slightly below the tie.
        drift=(.297*drawn+.133*sin(t*1.83)+.048*t)*side
        drape=(.043+.028*t)*(1.-cos(angle))*.5
        return (w*((u-.5)*bunch+drift)+.018*t*sin(t*4.1+8.6*u),
                min(.147,w*.049)*(sin(angle)+.144*sin(2.*angle-.144))*(bunch+.31*t)+.085*t*t-.021*t,
                -t*drop-drape-.019*(1.-cos(tau*u))*(t+.224)-.018*t*sin(angle+1.168))
    xs=sorted({0.,hem*.37,hem*.63,hem,1.-hem,1.-hem*.63,1.-hem*.37,1.}|
              {hem+(1.-2.*hem)*i/n for i in range(1,n)})
    ys=sorted({0.,.23*casing,casing,1.-2.36*casing,1.-2.07*casing,1.-.9*casing,1.-.6*casing,1.}|
              {casing+(1.-3.36*casing)*j/33 for j in range(1,33)})
    for i,(u,v) in enumerate(zip(xs,xs[1:])):
        for j,(s,t) in enumerate(zip(ys,ys[1:])):
            ss=(s+t)/2.
            if min(i,len(xs)-2-i)<3:
                mat=accent if i in (1,len(xs)-3) else 'Saffron'
            elif ss<casing*.23 or ss>1.-.6*casing:mat='Saffron'
            elif ss<casing or ss>1.-2.36*casing:
                mat=accent if 1.-2.07*casing<ss<1.-.9*casing else 'Flax'
            else:mat='Samite'+str(pattern)
            corners=[(u,s),(v,s),(v,t),(u,t)]
            uv=[((a-hem)*repeat/(1.-2.*hem),(b-casing)*rows/(1.-3.36*casing)) for a,b in corners]
            f.face(mat,[pt(a,b) for a,b in corners],.931,uv=uv)
    f.rod('Bronze',(-w*.5-.138,.02,.062),(w*.5+.138,.02,.062),.037,n=11)
    for g in (-1,1):
        f.round('Gilt',g*(w*.5+.148),.021,-.01,.081,.16,n=10)
        f.rod('Iron',(g*w*.475,.017,.063),(g*w*.475,-.558,.167),.031,n=7)
    for i in range(folds+1):
        xx,yy,zz=pt(i/folds,0.)
        a=f.sub(xx,.015,.034,a=90)
        a.arch('BronzeEdge',0,0,0,.074,.036,.019,n=8,span=358)
        f.rod('Saffron',(xx,yy,zz-.072),(xx,.016,.012),.019,n=6)
    for i in range(round(w/.031)):
        b=pt((i+.5)/round(w/.031),1.)
        f.rod('Flax' if i%3 else 'Saffron',b,plus(b,(.003,.007,-.114+.013*sin(i*.918))),.008,n=5,end=.47)
    if curved:
        a,b=pt(0,.638),pt(1,.638)
        for i in range(4):
            c=f.sub((a[0]+b[0])*.5,.023,a[2]+.023*i)
            for j in range(24):
                def cord(k):
                    t=tau*k/24.
                    return (.21*w*cos(t),.129*sin(t),-.072*max(sin(t),0.))
                c.rod('Saffron',cord(j),cord(j+1),.015,n=6)
        for k in (0,1):
            xx=(a[0]+b[0])*.5+side*(.09+.079*k)
            end=(xx,.213,a[2]-.411-.216*k)
            f.rod('Saffron',(xx,.141,a[2]),end,.021,n=7)
            f.round('Gilt',end[0],end[1],end[2]-.061,.061,.096,n=10)
            f.drum('Saffron',end[0],end[1],end[2]-.249,.076,.201,n=11,top=.036)
    p.mesh.flush()
