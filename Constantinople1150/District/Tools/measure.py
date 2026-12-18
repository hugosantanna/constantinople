"""Prepare continuous walks and analyse CSV. No screenshot writes in a timed run.
Usage: python -X utf8 Tools/measure.py design
       python -X utf8 Tools/measure.py Circuit [path to frames.csv]
"""
from stonework import *
import csv
def part(key,start=0,end=None,back=False):
    steps=json.loads((TESTS/(key+'.json')).read_text('utf8'))['stops'][start:end]
    return steps[::-1] if back else steps
def route(name,pieces,night=False):
    visits=[];segments=[];count=0
    for label,entries in pieces:
        start=len(visits)
        for step in entries:
            step=step[:9]
            step[0]=label+'_'+str(len(visits))
            step[7]=not visits
            step[8]=night
            step[6]=1.871 if not visits else .358
            visits.append(step)
        segments.append([start,len(visits),label])
    inspection(name,visits)
    emit(OUT/(name+'Sections.json'),segments)
    print(name,len(visits),'stops',int(sum(dist(a[1:3],b[1:3]) for a,b in zip(visits,visits[1:]))),'m')
def circuit():
    # Street to the main door and the south aisle. Take a short walk through
    # the baptistery on the way out. Only the very first point is a warp.
    seq=[
        ('Street',part('Headway',0,3)),
        ('Forum',part('Headway',3,7)+[stop('Stoa',-61.387,79.913,-.31,6,-89)]+part('Headway',7,9)),
        ('Atrium',part('Passage',2,6)),
        ('Narthex',part('Thresholds',0,4)),
        ('Nave',part('Joined',1,7)),
        ('Aisle',part('Joined',7,None)),
        ('Octagon',part('Through',1,13)),
        ('Porch',part('Clerks',2,6)),
        ('Garden',part('Clerks',6,13)),
        ('Lodgings',part('Clerks',13,17))]
    for night in (False,True):route('Twilight' if night else 'Circuit',seq,night)
    seq2=[('Market',part('Exchange')),('Homes',part('Weavers',1,6)),('Loom',part('Weavers',6,19)),
          ('Courts',part('Weavers',19,None)),('Work',part('Artisans',0,7)),('Gate',part('Artisans',7,10)),
          ('Stone',part('Artisans',10,20)),('Fountain',part('Artisans',20,None))]
    route('Trades',seq2)
    # Descend from the locked treasury door and follow the passage round
    # the circular building. A direct line to the east crossed its wall.
    route('EastCoast',[('North',part('NorthWalk',0,10)),('College',part('NorthWalk',10,None)),
        ('Chapel',part('NorthWalk',15,16)+part('WalkEast',1,4)),
        ('Steps',part('Terrace',0,6)),('Sea',part('Terrace',6,11)),('East',part('Terrace',11,None)),
        ('Portico',[stop('Across',61.739,-2.066,0,11,181),stop('Over',53.331,-2.162,0,9,-93)]+part('WalkEast',5,14)),('Clerks',part('Clerks',17,None))])
def report(name,file=None):
    path=Path(file) if file else TESTS/name/'frames.csv'
    table=np.genfromtxt(path,names=True,delimiter=',',dtype='f8')
    print(path)
    parts=json.loads((OUT/(name+'Sections.json')).read_text('utf8')) if (OUT/(name+'Sections.json')).exists() else []
    if not parts:parts=[[0,int(table['leg'].max()),name]]
    first=table['leg']>0
    print('latency at first game tick',round(table[0]['seconds'],3),'s, started walk at',round(table[first][0]['seconds'],3),'s')
    def detail(rows):
        stats={}
        for column in rows.dtype.names:
            a=rows[column]
            stats[column]=dict(zip(['average','min','p50','p90','p95','p99','p999','max'],[round(float(v),3) for v in [a.mean(),*np.percentile(a,[0,50,90,95,99,99.9,100])]]))
        ms=rows['frame_ms']
        stats.update(fps=round(1000/ms.mean(),3),frames=len(rows),totalS=round(ms.sum()*.001,3),hitch33=int((ms>33.3334).sum()),hitch50=int((ms>50.).sum()),hitch100=int((ms>100.).sum()))
        return stats
    data=dict(firstTick=float(table[0]['seconds']),initToWalk=float(table[first][0]['seconds']))
    print('Location        FPS   frame     p95     p99     GPU    game  render     RHI    avgDr     >33    >50')
    for start,end,label in [[0,parts[-1][1],'Full']]+parts:
        rows=table[first&(table['leg']>=start)&(table['leg']<end)]
        if not rows.size:continue
        s=detail(rows);data[label]=s
        values=[s['fps'],s['frame_ms']['average'],s['frame_ms']['p95'],s['frame_ms']['p99'],*[s[k]['average'] for k in ['gpu_ms','game_ms','render_ms','rhi_ms','draws']],s['hitch33'],s['hitch50']]
        print(f'{label:<11}'+''.join(f'{v:8.2f}' for v in values))
    if 'Full' in data:
        full=data['Full']
        print('Peak values (MiB or count)',' '.join(k+' '+str(full[k]['max']) for k in ['used_mib','budget_mib','streamed_mib','nonstreamed_mib','pool_mib','resident_mib','wanting','pending_psos','draws']))
        print('Worst frames',[(round(float(t['frame_ms']),2),int(t['leg']),tuple(round(float(t[k]),2) for k in ('x','y'))) for t in sorted(table[first],key=lambda row:row['frame_ms'])[-5:]])
        emit(path.with_name('summary.json'),data)
if __name__=='__main__':
    circuit() if len(sys.argv)<2 or sys.argv[1]=='design' else report(*sys.argv[1:])
