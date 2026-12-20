"""Write a local standalone illustration of the delivered paths and homes.
Use the built plan, ellipses and collision samples. No server or web map.
"""
from stonework import *
def flatten(t):
    x,y=rot(t[0]+128.,t[1]-116.,16.15)
    return [round(x+100.,3),round(y,3)]
def payload():
    w=json.loads((DATA/'world.json').read_text('utf8'))
    people=json.loads((OUT/'RoutinePlan.json').read_text('utf8'))
    houses=[]; keys={}
    for p in w['parcels']:
        if p.get('section')!='SouthLane':continue
        h=p['household']
        key=len(houses);keys[h['key']]=key
        houses.append(dict(no=int(p['name'][-3:]),shape=[flatten(q) for q in p['plan']],entry=[flatten(q) for q in p['entry']],plan=h['plan'],floors=h['floors'],trade=h['trade'],roof=h['roof'],style=h['front']))
    folk=[]
    for row in people:
        if row['house'] not in keys:continue
        route=row['course'];marks=[];idx=0
        for j,pt in enumerate(route):
            task=row['schedule'].get(str(idx),[0])[0]
            assert bool(task)==bool(pt[2])
            marks.append(flatten(pt)+[round(pt[2],3),task])
            idx+=max(1,ceil(dist(pt[:2],route[(j+1)%len(route)][:2])/.826))
        assert idx==row['count']
        folk.append(dict(home=keys[row['house']],name=row['name'],role=row['role'],points=marks,delay=round(row['delay'],3),pace=round(1.27*row['scale']*row['pace'],3)))
    # The open mask is the game's collision map. Encoded as horizontal
    # runs to keep all floor and alley shapes visible without a texture.
    k=.15
    p=OUT/'MapAll.npz'
    with np.load(p) as f:
        a=radians(-16.15)
        v,u=(np.indices((316,604))+.5)*k
        x=-128.+(u-100.)*cos(a)-v*sin(a)
        y=116.+(u-100.)*sin(a)+v*cos(a)
        ix=np.rint((x-f['x'])/f['unit']).astype('i')
        iy=np.rint((y-f['y'])/f['unit']).astype('i')
        active=f['open'][iy,ix]&f['reach'][iy,ix]
    runs=[]
    for i,row in enumerate(active):
        indices=np.flatnonzero(np.diff(np.r_[False,row,False].astype('i')))
        for l,r in indices.reshape(-1,2):runs.extend((int(l),i,int(r-l)))
    assert set(keys)==set(row['house'] for row in people)
    return dict(houses=houses,folk=folk,mask=runs,grid=k)
def write(path):
    template=(ROOT/'Tools'/'lane.tmpl.html').read_text('utf-8')
    blob=json.dumps(payload(),ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    assert template.count('__HOUSEHOLDS__')==1
    path.write_text(template.replace('__HOUSEHOLDS__',blob),encoding='utf-8')
    print(path,path.stat().st_size)
if __name__=='__main__':write(Path(sys.argv[1]) if len(sys.argv)>1 else OUT/'Lane.html')
