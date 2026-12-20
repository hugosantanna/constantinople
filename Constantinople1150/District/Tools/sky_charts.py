"""Generate original, tileable sky masks and the SkyCycle camera route.

The red channel holds high cirrus. Green is a painted lunar albedo with
procedural impact basins. Blue is seamless dust for a faint stellar band.
No source images or external charts. All visual details are illustrative.
"""
from pathlib import Path
import json
import cv2
import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
SIZE=1024

def masks():
    rng=np.random.default_rng(115041)
    y,x=np.mgrid[:SIZE,:SIZE].astype('f')/SIZE
    def noise(nx,ny):
        grid=rng.standard_normal((ny,nx)).astype('f')
        return cv2.remap(grid,x*nx,y*ny,cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
    def field(nx,ny,decay,steps):
        return sum(noise(nx<<i,ny<<i)*decay**i for i in range(steps))
    def tile(t,u,v):
        return cv2.remap(t,u*SIZE,v*SIZE,cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
    def sat(z):
        return np.clip(z,0.,1.)
    # Fold thin windswept streaks into wider, discontinuous banks.
    drift=field(4,4,.54,5)
    fibres=field(6,45,.63,5)
    ice=tile(fibres,x+.063*noise(5,5),y+.023*drift)
    cirrus=sat(.23+.21*ice+.24*noise(5,6)+.12*field(8,12,.61,6))**1.4
    dust=sat(.43+.17*tile(field(7,9,.74,7),x+.037*drift,y+.022*ice))
    # Hand-placed dark seas and highlands. The image is a landscape of
    # its own and makes no claim to locate a real lunar feature.
    rock=.66+.05*field(7,7,.75,7)+.045*dust
    u=x+.014*field(15,15,.67,6)
    v=y+.014*field(13,13,.64,6)
    for a,b,r,d in ((.32,.36,.147,.28),(.26,.47,.127,.18),(.18,.57,.073,.21),
                    (.655,.401,.101,.29),(.797,.49,.061,.24),(.615,.309,.087,.21),
                    (.437,.236,.059,.17),(.483,.6,.113,.16),(.747,.602,.058,.19)):
        rock-=d*sat(1.91-((u-a)**2+(v-b)**2)/r**2)
    # Limit the cost of small crater rims to their local footprint.
    for i in range(2200):
        a,b=rng.uniform(.025,.975,2)
        r=.0021+.035*rng.random()**6
        win=np.s_[max(0,int((b-r*1.6)*SIZE)):int((b+r*1.6)*SIZE),
                  max(0,int((a-r*1.6)*SIZE)):int((a+r*1.6)*SIZE)]
        dx=(x[win]-a)/r
        dy=(y[win]-b)/r
        rho=np.sqrt(dx*dx+dy*dy)
        rock[win]+=rng.uniform(.11,.25)*(np.exp(-32*(rho-.92)**2)*(.61-.37*dy)-.52*sat(1-rho*rho))
    # Fine rays thrown out from a pair of newer impacts.
    for a,b in ((.495,.794),(.316,.492)):
        r=np.hypot(x-a,y-b)
        t=(np.arctan2(y-b,x-a)+np.pi)*33.
        lines=sat(.68*np.sin(t)+.53*np.sin(t*.51)+.31*drift)
        rock+=.22*lines**2*sat(1-r/.43)+.31*np.exp(-2200*r*r)
    return np.rint(np.dstack([cirrus,sat(rock),dust])*255.).astype(np.uint8)

def route():
    # Metres and degrees in the church frame. Quay watches use the
    # LampRange gate view. The last four digits are cycle seconds.
    shots=[]
    def series(label,camera,times,wait=3.4):
        x,y,z,pitch,yaw,fov=camera
        for s in times:
            shots.append([f'{label}{s:04}',x,y,z,pitch,yaw,wait,True,s>=720,fov,s>=1020])
    series('East',(-172.,121.,57.,10.,-36.,78.),(0,29,122,360,678,720,761,1062,1180))
    series('West',(241.,-94.,53.,8.,156.,69.),(636,690,707,719,721,749))
    series('Pier',(465.82627,-408.20504,-32.932,5.,-192.8,77.),(696,752,1089))
    series('Moon',(-172.,121.,57.,22.3,-4.76,11.),(758,))
    series('Stars',(-172.,121.,57.,53.,49.,72.),(910,))
    return dict(stops=shots)

def film():
    # From the west side of the Augustaion near the Milion. Optical height
    # is 14 m, subtracting the native architectural camera offset below.
    return dict(stops=[['Milion',-104.,105.,14.-1.699,13.,-43.,20.,True,True,69.,True]])

def bake():
    target=ROOT/'Art'/'Textures'/'VaultSky_M.png'
    target.parent.mkdir(parents=True,exist_ok=True)
    Image.fromarray(masks()).save(target,compress_level=4)
    chart=ROOT/'Saved'/'DistrictReview'/'SkyCycle.json'
    chart.parent.mkdir(parents=True,exist_ok=True)
    chart.write_text(json.dumps(route(),indent=1)+'\n',encoding='utf8')
    chart.with_name('SkyFilm.json').write_text(json.dumps(film(),indent=1)+'\n',encoding='utf8')

if __name__=='__main__':
    bake()
