#include "../Source/Regia/GrovePorch.h"
#include <cstdio>
#include <cassert>
#ifdef NDEBUG
#error "Use an assertions-enabled build for the porch test"
#endif
#include <cmath>

// Use the generated lengths of the sixteen unscaled routes.
int main()
{
    using namespace RegiaPorch;
    int n=0,frames=0,departures=0;
    float maxSpeed=0.f,maxShut=0.f;
    float wait,a,b;
    while(std::scanf("%f%f%f",&wait,&a,&b)==3)
    {
        int Work=0,Watch=0,Trips=0;
        float Last=Day(0,wait,a).Distance;
        for(int frame=1;frame<=120*120;frame++)
        {
            auto P=Day(frame/120.f,wait,a);
            Work+=P.Face==EFacing::Work;
            Watch+=P.Face==EFacing::Street;
            Trips+=P.Distance>0.f&&P.Distance<a;
            assert(P.Distance>=-.05f&&P.Distance<=a+.05f);
            assert(std::abs(P.Distance-Last)<1.1f);
            Last=P.Distance;
        }
        assert(Work>700&&Watch>1000&&Trips>450);
        for(int moment=0;moment<=60*20;moment++)
        {
            const float t=moment*.05f;
            float Last=Day(t,wait,a).Distance;
            float Shut=10.f;
            for(int j=0;j<=8*30;j++)
            {
                const float c=j/30.f;
                auto In=Locate(t,wait,a,b,c,true);
                auto Out=Locate(t,wait,a,b,c,false);
                assert(std::abs(In.Distance-Out.Distance)<.001f);
                assert(In.Distance>=Last-.001f&&In.Distance<=b+.001f);
                const float V=std::abs(In.Distance-Last)*30;
                assert(V<176.1f);
                if(V>maxSpeed)maxSpeed=V;
                if(In.Distance>=b&&c<Shut)Shut=c;
                if(c>=5.03f)assert(In.Distance==b);
                if(c==0.f)assert(std::abs(Out.Distance-Day(t,wait,a).Distance)<.001f);
                Last=In.Distance;
                ++frames;
            }
            if(Shut>maxShut)maxShut=Shut;
            ++departures;
        }
        ++n;
    }
    assert(n==16);
    std::printf("%d households, %d departure times, %d mirrored samples, fastest %.2f cm/s, last inside %.3f s\n",n,departures,frames,maxSpeed,maxShut);
}
