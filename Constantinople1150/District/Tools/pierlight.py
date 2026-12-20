"""Gallery openings in the main piers, separate from the aisle passages.

Van Nice 18, 31–33 and Lethaby & Swainson pp.151, 215. Model coordinates
are fitted, not surveyed. The section shows ONE offset arch at each end.
The state of the blocking by 1150 is unknown. Put any subset of WN, EN,
WS, ES in INFILL and rebuild from WestFront to compare the closed state.
"""
from stonework import inspection,stop

INFILL=frozenset()
FLOOR=13.40
SPRING=17.67
R=1.01
AXIS=14.75

def widths(w,x,r):
    for left,right in ((-w/2,x-r),(x+r,w/2)):
        assert right>left
        yield (left+right)/2,right-left

def body(a,w,d,height,sx):
    x=AXIS*sx-a.x
    a.box('PaleBrick',0,0,-.721,w,d,FLOOR+.707)
    for u,b in widths(w,x,R+.07):
        a.box('PaleBrick',u,0,FLOOR-.018,b,d,height-FLOOR+.018)
    a.spandrel('PaleBrick',x,0,SPRING,R+.07,d,height,n=42)

def mouth(face,w,d,sx,sy,nave):
    from narthex import revet,panel
    from gallery_order import closure
    # Positive local Y looks out from this end of the passage.
    x=(AXIS*sx-face.x)*face.c
    f=face.sub(x)
    for u,b in widths(w,x,R+.055):
        if nave:
            revet(face.sub(u),b,8.773,'MarbleCut','Verde',base=FLOOR,seed=4+sx)
        else:
            face.box('GoldVault',u,.022,FLOOR,b,.098,23.235-FLOOR)
    f.spandrel('MarbleCut' if nave else 'GoldVault',0,.022,SPRING,R+.055,.094,
               22.15 if nave else 23.235,n=42)
    for side in (-1,1):
        f.box('Proconnesian',side*(R+.126),.09,FLOOR,.27,.218,SPRING-FLOOR,.013,c=.94)
        f.box('Verde',side*(R+.157),.205,FLOOR+.16,.048,.024,SPRING-FLOOR-.38,.005)
        f.box('MarbleCut',side*(R+.124),.099,SPRING-.165,.403,.338,.165,.019)
    f.arch('Black',0,.109,SPRING,R-.013,.18,.321,n=42)
    f.voussoirs('Proconnesian',0,.146,SPRING,R-.017,.162,.26,21,'Pavonazzetto',5,gap=.009)
    f.arch('Giallo',0,.187,SPRING,R+.248,.096,.043,n=42)
    if not nave:return
    # Continue the horizontal stone courses over the head of the arch.
    for z,h,deep,m in [(6.709,.181,.193,'Black'),(6.882,.263,.142,'Giallo'),
                        (7.129,.113,.226,'Proconnesian'),(8.381,.193,.296,'MarbleCut')]:
        f.box(m,0,.023,FLOOR+z,2*R+.105,deep,h,.01,c=.91)
    panel(f,0,.069,FLOOR+7.213,2*R+.11,1.285,'MarbleCut','Verde','Proconnesian')
    panel(f,0,.054,19.087,2*R+.11,1.102,'MarbleCut','Giallo','Pavonazzetto')
    f.slab('MarbleCut',0,-d/2,FLOOR+.012,2*R+.16,d+.148,.184,.009)
    # Stone lining with a return at each impost and continuous tesserae
    # across the curved soffit. No flat plate across the sightline.
    for side in (-1,1):
        a=f.sub(side*(R+.04),-d/2,0,-90 if side==-1 else 90)
        a.box('Proconnesian',0,0,FLOOR,d+.023,.092,SPRING-FLOOR,c=.884)
        revet(a,d-.07,SPRING-FLOOR,'Proconnesian','Verde',base=FLOOR,seed=6+side)
        a.box('MarbleCut',0,.039,SPRING-.161,d,.15,.157,.011)
    f.arch('GoldVault',0,-d/2,SPRING,R-.019,d+.033,.113,n=42)
    for pos in (.29,d-.29):
        f.arch('BlueSmalt',0,-pos,SPRING,R-.032,.174,.04,n=42)
        for edge in (-.098,.098):
            f.arch('RedSmalt',0,edge-pos,SPRING,R-.031,.023,.037,n=42)
    for side in (-1,1):
        f.box('MarbleCut',side*(R-.061),-.131,FLOOR,.172,.294,1.252,.009)
    closure(f.sub(y=-.129),2*R-.26,FLOOR+.02)
    key=('E' if sx>0 else 'W')+('S' if sy>0 else 'N')
    if key in INFILL:
        f.box('PaleBrick',0,-.65,FLOOR,2*R+.15,.62,SPRING+R+.12-FLOOR)
        revet(f.sub(y=-.34),2*R+.06,SPRING+R-FLOOR,'Proconnesian','Verde',base=FLOOR)
    if key=='WN':
        views=[
            stop('Northwest',-23.6662,-4.3229,16.9164,3.1626,-54.9069,3.2)+[82.],
            stop('Northeast',10.7733,-10.0807,17.007,7.4723,-55.9056,3.2)+[82.],
            stop('Reveal',-14.75,-10.,16.19,2,-90,2.1)+[64.],
            stop('Reverse',14.75,-26.1,15.96,5,90,2.1)+[74.],
            stop('South',13.32,7.42,16.15,8,81,2.2)+[76.],
            stop('Late',-14.75,9.18,15.61,6,90,2.4,True,True)+[70.]]
        # F12 stores the optical centre. The review pawn adds 89.9 + 80 cm.
        for view in views:view[3]-=1.699
        inspection('PierFlight',views)
