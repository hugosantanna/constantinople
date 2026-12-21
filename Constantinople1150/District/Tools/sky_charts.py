"""Generate original, tileable sky masks and the SkyCycle camera route.

Red holds high cirrus, green the dust lanes, and blue the diffuse stellar
band. A 4K lunar albedo and a pair of hemisphere charts are baked separately
so that increasing lunar resolution does not enlarge the atmosphere tiles.
"""
from pathlib import Path
import json
import cv2
import numpy as np
from PIL import Image
from lunar_surface import landscape
from sky_atlas import MOON, STARS
from sky_1150 import stars
from stellar_chart import chart as star_map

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
    lanes=sat(.49+.19*tile(field(13,16,.71,6),x+.047*drift,y-.027*fibres))
    return np.rint(np.dstack([cirrus,lanes,dust])*255.).astype(np.uint8)

def route(eclipse=False):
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
    if eclipse:
        for label,t,pitch,yaw in (('Eclipse',724,8.31,-20.64),('Moon',758,15.85,-13.54),
                                  ('Eclipse',786,21.89,-7.13),('Eclipse',852,34.78,11.09),
                                  ('Eclipse',912,43.19,33.07)):
            series(label,(-172.,121.,57.,pitch,yaw,11.),(t,))
    else:
        series('Moon',(-172.,121.,57.,21.12,11.88,11.),(758,))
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
    Image.fromarray(landscape()).save(target.with_name(MOON+'.png'),compress_level=4)
    Image.fromarray(star_map(stars())).save(target.with_name(STARS+'.png'),compress_level=4)
    chart=ROOT/'Saved'/'DistrictReview'/'SkyCycle.json'
    chart.parent.mkdir(parents=True,exist_ok=True)
    chart.write_text(json.dumps(route(),indent=1)+'\n',encoding='utf8')
    chart.with_name('SkyEclipse.json').write_text(json.dumps(route(True),indent=1)+'\n',encoding='utf8')
    chart.with_name('SkyFilm.json').write_text(json.dumps(film(),indent=1)+'\n',encoding='utf8')

if __name__=='__main__':
    bake()
