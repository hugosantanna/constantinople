"""A dry stone oyster. An independent, conjecturally sited palace carving
after Marcianus gr. 524 f. 106v. No epigram is cut into the pedestal.
"""
from marble import point_pair,paired
from mason import *

def valve(p,size,tilt,sign,phase):
    # A deeply cupped lower valve and a flatter upper. The accretion lines
    # expand irregularly from an eccentric hinge. Carve the lip in the same
    # piece as the outer shell so the edge survives an oblique close look.
    a=radians(tilt)
    n=92
    count=34
    def at(i,j,inner):
        u=i/count
        t=tau*j/n
        flute=.56*sin(11*t+.2+phase)+.211*sin(23*t+phase)+.09*sin(34*t+2.48)
        rim=1+.041*sin(t*3)+.074*cos(t*5+.52)+.065*flute
        x=.292*cos(t)*rim*(.866+.233*sin(t))
        y=.439*sin(t)*rim
        z=(.124 if sign>0 else .064)*(u*u-1)
        z+=(.028*sin(4*t+.36)+.031*flute)*u**3
        if inner:
            z+=.026+.039*(1-u)+.003*sin(u*56+flute+2*t)*u
            z-=.014*exp(-58*((x*u+.043)**2+(y*u-.081)**2))
        else:
            z+=.012*flute*u+.005*sin(u*58+flute+t)*u
        x=u*x+.04+.068*u*u*sin(t)*(1-.74*cos(t))
        y=u*y+.37
        z=sign*z
        return times((x,y*cos(a)-z*sin(a),y*sin(a)+z*cos(a)),size)
    for top in (False,True):
        grid=[[at(i,j,top) for j in range(n)] for i in range(count+1)]
        for i in range(1,count+1):
            for j in range(n):
                v=[grid[i-1][j-1],grid[i][j-1],grid[i][j]]
                if i>1:v.append(grid[i-1][j])
                if (sign>0)!=top:v.reverse()
                shade=.897+.041*cos(i*1.19+j*.04)
                if top:mat='Proconnesian' if i<count-2 else 'Giallo'
                else:mat='Cipollino' if i%7 else 'Pavonazzetto'
                p.face(mat,v,c=shade)
    for j in range(n):
        v=[at(count,j-1,0),at(count,j,0),at(count,j,1),at(count,j-1,1)]
        p.face('MarbleCut',v if sign>0 else v[::-1])
    p.mesh.flush()

def carving(x,y,z):
    p,q=point_pair('Oyster',x,y,z)
    # Short octagonal stand. Clear the side curtains and the walking axis.
    q.drum('Collision',0,0,-.128,.681,1.512,n=12)
    p.box('Verde',0,0,0,1.023,1.023,.144,.042)
    p.lathe('MarbleCut',0,0,.134,[(0,.514),(.071,.524),(.157,.436),(.188,.409),
            (.196,.336),(.287,.296),(.693,.271),(.765,.332),(.844,.362),(.924,.533)],16)
    for h,r in [(.324,.391),(.417,.3),(.833,.278),(.994,.445)]:
        p.ring('Porphyry',0,0,h,r,.028,32,8)
    for j in range(8):
        a=p.sub(a=j*45)
        a.rod('Giallo',(0,.291,.407),(0,.268,.851),.037,n=9)
        a.round('Verde',0,.303,.607,.048,n=12)
    p.drum('Porphyry',0,0,1.041,.652,.127,n=48,b=.024)
    p.drum('Giallo',0,0,1.151,.599,.028,n=48,b=.01)
    p.drum('Pavonazzetto',0,0,1.166,.578,.076,n=52,b=.017)
    a=p.sub(-.097,-.266,1.339,a=-11)
    a.lathe('Cipollino',0,.134,-.105,[(0,.18),(.048,.204),(.115,.104),(.203,.061)],24,warp=.441)
    valve(a,.823,4.,1,0.)
    valve(a,.788,68.,-1,.157)
    paired(p,q)
