"""Inlaid paving for civic and palace routes. Units in metres.

Keep the long green border and severe stone tablets of the council
separate from the porphyry chevrons under the gate and the more open
white ground framing the five birds of the imperial hall.
"""
from math import pi, sin, cos

def field(p,x,y,z,w,stone,edge):
    a=p.sub(x,y,z)
    a.slab('Black',0,0,-.024,w,w,.145,.007,c=.813)
    a.slab(edge,0,0,-.017,w-.063,w-.063,.102,.005,c=.946)
    a.slab('MarbleCut',0,0,-.011,w-.166,w-.166,.082,.005,c=.968)
    a.slab(stone,0,0,-.006,w-.266,w-.266,.078,.006,c=.965,offset=True)
    return a

def lozenge(p,x,y,rx,ry,z,m):
    p.floorpoly(m,[(x-rx,y),(x,y+ry),(x+rx,y),(x,y-ry)],z,.036)

def council_path(p,x,y,z,w,stone='Pavonazzetto'):
    """Alternating plaques held by opposing keys. The mitres meet in the middle."""
    a=field(p,x,y,z,w,'Verde','Giallo')
    for i in range(2):
        b=a.sub(a=i*180.)
        b.slab(stone,0,w*.101,-.002,w*.653,w*.196,.096,.004,offset=(.236,.477))
        b.slab('Black',0,w*.217,.001,.628*w,.037*w,.054)
        b.slab('Proconnesian',0,.326*w,.001,w-.423,w*.176,.041,.003,offset=True)
        # Paired rectilinear meander, with inset ochre ends.
        for j in range(5):
            c=b.sub(x=(j-2)*w*.174,y=w*.328)
            c.floorpoly('Black',[(w*u,w*v) for u,v in [
                (-.087,-.066),(.064,-.066),(.064,.046),(-.031,.046),
                (-.031,-.009),(-.009,-.009),(-.009,.024),(.042,.024),
                (.042,-.044),(-.065,-.044),(-.065,.068),(-.087,.068)]],.005,.027)
            c.slab('Giallo',.002*w,-.012*w,.006,w*.024,w*.023,.03)
        for j,m in enumerate(('Black','Giallo','Verde')):
            b.slab(m,w*(.36+j*.031),0,.002,w*.026,w*.456,.049)
        lozenge(b,w*.302,0,.063*w,.123*w,.004,'Black')
        lozenge(b,w*.302,0,.049*w,.098*w,.008,'Giallo')
    for i,m in enumerate(('Black','Giallo','RedMarble','Porphyry')):
        lozenge(a,0,0,w*(.235-.022*i),w*(.188-.018*i),.002+.003*i,m)
    a.slab('Pavonazzetto',0,0,.015,.208*w,.035*w,.037,.004)

def gate_path(p,x,y,z,w,red=True):
    """A diagonal border built from cut wedges, with a dark central shield."""
    a=field(p,x,y,z,w,'Porphyry' if red else 'Verde','Giallo')
    for j in range(4):
        f=a.sub(a=90*j)
        for i in range(9):
            b=f.sub((i-4)*.091*w,.401*w)
            b.floorpoly('Giallo' if i%2 else 'Chalk',[(w*u,w*v) for u,v in
                [(-.041,.041),(-.041,-.011),(0,-.054),(.041,-.011),
                 (.041,.041),(0,-.002)]],.001,.047)
        for m,u,v in [('Black',.327,.001),('Giallo',.308,.004),('Black',.291,.007)]:
            f.slab(m,0,w*u,v,w*(u*2-.019),.019*w,.042,.003)
        f.floorpoly('Cipollino',[(.051*w,.279*w),(.279*w,.279*w),
                                 (.279*w,.051*w)],.006,.052,c=.937)
    for j,m in enumerate(('Black','Giallo','Pavonazzetto','Black','Verde' if red else 'Porphyry')):
        t=.272-.016*j
        lozenge(a,0,0,w*t,w*t,.001+j*.003,m)
    for i in range(4):
        f=a.sub(a=90*i)
        f.floorpoly('Giallo',[(0,.169*w),(.024*w,.061*w),(0,.038*w),
                              (-.024*w,.061*w)],.016,.038)
    a.drum('Chalk',0,0,-.017,.031*w,.035,n=12)

def hall_path(p,x,y,z,w,central=False):
    """A quiet pair of marble leaves framed by clipped corners."""
    stone='Porphyry' if central else 'Cipollino'
    a=field(p,x,y,z,w,'Verde','Black')
    for j in range(2):
        f=a.sub(a=j*180.)
        # Matched vein at the centre seam.
        f.slab('Pavonazzetto',w*.212,0,-.001,.421*w,.844*w,.069,.004,
               offset=(.377,.126))
    for j in range(4):
        b=a.sub(a=j*90.)
        b.floorpoly(stone,[(.227*w,.417*w),(.417*w,.417*w),(.417*w,.227*w)],.004,.039)
        b.floorpoly('Giallo',[(.274*w,.401*w),(.401*w,.401*w),(.401*w,.274*w)],.007,.039)
        b.floorpoly('Black',[(.309*w,.382*w),(.382*w,.382*w),(.382*w,.309*w)],.01,.04)
    if not central:return
    for j,m in enumerate(('Black','Giallo','Verde','Chalk','Porphyry')):
        r=(.307-.016*j)*w
        a.floorpoly(m,[(r*cos((i+.5)*pi/4),r*sin((i+.5)*pi/4)) for i in range(8)],
                    .002+j*.003,.056)
    for j in range(8):
        b=a.sub(a=45*j)
        lozenge(b,0,.144*w,.039*w,.065*w,.017,'Giallo')
        lozenge(b,0,.144*w,.021*w,.046*w,.019,'Black')
    a.drum('Cipollino',0,0,-.031,.054*w,.052,n=18)
