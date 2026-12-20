// Standalone CPU proof for the runtime travel, dusk transition and swept arc.
#include "../Source/Regia/HingeMotion.h"
#include <cassert>
#include <cmath>
#include <cstdio>
#include <initializer_list>
#ifdef NDEBUG
#error "Enable assertions for the door test"
#endif

using namespace RegiaHinge;

static void Day()
{
    FMotion M;
    assert(!InPassage(0.,41.7,3.,124.,223.)); // Street side at capsule contact.
    assert(!InPassage(0.,0.,3.,124.,223.));
    assert(!InPassage(87.,-108.,3.,124.,223.));
    assert(!InPassage(0.,-247.,3.,124.,223.));
    assert(!InPassage(0.,-90.,326.,124.,223.));
    assert(InPassage(0.,-41.7,3.,124.,223.));
    assert(M.bOpen&&!M.bBarred&&M.Travel==1.f);
    M.Press();
    M.Travel=M.Next(.25f);
    assert(FMotion::Ease(M.Travel)==.84375f);
    M.Press();
    assert(M.Travel==.75f&&M.Next(.5f)==1.f);
    M.Press();
    M.Travel=M.Next(1.f);
    M.Curfew(false,false,.5f,1.f);
    assert(!M.bOpen&&M.Travel==0.f);
    M.Press();
    M.Curfew(true,false,.5f,.25f);
    assert(M.bOpen&&M.bBarred);
    M.Curfew(true,true,.5f,1.f);
    M.Press();
    assert(M.bOpen&&M.bBarred);
    M.Curfew(true,false,.5f,.1f);
    M.Press();
    assert(!M.bOpen);
    // Someone restored on the inside can get out even after lockup.
    M.Curfew(true,true,.5f,.1f);
    assert(M.bOpen);
    M.Curfew(true,false,.5f,.1f);
    assert(!M.bOpen);
    M.Curfew(false,false,.5f,.25f);
    assert(!M.bBarred&&!M.bOpen);
    M.Curfew(false,false,.5f,.3f);
    assert(M.bOpen);
    M.Press();
    M.Curfew(false,false,.5f,1.f);
    assert(!M.bOpen);
    M.Curfew(true,true,2.f,.01f);
    assert(M.bOpen&&M.bBarred);
    M.Curfew(true,false,2.f,2.f);
    assert(!M.bOpen);
    M.Curfew(false,false,0.f,.01f);
    assert(M.bOpen&&!M.bBarred);
}

static int Sweep(double Width,double Radius)
{
    // Compare both signs of travel, from ordinary ticks to an entire turn.
    // Start clear of the guard. It is legal to move away from contact.
    int Cases=0;
    for(int Degrees:{-110,-90,-7,7,90,110})
    {
        const double Radians=Degrees*3.141592653589793/180.;
        const double C=std::cos(Radians),S=std::sin(Radians);
        for(int X=-220;X<=220;X+=6)
            for(int Y=-220;Y<=220;Y+=6)
            {
                if(GapSquared(X,Y,Width)<Radius*Radius)continue;
                ++Cases;
                const bool Blocked=Swept(X,Y,X*C+Y*S,Y*C-X*S,Degrees,Width,Radius);
                bool Found=false;
                for(int I=1;I<=128;++I)
                {
                    const double A=Radians*I/128.;
                    const double U=X*std::cos(A)+Y*std::sin(A),V=Y*std::cos(A)-X*std::sin(A);
                    if(GapSquared(U,V,Width)<Radius*Radius)
                    {
                        Found=true;
                        break;
                    }
                }
                assert(!Found||Blocked);
                if(Blocked&&!Found)assert(std::abs(std::hypot(X,Y)-Width-Radius)<.1);
            }
    }
    return Cases;
}

int main()
{
    Day();
    assert(Swept(100.,100.,100.,-100.,90.,171.,53.1));
    assert(!Swept(100.,-50.,89.,-68.,11.,171.,53.1));
    assert(Swept(100.,-50.,108.,-30.,-11.,171.,53.1));
    const int Cases=Sweep(171.,53.1)+Sweep(124.,43.7)+Sweep(93.7,44.1);
    std::printf("Passed dusk, exit, dawn, reversal and %d swept visitor cases.\n",Cases);
}
