"""Integrate the new frontages into the First Hill overlay only."""
from collections import Counter
import stonework as sw
from mason import Frame
from quay_plan import HIGH, LOW, PLOTS, remove_rail_lamps
from quay_ground import courtyard, shoulders, overhangs, side_courts
from quay_houses import build as house, ridge
from quay_life import casting
from quay_views import review


def register():
    from campaign_crafts import shutters
    for side,name in ((1.,'L'),(-1.,'R')):
        p=Frame(sw.Piece('FH_QuayLeaf'+name,df=False,nanite=False))
        shutters(p,side,timber='WardManganaTimber')
        p.mesh.save(False)
    # A canvas shop blind rolls onto a lintel spindle, with a separate
    # weighted bottom bar. Its travel follows the reversible street clock.
    for i,cloth in enumerate(('WardManganaCloth','Flax','Indigo')):
        p=Frame(sw.Piece('FH_Blind'+str(i),df=False,nanite=False))
        # One-metre reference half span. Both sides of the woven blind
        # are visible through the shop windows.
        for k in range(16):
            x=(k-7.5)/8.
            p.box('MilkCloth' if k in (1,14) else cloth,x,.01*(k%2),-1.51,
                  .1256,.013,1.51,c=.778+.064*(k%3),grain=3)
        p.box('Flax',0.,.019,-1.461,2.,.014,.047,c=.838)
        p.mesh.save(False)
    p=Frame(sw.Piece('FH_BlindBar',df=False,nanite=False))
    p.box('Cedar',0.,0.,-.044,2.021,.077,.082,.007,.713,grain=1)
    for x in (-.894,.894):
        p.box('Iron',x,0.,-.053,.036,.091,.101,.005,c=.747)
    p.mesh.save(False)


def kit(name):
    return Frame(sw.Piece(name)),Frame(sw.Piece(name+'Trim',df=False)),Frame(sw.Piece(name+'Body','Proxy'))


def keep(p,q,b):
    p.mesh.save()
    q.mesh.save(limit=102.)
    b.mesh.save()


def next_roofs(plot):
    """In local metres, from each floor to the neighbouring roof crest."""
    result={-1:0.,1:0.}
    for other in PLOTS:
        if other.street!=plot.street or other.side!=plot.side or (plot.datum is None)!=(other.datum is None):
            continue
        if abs(other.start-plot.end)<.001:result[1]=ridge(other)-plot.z
        if abs(other.end-plot.start)<.001:result[-1]=ridge(other)-plot.z
    return result


def build(world,street):
    remove_rail_lamps(world)
    register()
    start=len(sw.chunks)
    rows=[]
    for r,label in ((LOW,'Lower'),(HIGH,'Upper')):
        parts=kit('FH_Quay'+label)
        shoulders(*parts,r)
        keep(*parts)
        for side in (-1,1):
            plots=[p for p in PLOTS if p.street==r and p.side==side]
            for i in range(0,len(plots),3):
                key='FH_Quay'+label+('A' if side==-1 else 'B')+str(i//3)
                parts=kit(key)
                for plot in plots[i:i+3]:
                    height=house(*parts,plot,next_roofs(plot))
                    rows.append(dict(key=plot.key,work=plot.work,address=key,
                                     plan=plot.boundary(),floor=plot.z,levels=plot.levels,
                                     door=plot.opening,eave=height))
                keep(*parts)
    parts=kit('FH_QuayClothYard')
    courtyard(*parts)
    overhangs(*parts)
    keep(*parts)
    parts=kit('FH_QuayService')
    side_courts(*parts)
    keep(*parts)
    for row in sw.chunks[start:]:
        if row[-1] in ('HillShutterL','HillShutterR'):
            street.hinges.append((*row[1:4],-1 if row[-1].endswith('L') else 1))
    jobs=casting(street)
    review()
    dynamic=Counter(row[-1] for row in sw.chunks[start:] if not row[-2])
    return dict(plots=rows,visits=jobs,parts=dict(dynamic))
