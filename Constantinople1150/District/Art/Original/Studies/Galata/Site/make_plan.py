"""Create an orthographic site plan in our metre grid. Run with the same world as survey.py."""
from survey import work,hgt,get,SEA,rot,BANK,FORT
from galata_site import SUMMIT
from pathlib import Path
import numpy as np
import cv2,json,csv,collections

def rounded(points,digits=2):
    return np.round(np.asarray(points,dtype=float),digits).tolist()
def line(name):
    g=np.loadtxt(work/(name+'.csv'),skiprows=1,delimiter=',')
    return rounded(g[:,:4],2)
def paths(name):
    return [o['uv'] for o in get(work/(name+'.json'))]
def contours():
    # The game grid is oblique. Ground rises from the north bank to the farms.
    x,y=np.meshgrid(np.arange(-453,521,2),np.arange(-1130,148,2))
    z=hgt(x,y)
    out=[]
    for level in range(0,96,5):
        cs,_=cv2.findContours(np.ascontiguousarray(z>=level,dtype='uint8'),cv2.RETR_LIST,cv2.CHAIN_APPROX_SIMPLE)
        ps=[]
        for c in cs:
            if abs(cv2.contourArea(c))<4:continue
            p=cv2.approxPolyDP(c,.6,True).reshape((-1,2))*2+[-453,-1130]
            ps.append('M'+' '.join('%s,%s'%tuple(pt) for pt in p)+'Z')
        if ps:out.append((level,''.join(ps)))
    return out
def main():
    data=dict(layers=contours(),fixed=get(work/'SurveyAnchors.json'),tower=rounded(SUMMIT),plots=paths('SykaiPlots'),gardens=paths('SykaiGardens'),
              chain=[[-1.068,35.194],[-107.234,713.138]],fort=[[-25.454,-19.419],[13.358,-29.096],[25.454,19.419],[-13.358,29.096]],
              wood=line('Coppice'),down=line('RidgeRoad'))
    village=work.parent/'Woodland'
    data['gaps']=get(village/'RockyGaps.json')
    port=get(work.parent/'Harbour/BankFootprints.json')
    data['port']=[rounded(port[k]) for k in ['quay','wharf','hull_slip','stair','top_link','turn']]
    data['roofs']=[rounded(loop) for key in ['main_roofs','extra_roofs'] for loop in port[key].values()]
    farm=get(work.parent/'SpringLane/Dimensions.json')
    data['farm']=[]
    for key in ['house','gallery and cool store','byre','C1','C2','C3']:
        x,y,u,v=farm['features'][key]['xyxy']
        data['farm'].append([[x+201,-688.5-y],[u+201,-688.5-y],[u+201,-688.5-v],[x+201,-688.5-v]])
    data['plants']=[]
    for r in csv.DictReader((village/'Planting.csv').open()):
        data['plants'].append([r['kind'],*[round(float(r[k]),1) for k in ('crown_u','crown_v','crown_radius_m')],int(r['clip_at_v_minus_688_5'])])
    local=collections.defaultdict(list)
    for r in csv.DictReader((village/'GrovePaths.csv').open()):
        local[r['name']].append([round(float(r[k]),2) for k in ('u','v')])
    data['trails']=list(local.values())
    data['smallholds']=get(village/'Grove.json')['plots']
    d=np.loadtxt(work.parent/'Harbour/PackLane.csv',skiprows=1,delimiter=',')
    assert np.linalg.norm(np.asarray(data['down'][-1][1:3])-d[0,:2])<.02
    ride=np.c_[np.r_[0,np.cumsum(np.linalg.norm(np.diff(d[:,:2],axis=0),axis=1))]+data['down'][-1][0],d]
    data['down']+=rounded(ride[1:],2)
    fg=work/'PlanTemplate.html'
    s=fg.read_text(encoding='utf8').replace('@@SITE@@',json.dumps(data,separators=(',',':')))
    (work/'Galata.html').write_text(s,encoding='utf8')
    print('bytes',len(s.encode()))
if __name__=='__main__':main()
