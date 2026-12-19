"""Two contrasting courts. A paved military yard and a private orchard.
Keep a broad cross path between the sheltered seats and the marble porch.
"""
from verger import *
from functools import partial
import civic_fittings as civic
bench=partial(civic.seat,style='Garden')
from courtlight import hang
from palace import COURT

def pool(p,q,x,y):
    a,b=inset(p,q,x,y)
    # A dry walk on all four sides, stone bench on the outer edge. Water
    # runs over the central lip into a separate polygonal basin below.
    b.drum('Collision',0,0,-.173,2.821,.795,n=16,smooth=False,a=11.25)
    a.drum('Verde',0,0,-.122,2.816,.344,n=16,b=.024,smooth=False,a=11.25)
    a.drum('GreenSmalt',0,0,.208,2.541,.104,n=32,c=.561)
    a.drum('Water',0,0,.327,2.437,.143,n=32,c=.842)
    for j in range(16):
        f=a.sub(a=22.5*j)
        f.box('Porphyry',0,2.551,.186,1.041,.312,.349,.018,c=.811,offset=True)
        f.box('Pavonazzetto',0,2.555,.511,1.068,.382,.119,.023,c=.875,offset=True)
        f.box('Chalk',0,2.711,.276,.924,.063,.161,.011,c=.843)
        f.box('Verde',0,2.743,.328,.817,.027,.048,.01)
        for s in (-1,1):
            f.rod('RedMarble',(s*.384,2.752,.355),(s*.384,2.776,.355),.048,n=8)
    a.lathe('Proconnesian',0,0,.319,[(0,.638),(.071,.72),(.119,.727),(.228,.578),
        (.301,.386),(.372,.353),(.574,.301),(.668,.366),(.744,.386),(.857,.449),
        (1.016,.702),(1.254,1.053),(1.331,1.147),(1.431,1.131),(1.449,.98),
        (1.353,.931),(1.218,.694),(1.165,.412),(1.147,.061)],56,c=.949)
    for r,z,m,w in [(.662,.526,'Verde',.034),(.372,.676,'Giallo',.041),
                    (.369,1.058,'Verde',.051),(.831,1.411,'Giallo',.036),(1.137,1.728,'Verde',.038)]:
        a.ring(m,0,0,z,r,w,48,7)
    a.drum('Water',0,0,1.623,1.061,.137,n=48)
    a.lathe('Bronze',0,0,1.714,[(0,.165),(.11,.176),(.134,.087),(.25,.112),(.315,.059)],16)
    for j in range(8):
        f=a.sub(a=j*45+11.25)
        f.rod('Bronze',(0,.005,1.878),(0,.221,1.944),.034,n=9)
        for top in (False,True):
            for k in range(13):
                def pt(i):
                    t=i/13
                    if top:return (.008*sin(t*6),.211+.502*t,1.946+.31*t-.499*t*t)
                    return (.018*sin(t*7),1.028+.444*t,1.77+.09*t-1.387*t*t)
                f.rod('Water',pt(k),pt(k+1),(.029 if top else .044)*(1-.029*k),n=6)
            high=1.758 if top else .473
            r=.715 if top else 1.473
            for i in range(2):
                f.ring('Water',0,r,high,.079+.079*i,.009,16,5,c=.956)
            for i in range(8):
                u,v,h=circle(0,r,.05+f.rng.random()*.09,i*2.4,high+f.rng.random()*.057)
                f.round('Water',u,v,h,.008+i*.0011,n=6)
    p.mesh.flush()

def bower(p,q,x,y):
    # A shallow timber bower with tied vines. The green canopy is separate
    # from the posts. Leave a gap above the rim of the two parallel beds.
    a,b=inset(p,q,x,y)
    for side in (-1,1):
        bed(a,b,side*2.744,0,1.631,10.791,.0)
        for j in range(4):
            t=(j-1.5)*3.183
            f=a.sub(side*2.331,t)
            f.box('MarbleCut',0,0,.118,.424,.424,.416,.023,c=.792,chip=.849)
            f.box('Cedar',0,0,.471,.194,.19,3.041,.021,c=.677)
            f.box('Bronze',0,0,.548,.212,.208,.176,.01)
            f.box('Wood',0,0,3.419,.463,.67,.198,.026,grain=2)
            for s in (-1,1):
                f.beam('Cedar',(0,0,2.736),(0,s*.882,3.62),.118,.143)
            f.beam('Cedar',(0,0,2.712),(-side*.863,0,3.727),.127,.16)
            vine=[(.136*cos(i*.974),.147*sin(i*.974),.213+i*.179) for i in range(21)]
            for k in range(20):f.rod('Wood',vine[k],vine[k+1],.026,n=6,c=.629)
            for k in range(4):
                herbs(f,f.rng,*vine[9+3*k],'Twig',1.311)
        a.box('Cedar',side*2.336,0,3.578,.23,11.796,.201,.024,grain=2)
        bench(a,b,side*1.333,0,.018,90*side)
    for j in range(18):
        u=a.sub(y=(j-8.5)*.656)
        u.box('Wood',0,0,3.781,5.861,.127,.166,.012,c=.726,grain=1)
        for i in range(6):
            xx=(i-2.5)*.943
            u.box('Cedar',xx,0,3.94,.082,.731,.074,.007,c=.721,grain=2)
            if u.rng.random()<.25:continue
            herbs(u,u.rng,xx,.015,3.897,'Twig',u.rng.uniform(1.614,2.812))
            if not i%3:herbs(u,u.rng,xx-.18,.021,3.921,'Herb',1.993)
    for s in (-1,1):
        hang(a,0,s*3.608,3.789,2.724,'Flask',1.887,1.07)
        pots(a,s*1.622,-4.742*s,.011,0,'Bloom',1.425,192+s)
    p.mesh.flush()

def pleasance():
    p,q=point_pair('WaterCourts',0,0,COURT)
    # Sightlines from the two doorways stay open below the cypress crowns.
    for s in (-1,1):
        x=47.816+s*6.362
        for j,y in enumerate((160.234,176.847)):
            bed(p,q,x,y,2.894,5.151)
            tree(p,'Pillar' if s==1 else 'Spire',x-.094,y-.484,.227,17+j*91+s,1.264+.138*j)
            pots(p,x+.584*s,y+1.836,.219,1,'Bloom',1.518,24+j+s)
            bench(p,q,x,y+(3.492 if j==0 else -3.492),.018,0 if j==0 else 180)
    drinking_water(p,q,26.7,185.232,.011,180.)
    # Garden quadrants. The canopy falls to the west of the processional
    # path and the two eastern pockets frame the porch at the right turn.
    bower(p,q,38.338,204.897)
    pool(p,q,38.435,227.277)
    for j in range(2):
        y=204.753+j*22.658
        x=54.982
        bed(p,q,x,y,5.836,11.772)
        for k in range(3):
            px=x+(-1)**(j+k)*.848
            py=y+(k-1)*4.126
            form=(('Orchard','Fig','Pillar'),('Pillar','Orchard','Spire'))[j][k]
            tree(p,form,px,py,.238,49+k*72+27*j,1.147+.152*j-.084*k)
        for s in (-1,1):
            bench(p,q,x+s*1.447,y+6.986*(-1 if j else 1),.018,180 if j else 0)
            pots(p,x+1.241*s,y-6.681*(-1 if j else 1),.023,(j+1)%3,'Fern',1.771,48+j+s*8)
    for s in (-1,1):
        y=227.153+s*4.454
        bed(p,q,38.591,y,9.312,1.771)
        for j in range(3):
            tree(p,'Spire' if j!=1 else 'Pillar',35.207+j*3.362,y,.262,71*j+51*s,1.299+j*.121)
        bench(p,q,38.487+s*4.116,227.192,.009,90*s)
        for j in (-1,1):
            pots(p,38.424+s*4.126,227.137+j*1.711,.003,1,'Bloom',1.293,259+j*3+s)
    paired(p,q)
