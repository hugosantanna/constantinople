"""Side aisle chambers, subsidiary colonnades and the returning galleries.
Y positive is liturgical south. X positive leads to the eastern hemicycle.
Dimensions are survey fits, simplified for the playable district.
"""
from marble import *
import gallery_order as order
from aisle_ends import place_ends,return_arch
from exedra import EX,EY,ER,ex_pos,porphyry_and_carving,exedra_skin,exedra_return
def azimuth(u,v):return degrees(atan2(v[1]-u[1],v[0]-u[0]))
def midpoint(u,v):return tuple(.5*(a+b) for a,b in zip(u,v))
def edge(p,u,v,interior=(0.,0.,0.)):
    """A frame with +Y facing the interior of the space, between two points."""
    mid=midpoint(u,v)
    angle=azimuth(u,v)
    left=-(v[1]-u[1])*(interior[0]-u[0])+(v[0]-u[0])*(interior[1]-u[1])
    if left<0:angle+=180
    return p.sub(*mid,angle)
def supports_above():
    order.supports()
    # West gallery over the royal doors retains its own paired shafts.
    column('GalleryPlain',.331,6.047,'Verde',k=2)
    column('AisleJasper',.452,7.71,'Verde')
    column('AisleThessaly',.45,7.71,'Verde',k=4)
    column('GalleryAisle',.292,5.646,'Proconnesian',deep=False)
    column('VestibuleGreen',.294,4.356,'Verde')
    column('UpperRose',.295,4.324,'RedMarble',deep=False)
    p=Frame(Piece('SquarePost'))
    p.box('MarbleCut',0,0,-.01,1.308,1.308,.229,.034,chip=.932)
    p.box('Chalk',0,0,.189,1.198,1.198,.157,.023)
    p.box('Giallo',0,0,.334,1.121,1.121,.198,.022)
    p.box('Proconnesian',0,0,.511,.938,.938,6.232,.043,c=.96,offset=True)
    for i in range(4):
        q=p.sub(a=90*i)
        q.box('Verde',0,.461,.713,.714,.054,5.816,.023,c=.84,offset=True)
        q.box('Pavonazzetto',0,.481,.794,.621,.042,5.651,.019,c=.95,offset=True)
        # One inlay fits between the two mouldings. Its complete rim is
        # outside the dressed face while the bed is mortised into it.
        rosette(q,0,.562,7.039,.171,'Gilt','Porphyry',8)
    p.box('Chalk',0,0,6.639,1.031,1.031,.139,.012)
    p.box('MarbleCut',0,0,6.758,1.126,1.126,.584,.014)
    p.box('Giallo',0,0,7.327,1.239,1.239,.167,.022)
    p.box('MarbleCut',0,0,7.478,1.445,1.445,.266,.021)
    p.mesh.save(False)
def gallery_fence(p,w):
    # Independent coupled order over the western entrance.
    p.box('MarbleCut',0,0,13.368,w+.079,1.136,.481,.028,chip=.52)
    p.box('Verde',0,0,13.739,w+.022,1.166,.105,.014)
    p.box('Chalk',0,0,13.818,w+.078,.289,1.174,.021,c=.932)
    p.box('Pavonazzetto',0,.149,13.943,w-.291,.071,.904,.012,c=.951)
    p.box('MarbleCut',0,.181,14.026,w-.481,.044,.753,.011,c=.966)
    rosette(p,0,.218,14.412,.318,'Chalk','Verde',6)
    p.box('Black',0,0,14.899,w+.027,.36,.079,.013)
    p.box('Chalk',0,0,14.971,w+.066,.429,.117,.017)
def apsidal_order():
    carving=porphyry_and_carving()
    # Each of the four radial pairs has two lower shafts (three openings),
    # six smaller gallery shafts (seven openings) and a separate parapet.
    for sx,sy in product((-1,1),repeat=2):
        key='Hemicycle_'+('E' if sx>0 else 'W')+('S' if sy>0 else 'N')
        p,q=point_pair(key)
        center=(sx*EX,sy*EY,0)
        exedra_skin(p,sx,sy,carving)
        for level in [0,1]:
            n=7 if level else 3
            nodes=[ex_pos(sx,sy,i/n) for i in range(n+1)]
            for i,pos in enumerate(nodes[1:-1]):
                angle=azimuth(center,pos)-90.
                xx,yy,_=pos
                if not level:
                    p.instance('ExedraRed',xx,yy,0.,angle)
                    supports(q,xx,yy,.0,.486,10.49)
                    q.sub(xx,yy,0,angle).box('Collision',0,0,-.03,1.687,1.687,.842)
                else:p.instance('GalleryMintTurn' if i%3 else 'GalleryPlainTurn',
                                 xx,yy,order.TURN_BASE,angle+180.)
            for j,(u,v) in enumerate(zip(nodes,nodes[1:])):
                w=dist(u,v)
                f=edge(p,u,v,center)
                if level:
                    # Determine which side meets the end return after the
                    # local frame has been turned toward the nave.
                    ends=[0.,0.]
                    if j in (0,6):
                        stop=u if j==0 else v
                        side=int(dist(stop,f.pt(.5*w,0,0))<.001)
                        ends[side]=1.014 if j==0 else 1.009
                    order.bay(f,w,True,ends,j%2==1)
                else:
                    f.rod('Iron',(-w*.5,0,10.06),(w*.5,0,10.06),.046,n=16)
                    # Collars where the tie is let into the end pier.
                    if j!=1:
                        for x0,x1 in [(u,v),(v,u)]:
                            if x0 not in (nodes[0],nodes[-1]):continue
                            vdir=unit(minus(x1,x0))
                            depth=min(.81/abs(vdir[0]) if vdir[0] else 5.,
                                      .8855/abs(vdir[1]) if vdir[1] else 5.)
                            def peg(dt):return plus(plus(x0,times(vdir,depth+dt)),(0,0,10.06))
                            p.rod('DullIron',peg(-.076),peg(.022),.123,n=16)
                            p.rod('Bronze',peg(.018),peg(.054),.093,n=16,end=.86)
                            p.rod('Iron',peg(.051),peg(.098),.076,n=16,end=.79)
                    if j==1:
                        at=ex_pos(sx,sy,.5)
                        hang(p.sub(*at),0,0,12.151,3.736,'Lamp_SilverDish',1.)
        # Short wall extensions connect the arc ends to the springers.
        for x,y,_ in (ex_pos(sx,sy,0),ex_pos(sx,sy,1)):
            p.box('GoldVault',x,y,10.463,1.436,1.713,2.936)
            # Above the floor the last block abuts the skew return.
            # Rebate its inner corner so it stays behind the dressed jamb.
            delta=.074 if abs(x)<20. else 0.
            p.box('GoldVault',x-sx*delta,y,13.399,1.436-2.*delta,1.713,10.243)
            bands(p.sub(x,y),1.832,22.673,.0,2.123,1.103)
            # A short return of the panelled wall closes the change from
            # the last radial chord to the rectangular springer.
            f=p.sub(x-.73*sx,y,0,90*sx)
            panel(f,0,.057,18.671,1.726,3.62,'Giallo','Verde','Proconnesian')
            f.box('Giallo',0,.043,22.134,1.712,.132,.572,.015)
            p.box('MarbleCut',x,y,9.816,1.62,1.771,.748,.031)
            p.box('Verde',x,y,-.09,1.347,1.55,10.022,.038,c=.914,offset=True)
            p.box('Proconnesian',x,y,.01,1.526,1.749,.743,.029)
            p.box('MarbleCut',x,y,12.466,1.728,1.871,1.012,.031)
            q.box('Collision',x,y,-.171,1.422,1.618,10.647)
        # Lesser piers at the east and west ends are pierced by a passage on
        # the transverse axis. The broad imperial door and apse stay clear.
        for x0,x1 in [(29.720,33.621),(36.231,38.178)]:
            a=p.sub(.5*(x0+x1)*sx,9.321*sy)
            b=q.sub(.5*(x0+x1)*sx,9.321*sy)
            h=x1-x0
            a.box('PaleBrick',0,0,-.233,h,4.127,23.881)
            b.box('Collision',0,0,-.246,h+.047,4.211,13.689)
            for i in range(4):
                length=4.127 if i%2 else h
                d=h if i%2 else 4.127
                f=a.sub(a=90*i).sub(0,d*.5)
                revet(f,length,8.533,'Proconnesian','Giallo',seed=i+sx+sy)
                f.box('Giallo',0,.027,13.381,length+.014,.047,8.542)
                panel(f,0,.072,8.419,length,4.019,'Giallo','RedMarble','Proconnesian')
                f.box('MarbleCut',0,.012,12.313,length+.026,.112,.339,.012)
                skirt(f,length)
                revet(f,length,8.414,'Verde','Proconnesian',base=13.402,seed=i)
                bands(f,length+.799,22.673,.074,.684,1.103)
                f.box('Giallo',0,.011,21.768,length+.018,.178,.938)
                f.box('GoldVault',0,.01,23.078,length+.031,.173,.576)
        a=p.sub(34.925*sx,9.321*sy)
        for z,top in [(6.548,13.568),(19.022,23.646)]:
            a.spandrel('GoldVault',0,0,z,1.356,4.249,top)
            for s in [-1,1]:
                if z>10:bands(a.sub(0,s*2.067,0,180 if s<0 else 0),2.28,22.673,.074,.684,1.103)
                a.arch('Pavonazzetto',0,s*2.127,z,1.224,.373,.342,n=23)
                a.voussoirs('Chalk',0,s*2.347,z,1.246,.116,.167,21,'Giallo',4)
                for x in [-1.28,1.28]:
                    a.box('MarbleCut',x,s*2.172,z-6.649,.187,.419,6.743,.013,c=.912)
                if z<10:
                    panel(a.sub(0,s*2.167,0,0 if s==1 else 180),0,0,8.231,2.921,4.226)
                    skirt(a.sub(0,s*2.153,0,0 if s==1 else 180),2.944)
        paired(p,q)
def straight_gallery():
    for i in (0,180):
        p=Frame(Piece('SouthernGalleries'+str(i)),0,0,0,i)
        a=p.sub(0,GAUGE,0,180)
        nodes=order.NODES
        for j,(u,v) in enumerate(zip(nodes,nodes[1:])):
            ends=(.134 if j==0 else 0.,.134 if j==6 else 0.)
            order.bay(a.sub(.5*(u+v)),v-u,ends=ends)
            if j<6:a.instance('GalleryMint',v,0,order.BASE)
        order.passage(p)
        # Under the bishops, the bed ends just in front of the gold
        # niche wall (y=16.8475). Keep its outer edge at y=18.412.
        p.box('GoldVault',0,17.6185,22.842,22.807,1.587,.768)
        shell.high_bays(p,1 if i==0 else -1)
        for x in [-2.35,2.35]:
            for y in [20.75,30.95]:
                p.instance('GalleryAisle',x,y,13.388)
        for x0,x1 in [(-11.22,-2.35),(-2.35,2.35),(2.35,11.22)]:
            for y0,y1 in [(20.75,30.95),(30.95,35.26)]:
                a=p.sub(.5*(x0+x1),.5*(y0+y1))
                vault(a,x1-x0,y1-y0,19.03,3.861,'GoldVault','BlueSmalt',12)
            if x0>-10:
                a=p.sub(x0,25.85,0,90)
                a.spandrel('GoldVault',0,0,19.022,5.105,1.238,23.116,rise=3.282)
        shell.middle_cover(p)
        p.mesh.save()

def aisle_light(p,w,style):
    """Ground-storey window bay seen from outside. Daylight passes through
    the actual grilles. An additional row of smaller lights sits in the arch.
    """
    n=max(1,round(w/2.836))
    span=min(n*1.926,w-1.142)
    # Heights of the lower courses and vaults remain tied to the nave.
    top=13.242;wide=w>8.31
    sill=2.576 if wide else 2.193
    p.box('OldBrick',0,0,-.657,w+.014,1.116,sill+.669)
    shell.ashlar(p,w,.522,-.662,4,.486,.197)
    shell.ashlar(p,w,.534,1.281,1,.565,.156,1)
    shell.fabric(p,w,.558,1.873,sill,style,.276)
    a=p.sub(0,-.556,0,180)
    revet(a,w,sill-.024,'Proconnesian','Giallo',seed=style)
    for s in (-1,1):
        x=s*(span+w)*.25;half=(w-span)*.5
        p.box('PaleBrick',x,0,sill-.012,half+.016,1.108,top-sill+.035)
        shell.fabric(p.sub(x),half,.556,sill+.341,12.553,style+round(p.x*7)+s,.474)
        revet(a.sub(x,0),half,7.562-sill,'Pavonazzetto','Verde',base=sill-.013,seed=style+1)
        a.box('End_EndGold',x,.017,7.618,half+.083,.096,5.163)
    def low(z,h,rise,m,stop):
        for j in range(n):
            size=span/n-.269 if n>1 else span-.119
            b=p.sub((j+.5-n*.5)*span/n,0)
            for s in (-1,1):b.box(m,s*(span/n+size)*.25,0,z-.011,(span/n-size)*.5+.01,1.115,stop-z+.018)
            shell.large_light(b,size,1.119,z,z+h,rise,stop,1,m)
    low(sill,3.166 if wide else 3.594,.873,'OldBrick',7.628)
    bands(a,w,7.256,0,.481,.962)
    if wide:
        p.box('OldBrick',0,0,7.605,span,1.113,.487)
        shell.large_light(p,span,1.12,8.078,9.784,2.396,top,3,'PaleBrick')
    else:
        p.box('OldBrick',0,0,7.612,span,1.114,.418)
        low(8.009,2.334,.948,'PaleBrick',top)
    bands(a,w,12.448,0,.397,1.407)
    shell.ledge(p,w,.511,12.931,.274,.176)
def upper_return(p,sx,sy,z,rise,top):
    f=p.sub(27.028*sx,25.841*sy)
    vault(f,13.692,10.079,z,rise,'GoldVault','BlueSmalt',21)
    wreath(f.sub(z=z+rise-.031),1.178)
    for xx0,xx1 in [(18.926,20.192),(20.192,33.864),(33.864,38.312)]:
        for yy0,yy1 in [(17.411,20.822),(20.822,30.861),(30.861,35.324)]:
            if yy0==17.411 or (yy0==20.822 and xx0==20.192):continue
            f=p.sub(.5*(xx0+xx1)*sx,.5*(yy0+yy1)*sy)
            vault(f,xx1-xx0+.017,yy1-yy0+.017,z,rise-.029,'GoldVault','RedSmalt',12,False)
    # Keep the eastern and western return vaults behind the circular
    # order, with their transverse arches bearing at the new impost.
    height=order.TURN_SPRING
    x,y,_=ex_pos(sx,sy,5/7.)
    # Segment beside the exedra ends on the transverse arch. Match its
    # footprint so the turn fits beneath the roof with no hanging edges.
    for y0,y1 in [(11.284,abs(y)),(abs(y),20.822)]:
        a=p.sub(34.527*sx,.5*(y0+y1)*sy)
        vault(a,7.572,y1-y0,height,2.394,'GoldVault','BlueSmalt',17,False)
    left=abs(x)+.723
    right=37.865
    centre=.5*(left+right)
    r=.5*(right-left)
    a=p.sub(centre*sx,y)
    a.spandrel('GoldVault',0,0,height,r,.466,top,n=32,rise=2.38)
    a.arch('BlueSmalt',0,0,height,r-.051,.499,.114,n=32,rise=2.329)
    # A new impost at the outer wall and a corbel from the abacus on
    # the gallery side. No exposed block surrounding a green shaft.
    a.box('GoldVault',(r+.345)*sx,0,13.422,.71,.911,height-13.407)
    a.box('MarbleCut',(r+.345)*sx,0,height-.197,.881,.972,.206,.024)
    a.box('GoldVault',(r+.345)*sx,0,height-.006,.71,.897,top-height+.019)
    a.box('MarbleCut',-(r+.172)*sx,0,height-.099,.493,.579,.108,.014,c=.941)
    a.box('GoldVault',-(r+.172)*sx,0,height,.368,.463,top-height+.008)

def outer_wings():
    """Eastern and western aisle quadrants. The rear edge follows the curved
    gallery perimeter. The open centre remains free of flat ceilings.
    """
    place_ends()
    from bridge import pier_passages
    pier_passages()
    for sx,sy in product([-1,1],repeat=2):
        key=('East' if sx==1 else 'West')+('South' if sy==1 else 'North')
        p,q=point_pair('OuterBay'+key)
        lo=18.941;hi=38.479 if sx==1 else 38.371
        cx=.5*(lo+hi);w=hi-lo
        f=p.sub(cx*sx,35.304*sy,0,0 if sy==1 else 180)
        # The largest bay is between the two square-column lines.
        # Service margins narrow into the stair piers at either side.
        divisions=[lo,21.074,32.764,hi]
        for i,(u,v) in enumerate(zip(divisions,divisions[1:])):
            a=f.sub(sx*sy*(.5*(u+v)-cx))
            if i==1:
                aisle_light(a,v-u,sx*29+sy+i)
                shell.small_strip(a,v-u,27*sx+sy)
            elif i==2:
                aisle_light(a,v-u,i+sx)
                shell.light_strip(a,v-u,style=3+sy)
            else:
                a.box('OldBrick',0,0,-.653,v-u+.013,1.119,23.799)
                shell.ashlar(a,v-u,.535,-.663,5,.491,.199)
                shell.fabric(a,v-u,.565,2.166,22.618,sx*5+sy,.76)
                revet(a.sub(0,-.561,0,180),v-u,7.626,seed=i)
                a.box('End_EndGold',0,-.55,7.621,v-u,.082,15.419)
            p.mesh.flush()
        q.box('Collision',cx*sx,35.248*sy,-.346,w+.088,1.237,13.812)
        if sx>0:
            for i,(u,v) in enumerate(((7.511,12.663),(12.663,19.331),(19.331,32.448),(32.448,35.889))):
                t=p.sub(38.562,sy*.5*(u+v),0,-90)
                width=v-u
                if i==2:
                    aisle_light(t,width,sx+sy+i)
                    shell.light_strip(t,width,style=sy,centre=True)
                elif i==1:
                    aisle_light(t,width,8+sy)
                    shell.small_strip(t,width,sy)
                else:
                    t.box('PaleBrick',0,0,-.61,width+.011,1.121,23.796)
                    # Terminate the inner gold and marble inside the
                    # sidewall masonry, clear of both weather faces.
                    cut=.112 if i==3 else 0.
                    masonry=t.sub(0,-.556,0,180).sub(-sy*cut*.5)
                    revet(masonry,width-cut,7.611,'Proconnesian','Verde',seed=i)
                    masonry.box('End_EndGold',0,.017,7.574,width-cut,.09,15.599)
                    shell.ashlar(t,width,.538,-.634,5,.489,.176)
                    shell.fabric(t,width,.566,1.923,22.311,sy*41+i,.763)
                    if i==3:
                        blind_arch(t,.146,.548,4.095,1.083,2.944,'OldBrick','Mortar')
                    shell.ledge(t,width,.552,22.478,.306,.212)
                p.mesh.flush()
            q.box('Collision',38.515,sy*21.718,-.52,1.237,28.362,13.712)
        else:
            a=p.sub(37.534*sx,22.913*sy,0,-90)
            for i in range(3):
                u=8.625*(i-1)
                a.box('End_EndGold',u,0,8.348,8.664,.214,4.546)
                a.box('PaleBrick',u,-.76,13.094,8.668,1.733,10.611)
                blind_arch(a,u,.112,15.324,5.145,4.677,'PaleBrick','Glass',3,True)
                bands(a.sub(u,0),8.627,20.859,.134,.317,1.281)
        # Ground at the outer quadrants, aligned with the two cut floor tiles
        # beside the central vaulted passage.
        x0,x1=(11.199,38.559) if sx>0 else (-37.653,-11.199)
        y0,y1=(17.371,35.338) if sy>0 else (-35.338,-17.371)
        q.slab('Collision',.5*(x0+x1),.5*(y0+y1),-.006,x1-x0+.018,y1-y0+.017,.358)
        floor_field(p,19.023 if sx>0 else -37.651,38.523 if sx>0 else -19.023,y0,y1,-.007,1.772,2.362)
        p.slab('MarbleCut',18.967*sx,25.86*sy,-.011,.246,17.982,.294,.019,c=.899)
        p.slab('Verde',29.239*sx,25.85*sy,.008,20.754,.262,.096,.007,c=.87,offset=True)
        p.slab('Black',28.153*sx,25.679*sy,.009,18.298,.067,.074,.004,c=.9)
        p.slab('Verde',28.153*sx,25.128*sy,.011,.322,19.42,.113,.011,c=.926,offset=True)
        # Square columns at each church end, circular towards the main pier.
        for i,(x,y) in enumerate([(20.192,20.822),(20.192,30.861),(33.864,20.822),(33.864,30.861)]):
            f=p.sub(x*sx,y*sy)
            if i>1:
                f.instance('SquarePost')
                q.box('Collision',x*sx,y*sy,-.003,1.111,1.117,7.811)
            else:
                f.instance('AisleThessaly' if sx*sy>0 else 'AisleJasper')
                supports(q,x*sx,y*sy,0,.459,7.811)
            f.instance('GalleryAisle',0,0,13.412)
        x=[20.192,33.864];y=[20.822,30.861]
        # Domical quadrants bounded by elliptical longitudinal arches.
        for layer in range(2):
            z,top,rise=(7.721,12.893,4.936) if layer==0 else (19.04,23.382,4.124)
            for i in range(4):
                a=p.sub(27.028*sx,25.841*sy,0,90*i)
                r,d=((x[1]-x[0])*.5,(y[1]-y[0])*.5) if i%2==0 else ((y[1]-y[0])*.5,(x[1]-x[0])*.5)
                if layer==0:
                    a.rod('Iron',(-r,d,z-.121),(r,d,z-.121),.039,n=12)
                    for s in (-1,1):
                        a.rod('DullIron',((r-.672)*s,d,z-.121),((r-.753)*s,d,z-.121),.086,n=12)
                    continue
                a.spandrel('GoldVault',0,d,z,r,.904,top,n=28,rise=rise-.297)
                for s in [-1,1]:
                    a.arch('BlueSmalt',0,d+s*.467,z,r-.106,.133,.154,n=32,rise=rise-.453)
                    a.arch('RedSmalt',0,d+s*.481,z,r+.057,.139,.071,n=32,rise=rise-.309)
                a.rod('Iron',(-r,d,z-.121),(r,d,z-.121),.044,n=9)
            if layer==0:
                return_arch(p,q,sx,sy)
                exedra_return(p,sx,sy)
            else:
                upper_return(p,sx,sy,z,rise,top)
            # Roof slab cut to the actual curved edge. No opening to the sky
            # between the three-chord order and seven-chord gallery.
            count=7 if layer else 54
            xy=[ex_pos(sx,sy,i/count,r=ER-(.32 if layer else .44))[:2] for i in range(count+1)]
            xy+=[(30.67*sx,10.831*sy),(38.504*sx,10.697*sy),(38.504*sx,35.783*sy),(18.923*sx,35.783*sy)]
            ht=13.396 if layer==0 else 23.518
            p.floorpoly('End_EndGold' if not layer else 'GoldVault',xy,ht,ht-top+.134)
            # End the upper stone at the lower course. The curved edge
            # is visible from the nave and needs a single finish per course.
            p.floorpoly('Proconnesian' if layer==0 else 'GoldVault',xy,ht+.049,.049,c=.92)
        shell.end_cover(sx,sy)
        hang(p,27.028*sx,25.841*sy,12.809,3.81,'Polykandelon_Cross',1.)
        lamp(p.pt(27.13*sx,25.92*sy,8.64),'SkyFill',253.,1114,4820)
        # Close inspection can put every window outside the frame and
        # lose the reflected daylight on the medallion. Use the existing
        # window schedule. The falloff ends below the roof at 23.44 m.
        lamp(p.pt(27.028*sx,25.841*sy,19.4),'SkyFill',48.,404,5020)
        lamp(p.pt(34.41*sx,15.474*sy,7.622),'SkyFill',137.,814,4620)
        paired(p,q)
def closing_gates():
    # Covers the exposed exterior junction between the narthex and walk.
    for sign in [-1,1]:
        p,q=point_pair('WindowReturns'+str(int(sign>0)),-51.135,35.706*sign,0,180 if sign<0 else 0)
        p.box('OldBrick',0,0,9.316,7.818,1.496,5.327)
        shell.fabric(p,7.617,.756,9.496,14.31,round(sign)*437,.514)
        p.box('Lead',0,0,14.603,8.189,1.914,.212,.028)
        for sx in [-1,1]:
            p.box('RedBrick',3.75*sx,0,-.646,1.022,1.642,15.354)
            q.box('Collision',3.75*sx,0,-.708,1.062,1.672,15.512)
        blind_arch(p,0,.788,10.273,4.476,3.36,'OldBrick','Glass',3,True)
        paired(p,q)
def aisle_west_east():
    inspection('Joined',[
        stop('Arrival',-45.099,0,0,8,0,1.82),
        stop('Inside',-33.821,0,0,11,0,1.317,False),
        stop('Light',-24.345,.821,0,15,32,1.312,False),
        stop('Curve',-17.721,6.63,0,22,56,1.241,False),
        stop('_Centre',1.17,1.261,0,11,2,.031,False),
        stop('King',9.44,8.089,0,-31,52,1.41,False),
        stop('Near',.27,13.09,0,22,97,1.21,False),
        stop('Ground',0,25.876,0,17,176,1.21,False),
        stop('Through',-16.611,25.889,0,8,179,1.07,False),
        stop('NewBays',-27.331,25.815,0,13,174,1.334,False),
        stop('_Rear',-32.421,28.12,0,7,178,.08,False),
        stop('Out',-42.413,28.148,0,3,180,1.211,False)])
    inspection('Returns',[
        stop('Aisle',-30.064,27.422,0,16,0,1.691),
        stop('Balconies',-15.082,-5.173,0,28,157,1.416),
        stop('Gallery',-9.541,-8.958,0,28,71,1.572),
        stop('Arc',-21.473,9.013,0,30,118,1.471),
        stop('Porphyry',-23.431,19.902,0,24,-15,1.693),
        stop('Chamber',-31.786,28.184,0,23,15,1.77),
        stop('ToPier',-21.01,25.88,0,13,5,1.69),
        stop('Above',-25.871,23.27,0,74,69,1.446),
        stop('Court',-87.41,10.64,0,18,-9,1.655),
        stop('RearView',-32.568,42.345,0,27,-48,1.516)])
    # Match the upper order from the playable floor and from fixed
    # architectural cameras. GalleryFlight uses the eye-height convention
    # of RenewalFlight. No gallery floor navigation is assumed here.
    def look(label,eye,aim,angle,seconds=2.54):
        x,y,z=eye
        a,b,c=aim
        pitch=degrees(atan2(c-z,hypot(a-x,b-y)))
        yaw=degrees(atan2(b-y,a-x))
        return stop(label,x,y,z-1.699,pitch,yaw,seconds)+[angle]
    inspection('GalleryStudy',[
        look('TwoOrders',(-.394,4.632,1.699),(0.,-17.1,13.08),62.,3.),
        look('Northern',(-4.81,1.94,1.699),(-1.625,-16.774,21.19),21.),
        look('Thessalian',(-6.651,-1.034,1.699),(-4.875,16.774,21.13),11.),
        look('Pairs',(-6.651,-1.034,1.699),(-3.25,17.13,14.527),17.),
        look('Porphyry',(-22.197,-.825,1.699),(-24.023,-18.03,14.34),58.),
        look('Curved',(-20.46,1.233,1.699),(-25.425,18.30,20.95),21.),
        look('Return',(18.3,-1.925,1.699),(25.425,-18.3,20.62),29.)])
    inspection('GalleryFlight',[
        look('Arcade',(.753,1.312,18.22),(0.,16.952,18.31),83.,3.),
        look('Marbles',(1.625,12.433,20.59),(1.625,16.774,21.23),57.),
        look('Birds',(-1.625,-13.83,21.587),(-1.625,-16.774,21.719),47.),
        look('Cipher',(4.875,15.05,20.317),(4.875,16.929,20.316),35.),
        look('Diamonds',(-3.25,-14.171,14.647),(-3.25,-17.21,14.559),58.),
        look('Carving',(-3.25,-19.944,14.705),(-3.25,-17.434,14.54),64.),
        look('Barrel',(-8.341,19.215,16.52),(-.204,19.14,20.88),71.),
        look('Hemicycle',(22.747,8.538,17.71),(25.138,18.409,18.435),78.),
        look('Jamb',(22.23,-14.49,19.99),(20.72,-17.898,21.21),67.),
        look('Impost',(-32.807,18.785,17.896),(-29.82,15.917,20.625),72.)])

def galleries():
    supports_above();apsidal_order();straight_gallery();outer_wings();closing_gates();aisle_west_east()
