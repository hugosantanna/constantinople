// CPU-only test of the two one-way releases. Build outside the Unreal module.
#include "../Source/Regia/DaphneSequence.h"
#include <cassert>
#include <cmath>
#include <iostream>

int main()
{
    using RegiaDaphne::FSequence;
    FSequence seal;
    assert(!seal.PressSeal(0.,0.,-8.64));
    assert(!seal.PressSeal(0.,0.,4.8));
    assert(!seal.PressSeal(.56,.56,0.));
    assert(seal.PressSeal(.44,.43,.015));
    assert(!seal.PressSeal(.44,.43,.015));
    assert(!seal.Tick(.10)&&seal.Gallery()==0.&&seal.Plate()>.49);
    assert(!seal.Tick(3.)&&seal.Plate()==1.&&seal.Gallery()==1.);
    assert(seal.West()==0.);
    // The upper plate and the lower response can be in progress together.
    // No elapsed time or a paused frame must advance either release.
    FSequence both;
    assert(both.PressSeal(.76,0.,-.18));
    assert(both.Strike(0)&&both.Strike(0)&&both.Notes==1);
    assert(both.Strike(2)&&both.Notes==0);
    assert(both.Strike(0)&&both.Strike(1)&&both.Strike(2));
    assert(!both.Tick(0.)&&!both.Tick(-1.)&&both.Plate()==0.&&both.West()==0.);
    assert(both.Tick(FSequence::AnswerDelay)&&both.Plate()==1.&&both.Gallery()>0.);
    assert(!both.Tick(1.3)&&both.West()>0.&&both.Gallery()<1.);
    const double upper=both.Gallery(),lower=both.West();
    assert(!both.Tick(0.)&&upper==both.Gallery()&&lower==both.West());
    assert(!both.Tick(10.)&&both.Gallery()==1.&&both.West()==1.);
    assert(!both.PressSeal(0.,0.,0.)&&!both.Strike(0));
    int paths=0;
    for(int a=0;a<3;++a)for(int b=0;b<3;++b)for(int c=0;c<3;++c)
    {
        FSequence s;
        assert(!s.Strike(-1)&&!s.Strike(3));
        assert(s.Strike(a)&&s.Strike(b)&&s.Strike(c));
        assert(s.Notes==3 ? (a==0&&b==1&&c==2) : !(a==0&&b==1&&c==2));
        if(s.Notes<3)
        {
            assert(!s.Tick(100.)&&s.West()==0.);
            assert(s.Strike(0)&&s.Strike(1)&&s.Strike(2));
        }
        assert(!s.Strike(0)&&!s.Strike(1));
        assert(!s.Tick(.42)&&s.Tick(.02)&&s.West()==0.);
        assert(!s.Tick(1.22)&&s.West()==0.);
        assert(!s.Tick(.02)&&s.West()>0.);
        assert(!s.Tick(8.)&&s.West()==1.&&s.Gallery()==0.);
        ++paths;
    }
    for(int hz: {15,24,30,60,90,144,240})
    {
        FSequence s;
        s.Strike(0);s.Strike(1);s.Strike(2);
        int chords=0;
        for(int frame=0;frame<hz*7;++frame)
        {
            const double before=s.West();
            if(s.Tick(1./hz))++chords;
            assert(s.West()>=before&&s.West()<=1.);
            if((frame+1.)/hz<1.66999)assert(s.West()==0.);
            if((frame+1.)/hz>4.121)assert(s.West()==1.);
        }
        assert(chords==1);
    }
    std::cout<<"PASS "<<paths<<" three-note combinations with recovery, seven frame rates, upper seal bounds, pauses and simultaneous releases\n";
}
