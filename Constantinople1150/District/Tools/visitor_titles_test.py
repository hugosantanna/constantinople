"""Check the actual native title clocks, locations and a two-launch walk.

Run without options for the portable C++ checks. Use --routes FOLDER with
baked walking routes to prepare DistrictTitles. Run it twice against the same
isolated review profile with -ShowUI. Preserve the first result before the
second launch and pass both result files to --receipts in chronological order.
"""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import tempfile


SOURCE = Path(__file__).resolve().parents[1] / 'Source' / 'Regia'
CODE = r'''
#include <cassert>
#include <set>
#define TEXT(x) x
using TCHAR=char;
#include "VisitorTitles.h"
#include "VisitorPlaces.h"

int main()
{
    for(int fps:{15,30,60,120})
    {
        FVisitorTitles t;
        std::set<int> known;
        int crossings=0,discoveries=0;
        auto stay=[&](int region,int site,float seconds)
        {
            for(int n=0;n<int(seconds*fps);++n)
            {
                t.Step(region,site,known.count(site)>0,1.f/fps);
                if(t.NewDistrict){assert(t.District==region);++crossings;}
                if(t.NewLandmark)
                {
                    assert(t.Landmark==site&&site>=0);
                    assert(known.insert(site).second);
                    ++discoveries;
                }
            }
        };
        stay(2,17,.25f);
        stay(1,10,2.f);
        assert(crossings==1&&discoveries==1);
        assert(t.Opacity(t.LandmarkAge)>.99f);
        stay(2,17,.21f);
        stay(1,10,.51f);
        assert(crossings==1&&discoveries==1);
        stay(2,17,2.4f);
        assert(crossings==2&&discoveries==2);
        stay(1,10,4.3f);
        assert(crossings==3&&discoveries==2);
        assert(t.Opacity(t.LandmarkAge)==0.f&&t.Opacity(t.DistrictAge)==0.f);
        t.Hide();
        stay(1,10,4.f);
        assert(crossings==3&&discoveries==2);
        stay(1,18,.75f);
        t.Hide();
        stay(1,18,.5f);
        assert(discoveries==2);
        stay(1,18,2.f);
        assert(discoveries==3);
        t=FVisitorTitles{};
        stay(1,18,6.f);
        assert(crossings==4&&discoveries==3);
        stay(1,10,3.f);
        assert(crossings==4&&discoveries==3);
    }
    assert(FVisitorTitles::Opacity(0.f)==0.f);
    assert(FVisitorTitles::Opacity(.22f)>0.f&&FVisitorTitles::Opacity(.22f)<.5f);
    assert(FVisitorTitles::Opacity(.53f)==1.f);
    assert(FVisitorTitles::Opacity(2.1f)==1.f);
    assert(FVisitorTitles::Opacity(2.6f)<.5f&&FVisitorTitles::Opacity(2.6f)>0.f);
    assert(FVisitorTitles::Opacity(2.96f)==0.f);
    using namespace RegiaAtlas;
    assert(Hippodrome(-184,413)&&Hippodrome(-189,680));
    assert(!Hippodrome(-126,676)&&!Hippodrome(-110,485));
    assert(LandmarkAt(-129.02,82.8,.43)==Basilica);
    assert(LandmarkAt(-150,90,0)==-1);
    assert(LandmarkAt(-46,231.3,.6)==Tribunal);
    assert(LandmarkAt(-73,306,1)==Nineteen);
    assert(LandmarkAt(-33,341,.2)==Daphne);
    assert(LandmarkAt(9.76,342,.2)==Daphne);
    assert(LandmarkAt(-33,341,-9)==-1);
    assert(LandmarkAt(-50,357,1)==Octagon);
    assert(LandmarkAt(-31,292,1)==Onopous);
    assert(LandmarkAt(187.74,202.8,-7)==Magnaura);
    assert(LandmarkAt(201.76,202.8,-12)==-1);
    assert(LandmarkAt(65,405,-3)==Peristyle);
    assert(LandmarkAt(148,405,-12)==-1);
    assert(LandmarkAt(65,484,-7)==Sigma);
    assert(LandmarkAt(8,554,-8)==GoldHall);
    assert(LandmarkAt(90,571,-12)==Pharos);
    assert(LandmarkAt(167,514,-14)==Nea);
    assert(LandmarkAt(32.3,694,-17)==Porphyra);
    assert(LandmarkAt(43.61,732.63,-29)==Boukoleon);
    assert(LandmarkAt(57.58,754.56,-31.9)==Harbour);
}
'''


def routes(folder):
    def at(name, route, stop, duration):
        data=json.loads((folder/(route+'.json')).read_text('utf-8-sig'))
        source=next(p for p in data['stops'] if p[0]==stop)
        return [name,*source[1:6],duration,True,False]
    poses=[
        at('Mese','Headway','Start',.16),
        at('Milion','Headway','Mile',1.97),
        at('FirstHill','Headway','Horse',1.83),
        at('MeseAgain','Headway','Mile',1.81),
        at('FirstHillAgain','Headway','Horse',1.91),
        at('Palace','TribunalWalk','Step10',1.79),
        at('Daphne','DaphneEntry','Arrival',2.04),
        at('Marmara','BoukoleonEntry','Arrival',1.85),
        at('PalaceAgain','DaphneEntry','Arrival',1.81),
        at('Quiet','DaphneEntry','OnFoot',4.15),
    ]
    for row in poses:
        if row[0].startswith('FirstHill'):
            row[4]=7.
    (folder/'DistrictTitles.json').write_text(json.dumps({'stops':poses},indent=1)+'\n','utf8')


def check(first, second):
    expected=['mese','first-hill','mese','first-hill','east-gardens','marmara','east-gardens']
    for index,p in enumerate((first,second)):
        lines=p.read_text('utf-8-sig').splitlines()
        assert 'passed=1' in lines and 'stops=10' in lines,p
        def series(prefix):
            return [s.split('=')[0][len(prefix):] for s in lines if s.startswith(prefix)]
        assert series('district.')==expected,(p,series('district.'))
        places=['Milion','Square','Tribunal','Daphne','Harbour'] if not index else []
        assert series('landmark.')==places,(p,series('landmark.'))
        if 'mixed=1' in lines:
            assert f'placeChimes={len(places)}' in lines
    print('Seven district arrivals each time. Five landmark notices on the first run, none on return.')


if __name__=='__main__':
    opts=argparse.ArgumentParser(description=__doc__)
    opts.add_argument('--routes',type=Path)
    opts.add_argument('--receipts',type=Path,nargs=2)
    args=opts.parse_args()
    if args.routes:
        routes(args.routes)
    if args.receipts:
        check(*args.receipts)
    if not args.routes and not args.receipts:
        compiler=shutil.which('g++') or shutil.which('clang++')
        if not compiler:
            opts.error('The portable check needs g++ or clang++.')
        with tempfile.TemporaryDirectory() as d:
            src=Path(d)/'titles.cpp'
            exe=Path(d)/'titles.exe'
            src.write_text(CODE,'utf8')
            subprocess.run([compiler,'-std=c++17','-I',str(SOURCE),str(src),'-o',str(exe)],check=True)
            subprocess.run([str(exe)],check=True)
        print('Native arrivals, repeat visits, fades at 15 to 120 Hz and campaign footprints passed.')
