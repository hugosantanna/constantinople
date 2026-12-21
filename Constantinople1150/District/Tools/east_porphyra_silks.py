"""Bedding, drapery and furniture around the outer edge of the chamber.

Furniture sizes, household arrangements and the textile designs are scenic
choices. The room is shown at rest. No birth or occupant is represented.
"""
from math import sin,cos,pi
from palace_mason import pair
from east_porphyra_fabric import (
    origin,UP,SIDES,HIT,OAK,BRASS,BRONZE,ROSE,GOLD)

CEDAR='Cedar'
BONE='Ivory'
BRIGHT='WhiteSilk'
FABRIC='PalaceCarmine'
PIPING='PalaceBraid'
WINE='Mulberry'
DARK='Indigo'


def cloth(p,m,cols,rows,point,c=.95,tile=None,split=False):
    """A woven sheet with UV continuity over real gathers and folds."""
    def tex(u,v):
        return tile(u,v) if tile else (u,v)
    for j in range(rows):
        y0,y1=j/rows,(j+1)/rows
        for i in range(cols):
            x0,x1=i/cols,(i+1)/cols
            uv=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
            pts=[point(u,v) for u,v in uv]
            texels=[tex(u,v) for u,v in uv]
            if split:
                for k in (1,2):
                    p.face(m,[pts[0],pts[k],pts[k+1]],c,[texels[0],texels[k],texels[k+1]])
            else:p.face(m,pts,c,texels)


def cushion(p,m,x,y,z,w,d,h,yaw=0.,c=.93):
    """Slightly pinched cushion corners, peaked centre and a sewn seam."""
    a=p.sub(x,y,z,yaw)
    for s in SIDES:
        def shape(u,v):
            u,v=(u-.5)*2,(v-.5)*2
            stretch=pow(max(0.,(1-u*u)*(1-v*v)),.47)
            height=s*h*.491*stretch+.011*sin(u*3.4+v*6.)+.003*cos(21*u)
            return (w*.5*u*(1.024-.107*v*v),d*.5*v*(1.029-.102*u*u),
                    height+.009*sin(v*17.2+u)*(.8-stretch))
        # Reverse the underside so its normals face down. Mirroring one
        # axis also alternates the diagonal at all four pinched corners.
        def face(u,v):return shape(u if s>0 else 1.-u,v)
        cloth(a,m,11,8,face,c,lambda u,v:(u*w/.41,v*d/.41),split=True)
    for k in (0,1):
        for end in (0,1):
            def curve(u):return shape(end,u) if k else shape(u,end)
            for j in range(8):
                a.rod('Flax',curve(j/8),curve((j+1)/8),.008,.979,n=4)


def gathered(a,hand,h,top,w,mat,reach=.483,turn=0):
    """A half-curtain at a corner. The cord draws a linen fold to the post."""
    p=a.sub(a=turn)
    def at(u,v):
        bell=min(1.,abs(v-.571)*2.13)
        wide=w*(.182+bell*.818)
        end=h*(1.-v)
        x=hand*(wide*(u-.273)-reach*bell*.219)
        y=(.042+.034*bell)*sin(7.3*pi*u+v*.273)+.018*sin(u*43.)+.11*sin(v*pi)
        z=top-h+end+.0255*sin(u*8*pi)*v**5
        return (x,y,z)
    cloth(p,mat,19,13,at,.928,lambda u,v:(1.47*u,v*4.4))
    for v in (.557,.586):
        for j in range(15):
            def edge(u):
                x,y,z=at(u,v)
                return (x,y+.013,z)
            p.rod(BRASS,edge(j/15),edge((j+1)/15),.012,n=5)
    x,y,z=at(.66,.578)
    p.rod(GOLD,(x,y+.057,z),(x+.058*hand,y+.074,z-.197),.008,.981,n=5)
    p.drum(BRASS,x+.058*hand,y+.071,z-.261,.024,.081,7,top=.012)


def swag(p,w,z,dye,h=.196):
    """A shallow scallop and gold braid, clear of the face of the window."""
    def cut(u,v):
        return (w*(u-.5),(.027+.071*v)*sin(u*23.*pi),z-v*(.119+h*sin(u*pi))-.007*sin(19.*u))
    cloth(p,dye,30,5,cut,.869,lambda u,v:(u*w/.712,v*.376))
    def fringe(u,v):
        x,y,h=cut(u,.768+v*.238)
        return (x,y+.009,h)
    cloth(p,PIPING,30,2,fringe,.969,lambda u,v:(u*w*1.359,.13+v*.17))


def fanlight(p,x,y,width,z,turn):
    a=p.sub(x,y,0,turn)
    a.rod(OAK,(-width*.5-.256,.0,z),(width*.5+.256,.0,z),.043,.961,n=8)
    for s in SIDES:
        f=a.sub(s*(width*.5+.128),0.)
        f.rod(BRONZE,(0,-.291,z),(0,.068,z),.031,.976,n=7)
        f.round(BRASS,0,.073,z-.066,.066,.131,9)
        gathered(f,-s,z-.338,z-.029,.692,'Flax',.561)
    swag(a,width+.338,z-.061,WINE,.164)


def cover(p):
    """A wool coverlet lying over clean linen with three falling edges."""
    t=p.sub(z=.712)
    side=[(-1.024,-.383),(-.994,-.184),(-.966,-.071),
          (-.787,.029),(-.658,.089),(-.431,.107),(-.211,.118),
          (.011,.121),(.247,.119),(.414,.106),(.674,.088),(.808,.043),
          (.967,-.074),(.993,-.217),(1.024,-.397)]
    def sample(u,v):
        i=round(u*(len(side)-1))
        x,z=side[i]
        x+=.027*cos(17.2*v-x*.34)*pow(abs(x),6)
        y=-.69+2.126*min(1.,v/.826)+.033*sin(5.*x+2.*v)
        drop=max(0.,(v-.826)/.174)
        y+=.068*drop+.032*sin(18*x)*drop
        z+=.015*sin(11.*x+8.*v)+.018*cos(10.*v+5.*abs(x))
        return x,y,z-drop*.451*max(.391,1.-.821*abs(x)**5)
    cloth(t,FABRIC,14,20,sample,.976,lambda u,v:(u*3.8,v*3.24))
    for off in (.032,.741):
        def edge(u,v):
            x,y,z=sample(u,off+.058*v)
            return x,y,z+.006
        cloth(t,PIPING,14,2,edge,.985,lambda u,v:(u*3.,.221+v*.183))
    def fold(u,v):
        x,y,z=sample(u,v*.153)
        return x,y+.015,z+.025+.03*sin(v*pi)
    cloth(t,'Flax',14,4,fold,.971,lambda u,v:(u*5.121,v*.56))


def bed(t,b):
    p=t.sub(-3.338,-.354)
    q=b.sub(-3.338,-.354)
    w=.883
    d=1.309
    top=2.91
    for i in SIDES:
        for j in SIDES:
            x,y=w*i,d*j
            f=p.sub(x,y)
            f.lathe(CEDAR,0.,0.,.011,[(0,.094),(.053,.091),(.074,.081),
                   (.172,.053),(.256,.089),(.318,.099),(.683,.084),
                   (.731,.089),(.769,.076),(.847,.051),(top-.137,.038),
                   (top-.058,.063),(top,.054)],9,c=.833)
            for z,r in ((.101,.084),(.299,.101),(.691,.094),
                        (.806,.067),(top-.172,.051),(top+.061,.064)):
                f.drum(BRASS,0,0,z,r,.034,9)
            f.round('Pearl',0,0,top+.081,.056,.117,9)
            q.box(HIT,x,y,.017,.136,.138,top+.104)
        p.box(OAK,0.,d*i,.344,2*w,.148,.272,.023,c=.926)
        p.box(GOLD,0.,d*i,.535,2*w+.033,.159,.047,.009,c=.945)
        p.box(CEDAR,w*i,0.,.347,.115,2*d,.243,.026,c=.82,grain=2)
        p.box(CEDAR,0.,d*i,top-.107,2*w,.088,.161,.011,c=.928)
        p.box(OAK,w*i,0.,top-.104,.087,2*d,.166,.011,c=.929,grain=2)
        p.box('Ivory',w*i,0.,top-.068,.101,2*d,.032,c=.879)
    p.box(OAK,0.,0.,.408,2*w,2*d,.106,.022,c=.813)
    p.box(BRIGHT,0.,0.,.49,1.558,2.387,.213,.093,c=.969)
    p.box(OAK,0.,-d,.587,1.692,.132,.611,.026,c=.88)
    p.box(BONE,0.,-d+.068,.612,1.553,.036,.462,.017,c=.876)
    for j in range(9):
        f=p.sub((j-4)*.164,-d+.088,.874)
        f.rod(BRASS,(0,0,0),(0,.016,0),.073,.86,n=10)
        f.rod(ROSE,(0,0,0),(0,.021,0),.049,.943,n=10)
    cushion(p,BRIGHT,.0,-.943,.822,1.472,.46,.297,-2.31)
    cushion(p,'Flax',-.321,-.773,.924,.623,.438,.221,8.46)
    cover(p)
    # The canopy is suspended from the four posts with the passage side open.
    def topcloth(u,v):
        return (2*w*(u-.5),2*d*(v-.5),
                top-.022-.169*sin(u*pi)*sin(v*pi)+.021*sin(14*pi*v))
    cloth(p,'Flax',13,17,topcloth,.92,lambda u,v:(u*3.84,v*5.331))
    for s in SIDES:
        corner=p.sub(s*w,d)
        gathered(corner,-s,2.479,top-.046,.549,WINE)
    swag(p.sub(y=d),2*w,top-.011,FABRIC,.201)
    swag(p.sub(x=w,a=-90),2*d,top-.012,DARK,.269)
    swag(p.sub(x=-w,a=90),2*d,top-.012,DARK,.269)
    q.box(HIT,0.,0.,.004,1.816,2.71,1.029)
    q.box(HIT,0.,0.,top-.277,1.849,2.71,.371)


def cradle(t,b):
    """Small unoccupied swing cradle. Bowed skids at head and foot."""
    f=t.sub(-1.628,-.868,.016,12.)
    q=b.sub(-1.628,-.868,.0,12.)
    for s in SIDES:
        a=f.sub(y=.439*s)
        def arc(u):return (u,.0,.04+.591*u*u)
        for j in range(12):
            x=(j-6)*.074
            a.beam(OAK,arc(x),arc(x+.074),.082,.079,c=.877)
        for v in SIDES:
            a.box(CEDAR,v*.269,0,.066,.056,.059,.516,.011,c=.947)
            a.round(BRASS,v*.269,0,.57,.041,.083,n=7)
        a.box('Ivory',0.,.0,.247,.535,.053,.248,.022,c=.912)
        a.box(BRASS,0.,.0,.476,.587,.062,.037,c=.876)
        f.box(CEDAR,s*.264,0.,.237,.052,.88,.087,.014,c=.943)
        f.box(BONE,s*.264,0.,.466,.047,.899,.046,.009,c=.899)
        for j in range(8):
            a=f.sub(.266*s,.101*(j-3.5))
            a.drum(OAK,.0,.0,.302,.017,.168,6,c=.969)
            a.drum(GOLD,.0,.0,.353,.021,.039,7,c=.884)
    f.box(OAK,0.,0.,.216,.53,.94,.071,.014,c=.96)
    cushion(f,BRIGHT,0.,.0,.349,.474,.844,.157,0.)
    cushion(f,'Flax',.0,-.238,.439,.389,.239,.136,-5.103)
    q.box(HIT,0.,0.,.018,.76,1.048,.589)


def furniture():
    with pair('PurpleSilks') as (p,q):
        a=origin(p).sub(z=UP)
        b=origin(q).sub(z=UP)
        bed(a,b)
        cradle(a,b)
        fanlight(a,0.,4.449,6.401,3.858,180.)
        fanlight(a,4.478,1.973,3.481,3.811,90.)
