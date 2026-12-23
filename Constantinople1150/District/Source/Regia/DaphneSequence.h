#pragma once

// One-way releases. Both corridors can always be retraced. No campaign flags,
// navigation state, frame counts or audio callbacks are needed to finish.
namespace RegiaDaphne
{
    struct FSequence
    {
        static constexpr double AnswerDelay=.43;
        static constexpr double Strum=1.240;
        static constexpr double GateSeconds=2.45;
        int Notes=0;
        bool bSeal=false,bAnswer=false;
        double AnswerTime=0.,SealTime=0.;

        static double Lift(double T)
        {
            return T<=0.?0.:(T>=1.?1.:T*T*(3.-2.*T));
        }

        // Each pedestal carries one, two or three raised bands. A new low
        // note after a mistake restarts the phrase without another press.
        bool Strike(int Bowl)
        {
            if(Bowl<0||Bowl>=3||Notes==3)return false;
            Notes=Bowl==Notes ? Notes+1 : (Bowl==0 ? 1 : 0);
            return true;
        }

        bool PressSeal(double DX,double DY,double Height)
        {
            if(bSeal||Height<-.18||Height>.20||DX*DX+DY*DY>.76*.76)return false;
            bSeal=true;
            return true;
        }

        // True exactly once, when the kithara answers. The west grille
        // starts to rise at the end of the strum, even in a silent playthrough.
        bool Tick(double Seconds)
        {
            if(Seconds<=0.)return false;
            if(bSeal&&SealTime<2.4)SealTime+=Seconds;
            if(Notes<3)return false;
            if(AnswerTime<AnswerDelay+Strum+GateSeconds)AnswerTime+=Seconds;
            if(bAnswer||AnswerTime<AnswerDelay)return false;
            bAnswer=true;
            return true;
        }

        double Plate()const{return Lift(SealTime/.20);}
        double Gallery()const{return Lift((SealTime-.17)/2.14);}
        double West()const{return Lift((AnswerTime-AnswerDelay-Strum)/GateSeconds);}
    };
}
