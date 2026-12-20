"""Check the driver's complete path against the final First Hill meshes."""
import json

import numpy as np
from campaign import DEST
from shore_journey import route,HOME,DROP
from shore_plan import shore
from sight import Probe


DAY_TEST=r"""
#include "QuayDay.h"
#include <cassert>
#include <cmath>
#include <cstdio>
using namespace RegiaShifts;
int main()
{
    RegiaWeek::FWeek W;
    using R=EStreetRole;
    for(int I=0;I<7;++I)
    {
        assert(W.Restore(I));
        assert(OnDuty(R::Net,W)==(I!=0));
        assert(OnDuty(R::Catch,W)==(I!=0));
        assert(OnDuty(R::Fruit,W)==(I==1||I==2||I==4||I==5));
        assert(OnDuty(R::Wine,W)==(I==3||I==6));
        assert(OnDuty(R::Driver,W)==(I==1||I==3||I==5||I==6));
    }
    for(int I=0;I<2;++I)
    {
        const bool Lead=I==0;
        const double End=Lead?133962.:76017.;
        const double Drop=Lead?66825.:End/2.;
        auto Last=Delivery(0.,Drop,End,9.,18.);
        int Loads=0,Unloads=0;
        assert(!Last.Moving&&!Last.Loaded&&Last.Along==0.);
        for(int Frame=1;Frame<=21600;++Frame)
        {
            const auto P=Delivery(Frame/30.,Drop,End,9.,18.);
            assert(P.Along>=Last.Along&&P.Along-Last.Along<6.61);
            if(P.Loaded!=Last.Loaded)
            {
                assert(!P.Moving);
                if(P.Loaded){++Loads;assert(P.Along==0.);}
                else{++Unloads;assert(P.Along==Drop);}
            }
            Last=P;
        }
        assert(Loads==1&&Unloads==1&&!Last.Loaded&&Last.Along==End);
    }
    std::puts("Seven shifts, 43,200 delivery frames, loading, handover and empty return passed.");
}
"""


def calendar():
    import shutil
    import subprocess
    from tempfile import TemporaryDirectory
    from pathlib import Path
    with TemporaryDirectory() as temp:
        tmp=Path(temp)
        src=tmp/'quay.cpp'
        build=tmp/'quay.exe'
        src.write_text(DAY_TEST,encoding='ascii')
        inc=Path(__file__).resolve().parents[1]/'Source'/'Regia'
        cpp=shutil.which('g++') or shutil.which('clang++')
        if cpp:
            args=[cpp,'-std=c++17','-Werror','-Wall','-Wextra','-I',str(inc),str(src),'-o',str(build)]
        elif shutil.which('cl'):
            args=['cl','/nologo','/std:c++17','/W4','/WX','/I'+str(inc),str(src),'/Fe:'+str(build)]
        else:
            raise RuntimeError('Use a C++17 compiler to run the schedule check')
        subprocess.run(args,cwd=tmp,check=True,timeout=60)
        subprocess.run([str(build)],cwd=tmp,check=True,timeout=20)


def check():
    calendar()
    world=json.loads((DEST/'world.json').read_bytes())
    rows=json.loads((DEST.parent/'Activity.json').read_bytes())['residents']
    driver,=[r for r in rows if r['model']==world['pack']['driver']]
    points=np.asarray(driver['points'])
    i=world['quayJourney']['drop']
    out,back=route()
    assert i==len(out)-1 and np.allclose(points[:,:3],np.array(out+back))
    assert np.allclose(points[0,:2],HOME) and np.allclose(points[-1,:2],HOME)
    assert np.allclose(points[i,:2],shore(*DROP))
    assert np.array_equal(np.flatnonzero(points[:,3]>0.),[0,i])
    path=points[:,:3]
    arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
    assert 650.<arc[i]<680. and 1320.<arc[-1]<1350.
    def at(d):
        return np.stack([np.interp(d%arc[-1],arc,p)for p in path.T],axis=-1)
    # The lead cannot cut a corner through the driver, a wall or a tree.
    metres=np.arange(0.,arc[-1],.096)
    feet=at(metres)
    other=at(metres-2.2)
    length=np.linalg.norm(feet-other,axis=1)
    assert length.min()>1.98 and length.max()<2.201
    samples=np.vstack([feet,other,(feet+other)*.5])
    angle=np.arange(22)*(np.pi/11.)
    directions=np.c_[np.cos(angle),np.sin(angle),np.zeros_like(angle)]
    margin=[5.,5.,2.6]
    bounds=(samples.min(axis=0)-margin,samples.max(axis=0)+margin)
    for art in (False,True):
        probe=Probe(visual=art,manifest=world,folder=DEST,bounds=bounds)
        below,h=probe.cast(feet+[0,0,.38],[0.,0.,-1.])
        err=np.abs(below-.38)
        worst=err.argmax()
        assert err[worst]<.092,(feet[worst],err[worst],probe.names[h[worst]])
        up,h=probe.cast(samples+[0.,0.,.32],[0.,0.,1.])
        j=up.argmin()
        assert up[j]>1.675,(samples[j],up[j],probe.names[h[j]])
        widths=[]
        for height in (.44,.944,1.24,1.716):
            rays,hits=probe.cast((samples+[0,0,height])[:,None,:],directions)
            j,k=np.unravel_index(rays.argmin(),rays.shape)
            widths.append(float(rays[j,k]))
            assert widths[-1]>.77,(samples[j],height,widths[-1],probe.names[hits[j,k]])
        name='visible' if art else 'collision'
        print(name,len(feet),'driver positions, floor error',round(float(err.max()),4),
              'm, minimum side clearance',round(min(widths),4),'m')
    print('Pack route',round(arc[i],2),'m loaded,',round(arc[-1]-arc[i],2),
          'm empty. Minimum spacing',round(length.min(),3),'m.')


if __name__=='__main__':
    check()
