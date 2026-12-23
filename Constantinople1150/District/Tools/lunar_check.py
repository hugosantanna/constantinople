"""Compile and test Regia's lunar clock without Unreal or generated art.

The live material, imported map resolution and directional light are checked
by the engine's SkyCycle route. See Docs/LunarSky.md for the two camera sets.
"""
from pathlib import Path
from shutil import which
import subprocess
from tempfile import TemporaryDirectory


PROBE=r"""
#include "CityWeek.h"
#include <cassert>
#include <cmath>
#include <cstdio>
#include <limits>
using namespace RegiaSky;
using RegiaWeek::FWeek;

double direct(const FFrame& f) {return .426*f.MoonGain*f.MoonDim;}

void close(const FFrame& a,const FFrame& b)
{
    assert(std::abs(a.Moon.Altitude-b.Moon.Altitude)<1.e-6);
    assert(std::abs(std::remainder(a.Moon.Yaw-b.Moon.Yaw,360.))<1.e-6);
    assert(std::abs(a.Illuminated-b.Illuminated)<1.e-6);
    assert(std::abs(a.Eclipse-b.Eclipse)<1.e-6);
    assert(std::abs(direct(a)-direct(b))<1.e-6);
    assert(std::abs(a.StarRadiance()-b.StarRadiance())<1.e-6);
}

// Match the inverse rotation of the sky material. Measure the actual
// apparent Moon against the catalogue, including local parallax.
struct Vec
{
    double x,y,z;
    double dot(Vec b)const {return x*b.x+y*b.y+z*b.z;}
};
Vec direction(FDisk disk)
{
    const double a=disk.Altitude*Degrees,yaw=disk.Yaw*Degrees;
    return {std::cos(a)*std::cos(yaw),std::cos(a)*std::sin(yaw),std::sin(a)};
}
Vec stellarPosition(const FFrame& f)
{
    const auto r=direction(f.Moon),p=direction(Disk(0.,90.*Degrees));
    const double s=std::sin(f.HourAngle),c=std::cos(f.HourAngle),k=p.dot(r)*(1.-c);
    return {r.x*c+(r.y*p.z-r.z*p.y)*s+p.x*k,
            r.y*c+(r.z*p.x-r.x*p.z)*s+p.y*k,
            r.z*c+(r.x*p.y-r.y*p.x)*s+p.z*k};
}
double drift(double seconds)
{
    const auto a=stellarPosition(Sample(760.)),b=stellarPosition(Sample(760.+seconds));
    return std::acos(a.dot(b))/Degrees;
}

int main()
{
    const auto start=Sample(Morning);
    assert(std::abs(start.Sun.Altitude-23.)<.03&&std::abs(start.Sun.Yaw+25.)<.03);
    assert(direct(Sample(1062.))>.37);
    assert(start.StarRadiance()==0.f);
    assert(drift(300.)>2.0&&drift(300.)<2.4);
    assert(drift(Period)>12.&&drift(Period)<13.);
    std::printf("Moon drift against stars %.3f degrees over five minutes, %.3f by next evening.\n",
                drift(300.),drift(Period));
    const auto full=Sample(786.,61),last=Sample(1140.,9),dark=Sample(820.,17),first=Sample(810.,24);
    assert(full.PhaseIndex()==4&&last.PhaseIndex()==6&&dark.PhaseIndex()==0&&first.PhaseIndex()==2);
    assert(direct(full)>.42&&direct(dark)==0.);
    assert(direct(first)>.04&&direct(first)<.07&&direct(last)>.04&&direct(last)<.07);
    assert(first.Moon.Altitude>0.&&last.Moon.Altitude>0.&&dark.Moon.Altitude<0.);
    assert(Sample(360.,17).Moon.Altitude>35.&&Sample(360.,17).MoonDim<.001);
    std::printf("Direct lux, full %.4f / last %.4f / new %.4f / first %.4f\n",
                direct(full),direct(last),direct(dark),direct(first));

    const auto partial=Sample(724.,2),peak=Sample(786.,2),after=Sample(852.,2);
    assert(peak.Totality()&&peak.Eclipse==1.5f&&std::abs(peak.MoonDim-.045f)<.0001f);
    assert(std::abs(peak.Moon.Altitude-21.887907)<.03&&std::abs(peak.Moon.Yaw+7.145091)<.03);
    assert(partial.Eclipse>1.178f&&!partial.Totality()&&after.Eclipse<1.822f&&!after.Totality());
    assert(direct(partial)>direct(peak)&&direct(after)>direct(peak));
    assert(full.StarRadiance()>1.f&&full.StarRadiance()<first.StarRadiance());
    assert(first.StarRadiance()<dark.StarRadiance()&&last.StarRadiance()<dark.StarRadiance());
    assert(peak.StarRadiance()>full.StarRadiance()&&peak.StarRadiance()<dark.StarRadiance());
    assert(Sample(1160.).Moon.Altitude<0.&&Sample(1160.).StarRadiance()==dark.StarRadiance());
    std::printf("Star radiance full %.3f / quarter %.3f / eclipse %.3f / new %.3f\n",
                full.StarRadiance(),first.StarRadiance(),peak.StarRadiance(),dark.StarRadiance());
    assert(direct(Sample(990.,2))>.42);
    int contacts=0,total=0;
    for(int j=0;j<12000;j++)
    {
        const auto f=Sample(.1*j,2);
        contacts+=(f.Eclipse>0.f);
        total+=f.Totality();
    }
    assert(std::abs(contacts*.1-EclipseDuration)<.2);
    assert(std::abs(total*.1-102.1*Period/1440.)<.2);
    std::printf("Peak %.4f lux at pitch %.3f, yaw %.3f. Total %.1f of %.1f s.\n",
                direct(peak),peak.Moon.Altitude,peak.Moon.Yaw,total*.1,contacts*.1);

    FWeek date;
    assert(!date.RestoreMoon(-1)&&!date.RestoreMoon(LunarDays)&&date.LunarDay==0);
    assert(!date.CrossDawn(1199.99)&&!date.CrossDawn(std::numeric_limits<double>::infinity()));
    assert(date.RestoreMoon(2));
    close(date.At(786.),peak);
    date.Advance(7);
    assert(date.Day==RegiaWeek::Monday&&date.LunarDay==9);
    date.Advance(-7);
    close(date.At(786.),peak);
    assert(date.CrossDawn((LunarDays+14)*Period+.5)&&date.LunarDay==16);
    assert(date.Day==(RegiaWeek::Monday+LunarDays)%7);
    date.Advance(-LunarDays-14);
    assert(date.LunarDay==2&&date.RestoreMoon(0));
    assert(date.LunarDay==0&&date.Day==RegiaWeek::Monday);
    int eclipses=0,cycles=0,transitions=0;
    auto previous=Sample(0.);
    for(int day=0;day<LunarDays;++day)
    {
        assert(date.Day==(RegiaWeek::Monday+day)%7&&date.LunarDay==day);
        const bool event=date.At(Greatest).Totality();
        assert(event==(day==2||day==179));
        eclipses+=event;
        for(int j=0;j<1200;++j)
        {
            const auto f=date.At(double(j));
            assert(f.MoonDim>=0.f&&f.MoonDim<=1.f&&f.MoonGain>=0.f&&f.MoonGain<=1.f);
            assert(f.Illuminated>=0.f&&f.Illuminated<=1.f);
            assert(f.Eclipse==0.f||(event&&f.Eclipse>=1.f&&f.Eclipse<=2.f));
            assert(std::abs(f.Moon.Altitude-previous.Moon.Altitude)<.36);
            assert(std::abs(std::remainder(f.Moon.Yaw-previous.Moon.Yaw,360.))<1.65);
            assert(std::abs(direct(f)-direct(previous))<.033);
            assert(f.StarRadiance()>=f.Stars&&f.StarRadiance()<=2.46f*f.Stars);
            assert(std::abs(f.StarRadiance()-previous.StarRadiance())<.20f);
            if(f.PhaseIndex()!=previous.PhaseIndex())
            {
                assert(f.PhaseIndex()==(previous.PhaseIndex()+1)%8);
                ++transitions;
            }
            if(f.Phase<previous.Phase)++cycles;
            previous=f;
        }
        const auto next=date.At(Period-.00001);
        assert(date.CrossDawn(Period));
        close(date.At(0.),Sample(Period,day));
        close(date.At(0.),Sample(0.,day+1));
        assert(std::abs(direct(date.At(0.))-direct(next))<1.e-5);
    }
    close(date.At(0.),Sample(0.));
    assert(eclipses==2&&cycles==12&&transitions==96);
    std::printf("%d samples, %d phase changes, %d months, %d total eclipses. Calendar wrap passed.\n",
                LunarDays*1200,transitions,cycles,eclipses);
}
"""


def check():
    include=Path(__file__).resolve().parents[1]/'Source'/'Regia'
    with TemporaryDirectory() as folder:
        root=Path(folder)
        source=root/'moon.cpp'
        source.write_text(PROBE,encoding='ascii')
        exe=root/'moon.exe'
        cpp=which('g++') or which('clang++')
        if cpp:
            command=[cpp,'-std=c++17','-Wall','-Wextra','-Werror','-I',str(include),str(source),'-o',str(exe)]
        elif which('cl'):
            command=['cl','/nologo','/std:c++17','/W4','/WX','/I'+str(include),str(source),'/Fe:'+str(exe)]
        else:
            raise RuntimeError('A C++17 compiler is required for the lunar clock check.')
        subprocess.run(command,cwd=root,timeout=60,check=True)
        subprocess.run([str(exe)],cwd=root,timeout=20,check=True)


if __name__=='__main__':
    check()
