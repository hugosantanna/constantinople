// Riding tack uses the same hoof solver as the Porters pack donkey.
// No UE types here. The baked skeleton can be evaluated in headless tests.
#pragma once
#include "FishPackMotion.h"

namespace RegiaPack
{
struct Riding
{
    double Trot=0., Hands=0., TurnInput=0., Canter=0.;

    void Reins(Motion& Body) const
    {
        // Two bit rings follow the skull. Both ends follow either the bow of
        // the saddle or the rider's closed palms. Let the slack droop under
        // its own weight, with a small outward curve around the neck.
        V Ends[2];
        for(int Side=0;Side<2;++Side)
        {
            const double Sign=Side?-1.:1.;
            const int Start=Line+(Side?9:7);
            const int Direction=Side?1:-1;
            const int Bit=Start+7*Direction;
            const V Mouth=Body.Map(Poll,Body.Bind[Bit]);
            const V Hold=Body.Bind[Start];
            const V Bow{Sign*11.7,11.,Body.bHorse?158.:118.};
            const V Palm=Body.Map(Saddle,Bow*(1.-Hands)+Hold*Hands);
            Ends[Side]=Palm;
            for(int I=0;I<8;++I)
            {
                const double T=I/7.;
                const double Span=std::sin(T*Turn*.5);
                const V Hang=Body.bHorse?V{Sign*(6.5+3.*(1.-Hands)),0.,-7.5+3.5*(1.-Hands)}:
                    V{Sign*(3.4+3.9*(1.-Hands)),0.,-7.5-4.1*(1.-Hands)};
                const V Point=Palm*(1.-T)+Mouth*T+Hang*Span;
                Body.Pose[Start+I*Direction]={Point,Body.Pose[I<4?Saddle:Poll].Rotation};
            }
        }
        Body.Pose[Line+8]={(Ends[0]+Ends[1])*.5+V{0.,-2.74,-7.},Body.Pose[Saddle].Rotation};
    }
};
}
