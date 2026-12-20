"""An imagined court in the east Senate Hall. The historic evidence
supports the porch, not a surviving plan for the hall or this session.
Local origin is the threshold, +Y toward the square, -Y into the building.
"""
from verger import *
from functools import partial
import civic_fittings as civic
bench=partial(civic.seat,style='Senate')
from scholars import scribe,chest
from civic_stone import council_path
from courtlight import hang,standard
from courtcloth import hanging

WIDTH=29.86
LENGTH=29.48
HEIGHT=17.833
WALL=1.32
STEP=.144

def returns(p,q,w,back=False):
    """Six bays with paired open lights above the exterior sill.
    The marble facing stops at the jambs.
    """
    bay=w/6
    p.box('PaleBrick',0,-WALL/2,-1.31,w,WALL,10.23,c=.887)
    q.box('Collision',0,-WALL/2,-1.31,w,WALL,19.14)
    a=p.sub(y=-WALL,a=180)
    b=q.sub(y=-WALL,a=180)
    a.box('Limestone',0,.027,0,w,.29,.654,.027,c=.818)
    for j in range(6):
        x=(j-2.5)*bay
        f=p.sub(x,-WALL/2)
        light=2.83
        for s in (-1,1):
            f.box('PaleBrick',s*(bay+light)/4,0,8.912,(bay-light)/2,WALL,HEIGHT-8.912,c=.874)
        real_window(f,light,WALL,8.912,4.12,1.31,2,'PaleBrick','Proconnesian',HEIGHT,
                    None,'Limestone',False,True)
        f.box('Proconnesian',0,.678,8.677,3.391,.56,.246,.031)
        f.arch('OldBrick',0,.682,13.032,1.51,.292,.391,n=31,rise=1.41)
        f.arch('Limestone',0,.74,13.032,1.866,.302,.118,n=31,rise=1.766)
        f.voussoirs('Proconnesian',0,-.694,13.05,1.486,.233,.283,23,'Verde',5,rise=1.386)
        f.box('Chalk',0,-.717,8.784,3.251,.403,.183,.017)
        u=a.sub(x)
        panel(u,0,.038,.654,bay-.45,3.79,'Proconnesian','Verde','Pavonazzetto')
        u.box('Cream',0,.023,4.404,bay-.024,.145,4.221,.012,c=.837)
        for k in (-1,1):
            u.box('MarbleCut',k*1.417,.11,8.973,.174,.218,4.103,.015)
        if j<5:
            col=u.sub(bay/2)
            col.box('Proconnesian',0,.088,.046,.65,.57,15.123,.021,c=.927)
            col.box('Limestone',0,.108,.013,.901,.728,.926,.035,chip=.59)
            col.box('MarbleCut',0,.109,14.756,1.16,.751,.529,.028)
            col.box('Chalk',0,.124,15.249,1.395,.871,.251,.019)
            b.box('Collision',x+bay/2,.121,-.064,.857,.637,15.464)
        if j in (1,4):
            hanging(u,0,.421,7.956,1.882,3.015,0,folds=4,seed=j)
            for k in (-1,1):
                u.rod('Iron',(k,0,7.899),(k,.458,8.013),.044,n=8)
        else:
            civic.tablet(u,0,.14,6.367,.79,'Verde','Pavonazzetto',10)
    for h in (4.231,8.169,15.422):
        bands(a,w,h,.086,.224,1.09)
    for j in range(6):
        x=(j-2.5)*bay
        u=p.sub(x)
        u.box('Blocks',0,.036,-1.38,bay-.012,.342,2.12,.024,c=.792,chip=.812,offset=True)
        u.box('Limestone',0,.044,.681,bay,.446,.283,.017)
        blind_arch(u,0,.038,1.328,bay-.952,5.572,'Limestone','Chalk')
        panel(u,0,.113,1.341,bay-1.238,3.714,'Chalk','Verde','Proconnesian')
        civic.tablet(u,0,.23,4.993,.712,'Proconnesian','Verde',8+j%3)
        if j%2 and not back:
            bench(p,q,x,1.067,-.718)
            pots(p,x-1.633,1.125,-.714,1,'Nettle',1.182,600+j)
        for s in (-1,1):
            u.box('OldBrick',s*(bay/2-.155),.146,-.72,.302,.624,HEIGHT+.666,.013,c=.92)
            for z in (.71,4.211,7.318,14.92):
                u.box('Chalk',s*(bay/2-.155),.157,z,.314,.712,.191,.019)
    bands(p,w,7.337,.19,.31,1.06)
    decorated_rim(p.sub(y=.248),w,HEIGHT-.511,1.08)
    p.mesh.flush()

def facade(p,q):
    # Preserve the west axis, without the former solid block behind the doors.
    w=WIDTH
    half=2.636
    # Three groups of deeply recessed transennae. Carry the returned
    # windows through the wall so the aisle and square share daylight.
    for s in (-1,1):
        length=w/2-half
        u=s*(w/2+half)/2
        p.box('OldBrick',u,-WALL/2,-1.14,length,WALL,9.975,c=.873)
        q.box('Collision',u,-WALL/2,-1.14,length,WALL,HEIGHT+1.14)
        a=p.sub(u,-WALL,a=180)
        revet(a,length,8.018,'Proconnesian','Pavonazzetto',seed=41+s)
        for j in range(3):
            dx=length/3.
            x=s*(half+dx*(.5+j))
            a=p.sub(x)
            a.box('Limestone',0,.019,-1.14,dx,.384,1.781,.028,c=.783,chip=.82)
            panel(a,0,.092,.622,dx-.311,6.972,'Proconnesian','Verde','Porphyry' if j!=1 else 'Pavonazzetto')
            if j==2:
                a.box('OldBrick',0,-WALL/2,8.821,dx,WALL,HEIGHT-8.821,c=.881)
                u=a.sub(y=-WALL,a=180)
                blind_arch(u,0,.048,9.131,2.886,5.002,'Limestone','Verde')
                civic.tablet(u,0,.181,11.67,.791,'Giallo','Porphyry',10)
                for f in [a.sub(y=.035,z=9.051),a.sub(y=.143,z=1.419)]:
                    blind_arch(f,0,0,0.,3.003,5.058,'Proconnesian','Pavonazzetto')
                    civic.tablet(f,0,.104,2.497,.894,'Chalk','Verde',10)
                a.box('OldBrick',s*1.591,.14,-.841,.731,.671,HEIGHT+.802,.019,c=.853)
                for h in [.742,4.239,7.317,14.924]:
                    a.box('Chalk',s*1.591,.151,h,.782,.758,.194,.019)
            else:
                light=2.68
                if j==0:
                    civic.tablet(a,0,.208,4.237,1.068,'Giallo','Verde',12)
                for k in (-1,1):
                    a.box('OldBrick',k*(dx+light)/4,-WALL/2,8.817,(dx-light)/2,WALL,HEIGHT-8.817,c=.873)
                real_window(a.sub(y=-WALL/2),light,WALL,8.834,3.189,1.214,2,'OldBrick','Chalk',HEIGHT,None,'Limestone',True)
                a.arch('Pavonazzetto',0,.075,12.07,1.393,.261,.327,n=25,rise=1.471)
                a.box('Chalk',0,.132,8.547,3.399,.541,.291,.024)
            for k in (-1,1):
                a.box('MarbleCut',k*(dx-.19)*.5,.079,.044,.202,.345,8.044,.021,c=.807)
        for z in (.239,7.924,14.421):
            bands(p.sub(s*8.783),length,z,.193,.227)
    p.box('OldBrick',0,-WALL/2,7.72,2*half,WALL,1.207,c=.851)
    civic.portal(p.sub(y=-WALL/2),q.sub(y=-WALL/2),2*half,7.791,WALL,True,
            'Consistorium','Proconnesian',False)
    real_window(p.sub(y=-WALL/2),2*half,WALL,8.916,4.466,1.064,3,
                'OldBrick','Proconnesian',HEIGHT,None,'Limestone',True)
    for f in [p,p.sub(y=-WALL,a=180)]:
        f.box('Chalk',0,.065,8.633,5.71,.49,.241,.024)
        bands(f,w,15.432,.074,.29,1.12)
    # Return both springers into the masonry. Close the exposed brick
    # below the eaves with an independent projecting course.
    decorated_rim(p.sub(y=.045),w,HEIGHT-.499,1.078)
    p.mesh.flush()

def chamber():
    from palace import SENATE
    civic.senate_column('CuriaOrder',.472,10.212,'Verde','MarbleCut',porch=False)
    p,q=point_pair('CouncilChamber',*SENATE)
    p.slab('PaleFlags',0,-15.126,-.023,27.64,28.214,.561,c=.83)
    q.slab('Collision',0,-15.126,0.,27.64,28.214,.624)
    # Polychrome tablets along the west aisle and a raised bench at the east.
    for j in range(5):
        y=-3.401-j*3.65
        council_path(p,0,y,.007,3.573,'Pavonazzetto' if j%2 else 'Chalk')
    for s in (-1,1):
        for u,m,b in [(1.93,'Black',.19),(2.234,'Giallo',.412),(2.611,'Verde',.315)]:
            p.slab(m,s*u,-10.797,.002,b,18.914,.122,.011,c=.841)
        for j in range(4):
            y=-4.116-4.258*j
            banded_floor(p,s*7.97,y,-.003,10.335,4.204,'Proconnesian','Verde','Giallo')
        # A hearing in preparation. Seats face across the central aisle.
        for j in range(4):
            y=-6.144-3.671*j
            for offset in (4.901,9.866):
                x=s*offset
                bench(p,q,x,y,.005,90*s)
            if j in (0,3):standard(p,q,s*3.978,y,.012,42*s,1.646)
        scribe(p,q,4.3*s,-18.618,180+15*s,0 if s==1 else 1)
        chest(p,q,9.3*s,-19.17,12*s)
        scribe(p,q,8.768*s,-3.442,19*s,2)
        # Aisle piers carry the central timber ceiling and tie beams.
        for j in range(5):
            y=-4.752-j*4.917
            x=7.175*s
            p.instance('CuriaOrder',x,y,0)
            supports(q,x,y,-.028,.493,10.212)
            a=p.sub(x,y)
            a.box('Chalk',0,0,10.192,1.387,1.521,.457,.028)
            a.box('Cream',0,0,10.621,.729,.931,5.209)
            if j<4:
                a=a.sub(y=-2.4585,a=90)
                a.spandrel('Cream',0,0,10.62,2.094,.931,15.83,n=32)
                a.arch('Verde',0,0,10.62,2.031,1.034,.178,n=31)
                for k in (-1,1):
                    a.voussoirs('MarbleCut',0,.466*k,10.62,2.16,.207,.291,21,'Verde',4)
        # End half-bays run into the thick end walls, on corbels.
        for y0,y1 in [(-1.262,-4.406),(-24.761,-28.223)]:
            a=p.sub(s*7.175,(y0+y1)/2,a=90)
            radius=(y0-y1)/2
            a.spandrel('Cream',0,0,10.62,radius,.931,15.83,n=25)
            a.arch('Verde',0,0,10.62,radius-.063,1.034,.178,n=27)
            for k in (-1,1):
                a.voussoirs('MarbleCut',0,.466*k,10.62,radius+.066,.207,.291,17,'Verde',4)
        for end in (-1.321,-28.159):
            p.box('MarbleCut',s*7.175,end,10.238,1.579,.937,.434,.031)
            p.box('Limestone',s*7.175,end,9.81,1.151,.719,.461,.022)
        p.box('Limestone',s*7.175,-14.74,15.697,1.147,27.39,.633,.042)
    # Low tiers and council chairs. The gap at the sides leads behind.
    for j in range(3):
        h=STEP*(j+1)
        y=-20.397-j*.407
        d=y+26.682
        for f,m in ((p,'MarbleCut'),(q,'Collision')):
            f.slab(m,0,y-d/2,h,12.482-.814*j,d,.232,.018 if f is p else 0)
        p.box('Verde',0,y-.021,h-.123,12.473-.814*j,.061,.062,.004)
    for j in range(5):
        x=(j-2)*1.65
        p.instance('ClerksSeat',x,-24.39,STEP*3,0,1.13)
        q.box('Collision',x,-24.39,.428,.697,.622,1.084)
    for s in (-1,1):
        hanging(p,s*2.428,-27.431,8.391,3.637,6.733,0,folds=7,seed=45+s)
        for t in (-1,1):p.rod('Bronze',(s*2.428+t*1.827,-28.222,8.45),(s*2.428+t*1.827,-27.342,8.45),.069,n=9)
        standard(p,q,s*4.61,-22.712,.437,0,2.)
    # Timber lattice on the load-bearing lines. Panel joints aligned to
    # transverse beams rather than repeating the exterior vault.
    p.slab('Cedar',0,-14.74,17.728,27.463,27.394,.535,c=.784)
    for j in range(11):
        y=-2.293-j*2.491
        p.box('Cedar',0,y,16.241,27.87,.392,.976,.024,c=.737,grain=1)
        p.box('Giallo',0,y,16.299,27.861,.432,.06,.006,c=.811)
        if j==10:break
        for i in range(11):
            x=(i-5)*2.454
            f=p.sub(x,y-1.245)
            f.box('Wood',-1.226,0,16.502,.249,2.224,.734,.016,c=.751,grain=2)
            f.slab('Cedar',0,0,17.61,2.456,2.507,.551,c=.869,grain=1)
            f.slab('Pine',0,0,17.149,1.875,1.84,.133,.019,c=.879,grain=2)
            f.drum('Bronze',0,0,16.877,.373,.149,n=24,b=.028)
            f.round('Gilt',0,0,16.819,.179,.127,n=14)
        if j in (1,4,7,9):
            hang(p,0,y,16.259,5.76,'Rails',2.65,1.568)
            for s in (-1,1):
                hang(p,s*10.246,y,16.27,4.12,'Flask',1.911,1.326)
                lamp(p.pt(s*11.,y,9.),'SkyFill',482,1218,5520)
        p.mesh.flush()
    paired(p,q)
