"""Read-only street, route, occupancy and lamp checks after baking the world.
Unreal walking and review images remain separate acceptance tests.
"""
from collections import Counter
import json
from math import dist,hypot
import numpy as np
from house_life import occupation
from households import read_rules
from headland_plan import END,PORTAL,WELL,LEVEL
from stonework import DATA,OUT,TESTS
from streetscape import Streets


def route(name):
    return json.loads((TESTS/(name+'.json')).read_text('utf8'))['stops']


def check_footpath(grid,name,there_and_back=False):
    path=route(name)
    assert path and path[0][7]
    if there_and_back:
        assert not any(s[7] for s in path[1:]),name
        assert path[0][1:3]==path[-1][1:3],name
        assert any(dist(s[1:3],END)<.02 for s in path),name
        assert sum(dist(s[1:3],PORTAL)<10. for s in path)>3,name
    steps=0
    length=0.
    minimum=999.
    for a,b in zip(path,path[1:]):
        if b[7]:continue
        length+=dist(a[1:3],b[1:3])
        if max(a[3],b[3])>LEVEL+.45:
            # Upper galleries project over the ground used in the survey.
            steps+=1
            continue
        gap,note=grid.inspect([a[1:3],b[1:3]],False)
        assert not note,(name,b[0],note)
        minimum=min(minimum,gap)
    print(f'{name}  {length:.1f} m, {minimum:.3f} m spare ground, {steps} upper legs reserved for Unreal')


def houses(w):
    rows=w['parcels']
    rules=read_rules()
    lamps=Counter(light[3] for light in w['lights'])
    kinds=Counter(r[-1] for r in w['actors'])
    north=[r for r in rows if r['section']=='UpperWard']
    assert len(north)==14 and all(r.get('household') for r in north)
    occupied=[r for r in rows if r.get('household')]
    assert len(occupied)>=29
    assert all(r['occupation']==occupation(r,rules) for r in rows)
    empty=[r for r in rows if r['occupation'].startswith('vacant')]
    assert empty and not any(r.get('lighting') or r.get('household') for r in empty)
    assert not any(r.get('emptyRoom') for r in occupied)
    opened=[r for r in empty if r['occupation']=='vacant-open']
    assert opened and all(r.get('emptyRoom') and not r['stage'] for r in opened)
    assert len(route('WalkVacant'))==5*len(opened)
    assert all(r['lighting']['windows'] and r['lighting']['threshold'] for r in north)
    assert lamps['DoorLamp']==kinds['DoorWick']==sum('threshold' in r.get('lighting',{}) for r in rows)
    assert lamps['HouseLamp']>=len(occupied) and kinds['HouseGlow']>0
    assert not any(p['group'].startswith('UpperShops') for p in w['wares']['places'])
    assert sum(p['group']=='WineShop' for p in w['wares']['places'])==24
    print('House states',dict(Counter(r['occupation'] for r in rows)))
    print('Windows',sum(r.get('lighting',{}).get('windows',0) for r in rows),'door lamps',lamps['DoorLamp'])
    shots=route('HouseHours')
    for i in range(0,len(shots),4):
        strip=shots[i:i+4]
        assert all(s[1:6]==strip[0][1:6] for s in strip)
        assert [(s[8],s[10]) for s in strip]==[(False,False),(True,False),(True,True),(False,False)]


def run():
    w=json.loads((DATA/'world.json').read_text('utf8'))
    houses(w)
    grid=Streets(False)
    with np.load(OUT/'MapAll.npz') as survey:
        assert not survey['edge'].any(),'exposed walking edge'
    for name in ('HeadlandWalk','HeadlandDusk','HeadlandTurn'):
        check_footpath(grid,name,True)
    for name in ('WalkVacant','GardenWalk','ChapelYard','WineWalk','InnWalk'):
        check_footpath(grid,name)
    z,clear=grid.terrain(np.array([PORTAL,END,(WELL[0]-1.95,WELL[1])]))
    assert np.all(clear>.19) and np.all(abs(z-[0.,LEVEL,LEVEL])<.09)
    print('Connected survey',round(grid.free.sum()*grid.step**2,2),'m2',grid.step,'m cells')


if __name__=='__main__':run()
