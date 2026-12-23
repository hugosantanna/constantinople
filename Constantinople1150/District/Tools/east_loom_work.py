"""Textile work hung off the existing rear beam of six East garden rooms.

All tasks, dyes and arrangements are scenic choices. The working aisle,
lamp, loom, existing bolts and worker marks belong to the house generator.
Only the room's detail Frame is used here. Local Y is measured from the back.
"""
from math import cos, sin, pi, tau

# Main cloth, edge, border design, ordinary warp, coloured warp.
PANELS={
    11:('MilkCloth','Mulberry','linen','Flax','MilkCloth'),
    16:('Indigo','Saffron','lozenge','Indigo','Flax'),
    30:('Ivy','MilkCloth','check','Flax','Ivy'),
    45:('Saffron','Mulberry','lozenge','Saffron','Mulberry'),
    52:('Mulberry','Flax','check','Mulberry','Saffron'),
    72:('Sackcloth','Indigo','linen','Rope','Indigo')
}


def sheet(q,n,m,point,dye,repeat,reverse=False):
    """Keep the weave continuous across each change of colour."""
    for i in range(n):
        for j in range(m):
            uv=[(i/n,j/m),((i+1)/n,j/m),((i+1)/n,(j+1)/m),(i/n,(j+1)/m)]
            pts=[point(u,v) for u,v in uv]
            tex=[(u*repeat[0],v*repeat[1]) for u,v in uv]
            if reverse:
                pts.reverse()
                tex.reverse()
            mat=dye(i,j)
            for k in (1,2):
                q.face(mat,[pts[0],pts[k],pts[k+1]],.914,[tex[0],tex[k],tex[k+1]])


def peg(q,x,y=.658):
    """A notched pin projecting from the face of the existing crossbeam."""
    q.rod('Cedar',(x,.387,2.674),(x,y+.049,2.674),.023,.769,n=6)
    q.rod('Cedar',(x,y+.023,2.674),(x,y+.064,2.674),.036,.864,n=7)


def bar(q,x,w,y=.702):
    for u in (-.411,.411):
        t=x+w*u
        peg(q,t,y)
        q.rod('Rope',(t,y,2.691),(t,y,2.514),.013,.834,n=4)
    q.rod('Cedar',(x-w*.5,y,2.526),(x+w*.5,y,2.526),.027,.86,n=7)


def wicks(q):
    """Hanks of different lengths. Loose hanging ends show the fibre."""
    for side,n in ((-1,4),(1,5)):
        x=side*(1.832 if side<0 else 2.031)
        bar(q,x,n*.301)
        for j in range(n):
            u=x+.287*(j-(n-1)*.5)
            h=(.71,1.047,.914,.569,1.24)[(j-2*side)%5]
            f=q.sub(u,.703,2.557,a=13.*sin(3.6*j))
            for k in (-1,0,1):
                arc=[]
                for i in range(10):
                    a=tau*i/10
                    v=.5-.5*cos(a)
                    arc.append((.011*k+(.056+.014*k)*sin(a)+.032*sin(v*5+j),
                           .042*sin(a)+.016*k,-(h+.051*k)*v))
                for s,t in zip(arc,arc[1:]+arc[:1]):
                    f.rod('MilkCloth' if k else 'Flax',s,t,.012,.929,n=4)
            for z in (.175,h-.167):
                f.drum('Mulberry' if j%2 else 'Ivy',.022*sin(z*5/h+j),0.,-z,.087,.038,n=8)
            for k in range(6):
                dx=(k-2.5)*.013
                v=-h-.079-.057*cos(7.9*k+j)
                f.face('Flax',[(dx-.006,.028,-h+.144),(dx+.006,.028,-h+.144),
                            (dx+.024,.037,v)],.941)


def drapes(q):
    """Gathered sides, unequal hems and narrow woven tiebacks."""
    for s in (-1,1):
        x=s*1.654
        bar(q,x,.852)
        def point(u,v):
            pinch=sin(pi*v)**4
            rip=cos(31*u+v*.91)
            return (x+(u-.5)*(.748-.524*pinch)+s*.15*pinch,
                    .702+.079*rip*(1.-.67*pinch)+.047*sin(13*u+2*v),
                    2.554-v*(1.454 if s>0 else 2.131)-.031*v*rip)
        def dye(i,j):
            if j in (10,12) or i in (1,22):return 'Saffron'
            return 'Flax' if j==11 and i%4<2 else 'Indigo'
        sheet(q,24,13,point,dye,(2.1,4.8))
        f=q.sub(x+s*.149,.702,point(.5,.5)[2])
        for z in (-.032,.012):
            f.drum('Saffron',0.,0.,z,.143,.037,14,c=.948)
        f.rod('Rope',(0.,.146,0.),(.101*s,.157,-.313),.011,.914,n=6)
        f.drum('Saffron',.101*s,.157,-.461,.047,.161,n=10,top=.013)


def liners(q):
    """Interleaved scalloped linings spill across wicker rims."""
    for x,z,r,k in ((-2.584,1.069,.301,0),(-1.741,1.576,.363,1),(1.944,.821,.403,2),(2.848,1.373,.302,3)):
        peg(q,x,.782)
        f=q.sub(x,.779,z)
        h=r*.86
        f.lathe('Ware_Wicker',0.,0.,0.,[(0.,r*.649),(.04,r*.718),
                (h*.77,r*.934),(h,r),(h+.038,r*.946)],16,c=.978)
        f.drum('Ware_Wicker',0.,0.,.003,r*.647,.014,14)
        for s in (-1,1):
            q.rod('Rope',(x+s*r*.946,.779,z+h),(x,.778,2.691),.014,.836,n=5)
        def at(u,v):
            a=tau*u
            radius=r*(.039+1.102*sin(min(1.,v*1.43)*pi*.5))+.014*sin(9*a)*v
            return (radius*cos(a),radius*sin(a),h-.101+.222*sin(pi*v)
                    +.036*sin(a*6+k)*v-.036*v**4)
        def dye(i,j):
            if j==6:return 'Flax'
            return ('Ivy','MilkCloth','Mulberry','WardEastCloth')[k]
        sheet(f,24,8,at,dye,(3.,1.13),reverse=True)
        for z0 in (.021,.082):
            f.ring('Rope',0,0,z0,r*(.703 if z0<.04 else .786),.014,16,4)


def canopy(q):
    """Compare the stripe and border over the full width of a slung sample."""
    for s in (-1,1):
        x=s*2.09
        q.box('Cedar',x,.394,2.404,.071,.077,.281,c=.796,grain=3)
        q.beam('Cedar',(x,.382,2.674),(x,1.369,2.658),.056,.051,c=.78)
        q.beam('Cedar',(x,.39,2.473),(x,1.201,2.653),.044,.045,c=.761)
    q.rod('Cedar',(-2.151,1.312,2.647),(2.151,1.312,2.647),.036,.863,n=7)
    for s in (-1,1):
        x=s*2.064
        z=2.163+s*.088
        for k in range(3):
            q.rod('Flax' if k else 'Mulberry',(x-k*s*.153,1.312,2.635),
                  (x-k*s*.019,1.305,z),.012,.875,n=5)
        q.drum('Mulberry',x-s*.019,1.305,z-.051,.055,.090,10,c=.795)
        q.drum('MilkCloth',x-s*.019,1.305,z-.025,.056,.023,10,c=.899)
        for k in range(7):
            a=tau*k/7
            q.rod('Saffron' if k%2 else 'Flax',(x-s*.019+.032*cos(a),1.305+.031*sin(a),z-.031),
                  (x-s*.019+.069*cos(a),1.305+.061*sin(a),z-.294+.023*sin(4*a)),.022,.879,n=5)
    def point(u,v):
        return (4.163*(u-.5),.417+.899*v,2.687-.163*sin(v*pi)-.034*cos(30*pi*u))
    def top(i,j):return ('Mulberry','Saffron','Saffron','Flax','Saffron','Saffron')[i%6]
    sheet(q,60,6,point,top,(9.,2.011),reverse=True)
    def scallop(u,v):
        x,y,z=point(u,1.)
        return (x,y+.018*v*sin(u*24*pi),z-v*(.102+.137*sin(pi*u*4.)**2))
    def hem(i,j):
        return 'MilkCloth' if j==3 or (j==1 and i%4==1) else 'Mulberry' if j in (0,2) else 'Saffron'
    sheet(q,60,5,scallop,hem,(9.,.628))
    for j in range(12):
        x,y,z=scallop((j+.49)/12,1.)
        q.rod('Rope',(x,y,z+.013),(x,y,z-.066),.007,.912,n=4)
        q.drum('Flax',x,y,z-.118,.021,.057,n=6,top=.007)


def carry(q):
    """Two unfinished slings, held by their corners and weighted in the belly."""
    for side,x,w,h in ((-1,-1.983,1.347,1.228),(1,2.029,1.547,1.697)):
        for s in (-1,1):
            peg(q,x+s*.5*w,.682)
        def point(u,v):
            fold=sin(u*pi)
            return (x+(u-.5)*w*(1.-v*.422)+.081*sin(v*pi)*side,
                    .683+fold*(.154+.256*sin(pi*v))+.043*cos(36*u+v*6),
                    2.683-v*h-.739*fold*(1.-.72*v)-.053*sin(4*pi*u)*v)
        def dye(i,j):
            if j in (9,11) or i in (1,22):return 'Flax'
            if i in (2,21) or j==10:return 'Saffron'
            return 'Mulberry' if side<0 else 'Ivy'
        sheet(q,24,12,point,dye,(3.6,3.97))
        for s in (0.,1.):
            for j in range(8):
                q.rod('Rope',point(s,j/8),point(s,(j+1)/8),.014,.949,n=4)


def hemp(q):
    """A loose mouth on a beam for mending, tied sacks below it."""
    bar(q,-2.021,1.425)
    for i in range(2):
        x=-2.403+.771*i
        def point(u,v):
            return (x+.644*(u-.5)*(1.-.061*cos(pi*v)),
                    .699+.044*sin(25*u+3*v)+.072*v,2.547-v*(1.301-.271*i)-.047*sin(7*u)*v)
        def dye(k,j):return 'Indigo' if k in (2,4) or j==8 else 'Sackcloth'
        sheet(q,16,10,point,dye,(1.56,3.1))
    for i,(x,h) in enumerate(((-2.754,.932),(-2.11,1.069),(-1.532,.757),(1.757,.901),(2.306,.788))):
        f=q.sub(x,.658)
        def point(u,v):
            a=tau*u
            r=(.104,.059,.127,.202,.257,.248,.254,.223,.181)[round(v*8)]
            r+=.012*sin(7*a+v*3.)
            return (r*cos(a)+.044*(1.-v),r*sin(a),h*(1.-v)+.024*sin(a*5)*(1.-v)**4)
        def dye(k,j):
            return 'Indigo' if k==3 or (j==5 and i%2) else 'Sackcloth'
        sheet(f,16,8,point,dye,(3.1,2.6),reverse=True)
        f.ring('Rope',.04,0.,.874*h,.067,.014,10,4)
        f.drum('Rope',.043,0.,.881*h,.056,.023,10,c=.61)


def dress(q,lot):
    make={11:wicks,16:drapes,30:liners,45:canopy,52:carry,72:hemp}.get(lot.u)
    if make:
        make(q.sub(y=-lot.depth))
        return PANELS[lot.u]
