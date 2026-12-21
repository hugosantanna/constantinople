"""North and west offices of the Tribunal, a First Hill design for play.

The ranges are a conjectural setting for the business of the upper palace.
Neither the plan nor a desk location is archaeological evidence. The plaza
owns the continuous floor. Staff, visitors and the porter use palace_life.
"""
from math import hypot

import stonework as sw
from mason import Frame
from palace_accounts_desks import workstation, pendant, box_of_records

FLOOR=-.34
STONE='MarbleCut'
WASH=('OliveWash','PinkWash','BuffWash','Flaking')
# Each pair has a side entrance immediately to the left of the service bay.
# The court looks towards local -Y. The western range turns through -90°.
NORTH=(tuple(range(-40,41,5)),{5:0,9:1,13:2},4.50,10.76)
WEST=((-19,-15,-10,-5,0,5,10,15),{2:4,4:3},4.25,6.087)


def piece(key,proxy=False):
    return Frame(sw.Piece('FH_Accounts'+key,'Proxy' if proxy else 'Art'),z=FLOOR)


def pier(p,q,kind):
    """Stone drum and reused shaft, faceted leaf basket and impost block."""
    q.box('Collision',0,0,-.1,.764,.764,.537)
    q.box('Collision',0,0,.437,.507,.507,2.121)
    q.box('Collision',0,0,2.558,.708,.708,.356)
    p.box('Chalk',0,0,-.61,.766,.766,.821,.021,chip=.44)
    p.box('Verde',0,0,.211,.702,.702,.115,.011)
    p.lathe(STONE,0,0,.324,[(0,.308),(.045,.327),(.099,.302),(.123,.267),(.166,.259)],14)
    shaft=('Cipollino','Proconnesian','Proconnesian','Verde')[kind%4]
    p.drum(shaft,0,0,.49,.249,1.92,16,top=.217,c=.972)
    p.lathe(STONE,0,0,2.41,[(0,.226),(.064,.279),(.114,.252),
                             (.264,.354),(.309,.347)],12)
    p.ring('Bronze',0,0,2.448,.257,.015,12,4)
    for i in range(8):
        f=p.sub(a=45*i)
        f.rod('Proconnesian',(0,.247,2.528),(0,.343,2.677),.042,n=5,end=.5)
    p.box('Chalk',0,0,2.711,.723,.723,.089,.014)
    p.box(STONE,0,0,2.80,.778,.778,.103,.011)


def arch(p,q,span,kind):
    """Ring on both faces and a full soffit over each opening."""
    radius=span*.5-.252
    spring=2.898
    p.spandrel('OldBrick',0,0,spring,radius,.506,5.542,n=19,c=.926)
    p.arch('Chalk',0,0,spring,radius-.021,.548,.094,n=19)
    for s in (-1,1):
        p.arch('PaleBrick',0,s*.279,spring,radius+.216,.072,.034,n=17)
    p.voussoirs('RedBrick',0,.283,spring,radius+.034,.093,.206,19,
                'Chalk',3 if kind in (5,9,13) else 5)
    q.box('Collision',0,0,4.827,span-.5,.56,.732)
    for s in (-1,1):
        p.box('OldBrick',s*(span*.5-.126),0,spring,.252,.506,5.542-spring,c=.93)
        # Swept camera clearance approximates the springing in two stages.
        q.box('Collision',s*(span*.5-.414),0,2.9,.828,.514,.925)
        q.box('Collision',s*(span*.5-.586),0,3.825,1.172,.514,1.004)
    p.box(STONE,0,0,5.504,span,.631,.112,c=.889)
    p.box('Cedar',0,0,5.616,span,.662,.132,c=.731,grain=1)


def loggia(p,q,details,grid,rear,west):
    """The arcade turns the corner on the north range's third column."""
    for i,x in enumerate(grid):
        if west and x==grid[-1]:
            continue
        pier(p.sub(x,rear),q.sub(x,rear),i)
        p.beam('Cedar',(x,-.11,5.346),(x,rear,5.346),.241,.286,c=.751)
        p.beam('PalaceOak',(x,rear-.289,4.755),(x,rear-1.24,5.34),.146,.143)
    for i,(a,b) in enumerate(zip(grid,grid[1:])):
        x=(a+b)*.5
        arch(p.sub(x,rear),q.sub(x,rear),b-a,i)
        if i in ((1,5) if west else (2,7,11,15)):
            pendant(details,x,2.66,5.478,3.258 if west and i==5 else 2.809,117)
    left=grid[0]-.393
    right=grid[-1]-.337 if west else grid[-1]+.393
    end=rear+.393
    # Tile soffit slope on both ranges. Taper only the actual eaves,
    # keeping a flat boarded ceiling to catch the chain supports.
    span=right-left
    x=(left+right)*.5
    p.box('Cedar',x,end*.5,5.473,span,end,.254,grain=1,c=.68)
    q.box('Collision',x,end*.5,5.462,span,end,.318)
    roof=[(left,-.102,6.824),(right,-.102,6.824),(right,end,5.867),(left,end,5.867)]
    q.face('Collision',roof)
    p.face('RussetPans' if west else 'MarlPans',roof,
           uv=[(a/4.2,b/4.2) for a,b,z in roof])
    for u in (left,right):
        p.beam('Cedar',(u,-.041,6.73),(u,end-.067,5.75),.095,.195)
        f=p.sub(u,0,a=90)
        f.profile('PaleBrick',[(-.043,5.61),(end,5.61),(end,5.867),(-.043,6.812)],0,.103)
    p.box('Cedar',x,end-.102,5.703,span,.198,.176,c=.769,grain=1)
    count=round(span/.397)
    for n in range(count):
        v=left+(n+.5)*span/count
        p.box('Cedar',v,end-.172,5.585,.115,.295,.165,c=.902,grain=2)
    for i,(a,b) in enumerate(zip(grid,grid[1:])):
        p.box('Cedar',(a+b)*.5,2.66,5.413,b-a,.135,.137,grain=1,c=.815)


def roof(f,q,length,depth,high,colour):
    """Short ridges let roof colour and height follow the plan below."""
    u=length*.5
    v=depth*.5
    h=high+.136
    top=h+min(v*.429,2.282)
    r=max(.7,u-v*.86)
    edges=[(-u,-v,h),(u,-v,h),(u,v,h),(-u,v,h)]
    left=(-r,0,top)
    right=(r,0,top)
    f.box('Cedar',0,0,high-.078,length,depth,.214,c=.71,grain=1)
    q.box('Collision',0,0,high-.078,length+.074,depth+.074,.214)
    for i,after in enumerate(((right,left),(right,),(left,right),(left,))):
        a=edges[i];b=edges[(i+1)%4]
        def coords(point):
            x,y,z=point
            across=(x,y,-x,-y)[i]
            rise=hypot((v+y,u-x,v-y,u+x)[i],z-h)
            return (across/4.2,-rise/4.2)
        corners=[a,b,*after]
        f.face(colour,corners,uv=[coords(v) for v in corners])
        q.face('Collision',corners)
        f.rod('RoofClay',a,after[-1],.097,n=7,c=.902)
        f.beam('Cedar',(a[0],a[1],h-.142),(b[0],b[1],h-.142),.074,.152,c=.844)
    f.rod('RoofClay',left,right,.124,n=9)


def windows(f,n,large=False,closed=False,q=None):
    """Two shutter leaves, recessed embrasure, sill and a worked grille."""
    w=.647 if not large else .787
    high=1.169 if not large else 1.76
    tint='OakBlue' if n%3 else 'OakRed'
    # Front face is Y=0. The grille stands 15 cm ahead of the glass.
    f.box('WindowLight2' if n%5 in (1,3) else 'WindowLight0',0,.025,.021,
          2*w,.101,high)
    f.box(STONE,0,.076,-.098,w*2+.434,.422,.136)
    f.box(STONE,0,.095,high,w*2+.365,.291,.146)
    for s in (-1,1):
        f.box('Chalk',s*(w+.064),.082,0,.149,.296,high)
    if q:
        q.box('Collision',0,.116,-.098,w*2+.434,.341,high+.237)
    for i in (-2,-1,0,1,2):
        f.box('PalaceOak',w*i/3,.154,0,.047 if i else .098,.066,high,grain=3)
    f.box('Cedar',0,.171,high*.654,2*w,.052,.063,c=.761)
    for side in (-1,1):
        angle=0 if closed or (n*3+side)%5 in (0,1) else 152+(n%5)*4
        g=f.sub(side*(w-.022),.248,.043,-side*angle)
        width=w-.034
        if q:
            # Follow each opened shutter, including the full arc of the tip.
            q.sub(side*(w-.022),.248,.043,-side*angle).box(
                'Collision',-side*width*.5,0,0,width,.128,high-.088)
        g.box(tint,-side*width/2,0,0,width,.055,high-.088,grain=3,offset=True)
        for z in (.149,high-.296):
            g.box('Iron' if angle==0 else 'Cedar',-side*width/2,
                  .044 if angle==0 else -.044,z,width,.046,.073,c=.784)


def upper(p,q,grid,back,west):
    # Massing breaks where the office ranges meet, not at every window.
    volumes=([(0,3,9.291,'WeatheredPans'),(3,7,9.957,'MarlPans')] if west else [
        (0,4,9.504,'RussetPans'),(4,8,9.972,'WeatheredPans'),
        (8,11,10.816,'RosePans'),(11,16,9.473,'MarlPans')])
    for k,(a,b,h,colour) in enumerate(volumes):
        lo=grid[a] if a else grid[a]-.383
        hi=grid[b] if b<len(grid)-1 else grid[b]+(-.715 if west else .383)
        paint=('Flaking','OliveWash','BuffWash','PinkWash')[k]
        w=hi-lo
        x=(lo+hi)*.5
        depth=back+.01
        y=-back*.5
        p.box(paint,x,y,5.401,w,depth,h-5.401,c=.962)
        q.box('Collision',x,y,5.39,w,depth,h-5.39)
        for z,thick,mat in [(5.485,.196,'RedBrick'),(6.947,.086,'Chalk'),
                            (h-.39,.115,'OldBrick'),(h-.209,.152,'Cedar')]:
            p.box(mat,x,y,z,w+.028,depth+.101,thick,c=.822)
        l=lo-(.375 if not a else 0.)
        r=hi+(.376 if b==len(grid)-1 else 0.)
        roof(p.sub((r+l)*.5,y),q.sub((r+l)*.5,y),r-l,depth+.775,h,colour)
        for i in range(a,b):
            xx=(grid[i]+grid[i+1])*.5
            n=i+2*west
            broad=(h>10.1)
            windows(p.sub(xx,.005,7.253),n,broad,q=q.sub(xx,.005,7.253))
            windows(p.sub(xx,-back-.005,6.826,a=180),n+3,
                    q=q.sub(xx,-back-.005,6.826,a=180))
            if broad:
                p.arch('RedBrick',xx,.097,9.166,1.013,.246,.204,n=13,rise=.8)
                p.rod('Bronze',(xx,-.01,9.512),(xx,.178,9.512),.147,n=9)
        for i in range(a,b+1):
            if i==a and a:
                continue
            xx=grid[i] if i!=len(grid)-1 or not west else hi-.296
            p.box('RedBrick',xx,.038,5.543,.238,.103,h-5.749)
    # The short ends are also visible outside the court.
    for s in (-1,1):
        x=grid[0]-(.168 if west else .383) if s<0 else grid[-1]+(-.715 if west else .383)
        end=p.sub(x,-back*.5,a=-s*90)
        for off in ([-1.43,1.43] if west else [-2.9,0,2.9]):
            windows(end.sub(off,0,6.581),int(7*off)+s,closed=west,
                    q=q.sub(x,-back*.5,a=-s*90).sub(off,0,6.581))


def sealed(p, width, n, screen,q=None):
    """Closed stores, variously lit, alternate with studded service doors."""
    if screen:
        windows(p.sub(0,0,1.364),n,large=True,q=q and q.sub(0,0,1.364))
        p.arch('RedBrick',0,.047,3.274,1.003,.197,.217,n=13,rise=.717)
        p.box('Verde',0,.065,.224,width-.091,.173,.444)
        return
    h=2.612
    p.box('PalaceOak',0,.031,.011,1.776,.151,h-.022)
    p.box('Iron',0,.12,.006,.036,.066,h)
    for s in (-1,1):
        p.box('Chalk',s*.991,.054,0,.26,.257,h,.017,chip=.38)
        for z in (.277,1.119,2.28):
            p.box('Iron',s*.537,.111,z,.721,.057,.068)
            for t in (.276,.751):
                p.rod('Bronze',(s*t,.13,z+.038),(s*t,.163,z+.038),.021,n=6)
        p.box('Bronze',s*.19,.152,1.17,.137,.042,.218)
        p.rod('Bronze',(s*.19,.156,1.243),(s*.19,.271,1.243),.026,n=7)
        p.sub(s*.19,.255,1.181).arch('Bronze',0,0,0,.065,.026,.024,n=13,span=358)
    p.box(STONE,0,.061,h,2.338,.314,.251,.012)
    p.arch('OldBrick',0,.043,h+.25,.915,.252,.266,n=15,rise=.801)
    p.arch('Chalk',0,.096,h+.25,1.171,.201,.098,n=15,rise=1.055)
    p.rod('Bronze',(0,0,3.214),(0,.105,3.214),.236,n=12)


def bench(p,q):
    for s in (-1,1):
        p.box('PaleBrick',s*.873,0,-.022,.237,.485,.499,.016)
    p.box(STONE,0,0,.477,2.219,.555,.116,.018,chip=.44)
    q.box('Collision',0,0,0,2.219,.555,.593)


def entrance(p,q,desk,paint,details):
    """Open staff and service bays share a header, with no artificial step."""
    r=1.516 if desk else 1.232
    high=3.238 if desk else 2.991
    h=5.406
    for side in (-1,1):
        w=2.5-r
        x=side*(2.5-w*.5)
        p.box(paint,x,-.305,-.61,w,.49,h+.61,offset=True)
        q.box('Collision',x,-.305,-.532,w,.51,h+.53)
        g=side*(r+.109)
        p.box('Chalk',g,-.27,-.022,.206,.747,high+.021,.012,chip=.41)
        p.box('Verde',g,-.27,.005,.282,.786,.24,.017)
        p.box('Chalk',g,-.27,high-.147,.318,.841,.149,.011)
    p.spandrel('OldBrick',0,-.305,high,r,.49,h,n=17)
    p.arch('RedBrick',0,.005,high,r,.181,.198,n=17)
    p.arch(STONE,0,.056,high,r+.198,.146,.067,n=17)
    q.box('Collision',0,-.278,high,2*r,.682,h-high)
    if desk:
        p.box('PalaceOak',0,-.22,3.103,3.187,.669,.146,c=.893,grain=1)
        p.box('PalaceBraid',0,.124,3.13,3.024,.041,.074)
        # The lamp attaches to the crossbeam just inside the vault.
        p.box('Cedar',0,-.696,4.687,4.926,.275,.265,grain=1,c=.741)
        for i in (-2,-1,0,1,2):
            p.box('Cedar',i,-.696,4.951,.133,.202,.451,c=.81)
    else:
        # Open wooden leaf against the inner return, with iron pintles.
        details.box('PalaceOak',-1.153,-1.143,.021,.083,1.233,2.79,grain=3)
        for z in (.219,2.478):
            details.box('Iron',-1.109,-1.085,z,.027,1.061,.091)
            details.drum('Bronze',-1.197,-.54,z-.073,.055,.193,8)
        q.box('Collision',-1.153,-1.143,.021,.103,1.233,2.79)



def postern(p,q,f,back):
    """Mese service throughway. Full-depth opening beyond both arch rings."""
    for y,a in ((0.,0.),(-back,180.)):
        g=p.sub(0,y,a=a)
        wall=q.sub(0,y,a=a)
        for s in (-1,1):
            g.box('OldBrick',s*2.061,-.311,-.61,.878,.614,6.015,offset=True)
            g.box('Chalk',s*1.739,-.344,-.044,.224,.813,3.302,.019,chip=.41)
            g.box('Verde',s*1.739,-.318,.002,.367,.87,.373,.017)
            g.box(STONE,s*1.739,-.347,3.131,.362,.977,.186,.011)
            wall.box('Collision',s*2.021,-.326,-.304,.953,.891,3.622)
            if a:
                # The public side can be found by a pair of dressed piers
                # carrying simple roundels and a dark sill at the impost.
                u=s*2.227
                g.box('Chalk',u,.071,.012,.567,.277,.645,.015,chip=.39)
                g.box('Verde',u,.097,.659,.611,.316,.137,.01)
                g.box('Proconnesian',u,.065,.796,.474,.241,2.329,.012)
                g.box(STONE,u,.085,3.127,.684,.367,.185,.014)
                g.box('Verde',u,.107,3.31,.696,.339,.069)
                for z in (1.036,2.619):
                    g.rod('Bronze',(u,.164,z),(u,.217,z),.149,n=14)
                    g.rod('Verde',(u,.211,z),(u,.229,z),.119,n=12)
                    g.rod('Bronze',(u,.225,z),(u,.244,z),.063,n=9)
                wall.box('Collision',u,.098,-.023,.571,.303,3.381)
        g.spandrel('OldBrick',0,-.308,3.309,1.621,.611,5.408,n=19)
        g.arch(STONE,0,.026,3.308,1.606,.189,.127,n=19)
        g.voussoirs('PaleBrick',0,.074,3.309,1.725,.231,.248,19,'RedBrick',3)
        g.arch('Verde',0,.093,3.308,1.974,.157,.059,n=19)
        wall.box('Collision',0,-.28,3.309,5.,.738,2.134)
    for s in (-1,1):
        p.box('Flaking',s*2.149,-back/2.,-.61,.412,back-1.015,5.874,c=.833)
        q.box('Collision',s*2.149,-back/2.,-.213,.455,back-1.022,5.482)
        p.box('PaleBrick',s*1.877,-back/2.,.018,.174,back-1.109,.732)
        p.box(STONE,s*1.878,-back/2.,.749,.199,back-1.125,.126)
    p.arch('RedBrick',0,-back*.5,3.01,1.951,back-1.122,.202,n=22)
    for y in (-1.102,-back*.5,-back+1.102):
        p.arch('Chalk',0,y,3.01,1.847,.212,.127,n=21)
        for s in (-1,1):
            p.box('Chalk',s*1.887,y,.872,.172,.207,2.142)
    pendant(f,0,-back*.5,4.891,3.548,116)
    q.box('Collision',0,-back*.5,4.685,4.,back-1.,.422)


def lower(p,q,f,grid,desks,back,west):
    left,right=grid[0]-(.168 if west else .383),grid[-1]+(-.715 if west else .383)
    span=right-left
    mid=(left+right)*.5
    # Continuous backing. Behind the clerk's rooms is a solid archive range
    # one room deep in the north wing and a shallow cavity in the west.
    spans=((left,5.),(10.,right)) if west else ((left,right),)
    for body,mat in [(p,'OldBrick'),(q,'Collision')]:
        for l,r in spans:
            body.box(mat,(l+r)*.5,-(back+4.958)*.5,-.61,r-l,back-4.958,6.017)
        for a in (left+.248,right-.248):
            body.box(mat,a,-2.468,-.61,.496,5.007,6.017)
        body.box('Cedar' if body is p else mat,mid,-2.54,5.221,span,5.16,.197)
    for l,r in spans:
        p.box('Chalk',(l+r)*.5,-back-.066,.02,r-l,.164,.649)
        p.box('PaleBrick',(l+r)*.5,-back-.041,4.974,r-l,.136,.261)
    passage={i-1 for i in desks}
    wings=set(desks)|passage
    for i,(a,b) in enumerate(zip(grid,grid[1:])):
        width=b-a
        x=(a+b)*.5
        if west and a==5:
            postern(p.sub(x),q.sub(x),f.sub(x),back)
            continue
        paint=WASH[(i//3+2*west)%4]
        # Outside the corner piers the last bay stops against a short return.
        if not west or i<len(grid)-2:
            ext=p.sub(x,-back,0,a=180)
            if i%4==1:
                sealed(ext,width,i,False)
            else:
                windows(ext.sub(0,0,1.637),i+5,q=q.sub(x,-back,1.637,a=180))
        if i in wings:
            entrance(p.sub(x),q.sub(x),i in desks,paint,f.sub(x))
            p.box('Flaking',x,-4.945,.094,width,.084,4.976,c=.757)
            p.box('Cedar',x,-4.877,.079,width,.102,.318,grain=1,c=.673)
            for u in (-1.657,0.,1.657):
                p.box('Cedar',x+u,-2.677,4.979,.191,4.706,.269,grain=2,c=.675)
            if i in passage:
                sealed(f.sub(x,-4.898),4.458,i,False)
                for s in (-1,1):
                    t=x+s*1.792
                    p.box('RedBrick',t,-4.824,0,.335,.217,5.211,c=.802)
            if i in desks:
                workstation(f.sub(x),q.sub(x),desks[i])
                # Left jamb of the passage, right return of the adjoining desk.
                for u in (x-7.51,x+2.51):
                    p.box('Flaking',u,-2.701,-.61,.369,4.792,5.838,c=.824)
                    q.box('Collision',u,-2.701,-.4,.369,4.792,5.621)
                p.box('Cedar',x+1.758,-2.644,0,.262,.228,5.221,c=.63,grain=3)
                q.box('Collision',x+1.758,-2.644,.011,.272,.232,5.217)
                p.beam('Cedar',(x+1.758,-2.644,4.092),(x+1.758,-3.795,5.141),.141,.186)
        else:
            w=width
            cx=x
            if west and b==grid[-1]:
                w-=.838;cx-=.419
            p.box('PalaceDiaper' if i in (3,11) else paint,cx,-.31,-.61,w,.516,6.017,
                  c=.901,offset=True)
            q.box('Collision',cx,-.23,-.61,w,.763,6.013)
            is_window=i%4 in (1,2,3)
            sealed(p.sub(cx,-.054),w,i,is_window,q.sub(cx,-.054))
            if is_window and i in (1,7,11,15):
                bench(f.sub(cx,.678),q.sub(cx,.678))
            elif is_window and not west and i==2:
                box_of_records(f.sub(cx,.632,0,-3),q.sub(cx,.632,0,-3))
        p.mesh.flush()
    # The north and west short ends remain visible from the public approaches.
    for side in (-1,1):
        x=left if side<0 else right
        g=p.sub(x,-back*.5,a=-side*90)
        for off in ([-1.33,1.33] if west else [-3.55,0.,3.55]):
            windows(g.sub(off,0,1.514),int(2*off)+2,closed=west,
                    q=q.sub(x,-back*.5,a=-side*90).sub(off,0,1.514))


def build(world):
    """Append the ranges to the current campaign assembly."""
    arc=piece('Arcades')
    body=piece('Office')
    tiles=piece('Upper')
    details=piece('Trade')
    collision=piece('Body',True)
    positions=[]
    for west,(grid,desks,d,back) in enumerate((NORTH,WEST)):
        shift=(-84.25,229.50,0.,-90.) if west else (-50.,210.,0.,0.)
        a,b,c,f,q=(mesh.sub(*shift) for mesh in (arc,body,tiles,details,collision))
        loggia(a,q,f,grid,d,west)
        lower(b,q,f,grid,desks,back,west)
        upper(c,q,grid,back,west)
        for i,role in desks.items():
            x=(grid[i]+grid[i+1])*.5
            positions.append(dict(use=('weighing','ledger','registry','tally','dispatch')[role],
                                  at=b.pt(x,0.,0.),yaw=b.a,
                                  entry=b.pt(x-5.,0.,0.)))
    for f in (arc,body,tiles,details,collision):
        name=f.mesh.save()
        for key in sw.mesh_records[name]['materials']:
            if key not in world['materials']:
                raise ValueError((name,key))
    return dict(postern=(-84.25,222.,FLOOR),arcades=len(NORTH[0])+len(WEST[0])-2,floor=FLOOR,desks=positions)
