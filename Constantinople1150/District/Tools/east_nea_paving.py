"""Cut marble and silver-inlaid animal figures in the naos."""
from math import sin,cos,tau
from mason import triangulate

from east_nea_order import C


def _bird(p):
    # A small silver waterbird set in dark niello. The shape, species and
    # arrangement are choices made here. There is no surviving floor plan.
    def plate(m,line,z):
        for tri in triangulate(tuple(line)):
            p.face(m,[(line[j][0],line[j][1],z) for j in tri],.895)
    silhouette=[(-.611,-.204),(-.281,-.157),(-.131,-.239),(.076,-.254),
                (.211,-.21),(.302,-.031),(.237,.132),(.205,.221),(.235,.312),
                (.352,.339),(.434,.298),(.534,.278),(.448,.218),(.309,.201),
                (.339,.052),(.404,-.054),(.396,-.256),(.22,-.383),
                (-.043,-.423),(-.241,-.334),(-.388,-.281),(-.571,-.301)]
    plate('Niello',silhouette,.021)
    plate('PalaceSilver',[(x*.903,y*.894-.018) for x,y in silhouette],.024)
    plate('Niello',[(-.532,-.167),(-.134,.073),(.066,.065),(.198,-.077),
                    (.088,-.237),(-.126,-.243)],.026)
    for i in range(3):
        k=i*.063
        plate('PalaceSilver',[(-.36,-.146),(-.061,.024-k),(.077,.007-k),
                    (.088,-.017-k),(-.071,-.002-k)],.028+i*.0004)
    plate('Niello',[(.284,.236),(.308,.252),(.329,.236),(.307,.215)],.027)


def _mosaic(p):
    def ray(j):
        a=tau*j/144
        x,y=cos(a),sin(a)
        d=3.471/max(abs(x),abs(y))
        w=.153*cos(12*a)
        radii=(0.,.91,.988,1.047,1.124,1.537+w,1.588+w,1.938,1.976,
               2.082,2.124,2.319,2.424,d)
        return [(x*r,y*r,.019) for r in radii]
    for j in range(144):
        a,b=ray(j),ray(j+1)
        mats=('Porphyry','PalaceSilver','Niello','Giallo','Verde',
              'PalaceSilver','Pavonazzetto' if j//6%2 else 'RedMarble',
              'Niello','Proconnesian','Giallo','Porphyry' if j//3%2 else 'Verde',
              'PalaceSilver','Cipollino')
        for i,m in enumerate(mats):
            p.face(m,[a[i],a[i+1],b[i+1]]+([b[i]] if i else []),.918)
    for j in range(4):
        f=p.sub(a=j*90)
        r=3.471
        for m,d in (('Porphyry',.046),('PalaceSilver',.032),('Verde',.072)):
            h=r+d
            f.face(m,[(r,-r,.019),(h,-h,.019),(h,h,.019),(r,r,.019)],.931)
            r=h
        _bird(f.sub(2.79,2.78,0,45))
        for i in range(-1,2):
            x=2.124*i
            f.slab('Verde',x,4.008,.013,2.113,.36,.031,c=.829)
            f.slab('PalaceSilver',x,4.249,.014,2.121,.053,.035,c=.838)


def paving(p,q):
    # All joints sit directly on the continuous terrace below.
    p.slab('Proconnesian',-1.879,0,.007,21.706,17.886,.056,c=.862)
    _mosaic(p)
    for j in range(4):
        f=p.sub(a=90*j)
        f.slab('Pavonazzetto',C,C,.011,3.988,3.99,.041,c=.897,offset=True)
        f.slab('RedMarble',C,C,.014,2.39,2.386,.031,c=.884,offset=True)
        f.sub(C,C,0,45).slab('Verde',0,0,.017,1.673,1.673,.027,c=.929)
        f.drum('Giallo',C,C,-.009,.746,.029,n=32,c=.907)
        f.drum('Porphyry',C,C,-.009,.687,.034,n=32,c=.956)
        for s in (-1,1):
            f.slab('Verde',C+s*1.919,C,.014,.133,4.053,.031,c=.83)
            f.slab('Verde',C,C+s*1.801,.016,3.791,.142,.034,c=.827)
    # A strip of wear continues through both jambs into the portico.
    for y in (-1.004,1.004):
        p.slab('Porphyry',-8.542,y,.014,9.541,.132,.034,c=.911)
        p.slab('Giallo',-8.542,y*.898,.014,9.541,.044,.034,c=.957)
    for x in (-12.872,-9.183):
        p.slab('PalatineVein',x,0,.026,.687,3.443,.073,.014,c=.754,chip=.872)
    # Two broad stone treads to the bema. The second tread meets the apse.
    for left,w,z in ((3.641,7.021,.134),(4.058,6.773,.268)):
        mid=(left+9.27)*.5
        p.slab('PalatineVein',mid,0,z,9.27-left,w,.161,.021,c=.931,chip=.426)
        p.box('Porphyry',left,0,z-.095,.017,w-.051,.044,.004,c=.892)
        q.slab('Collision',mid,0,z,9.27-left,w,.175)
    poly=[(9.222+2.835*cos(-tau*.25+i*tau/48),2.835*sin(-tau*.25+i*tau/48))
          for i in range(25)]
    p.floorpoly('PalatineVein',poly,.267,.298,c=.857)
    q.floorpoly('Collision',poly,.268,.299)
