#pragma once

// Centimetres, seconds, and a normalized handle travel. Kept independent of
// the renderer so the same sweep and curfew logic can be exercised offline.
namespace RegiaHinge
{
    inline bool InPassage(double Side,double Out,double Z,double Width,double Height)
    {
        // The street is +Y. A pawn leaning on the outside of a barred
        // door is still outside. The swept guard protects a straddling pawn.
        return Side>=-Width*.5&&Side<=Width*.5&&Out>=-245.&&Out<0.&&Z>=-46.&&Z<Height;
    }

    struct FMotion
    {
        float Travel=1.f,Delay=0.f;
        bool bOpen=true,bBarred=false,bWaiting=false;

        void Press()
        {
            if(bBarred)return;
            Delay=0.f;
            bWaiting=false;
            bOpen=!bOpen;
        }

        void Curfew(bool Night,bool Occupied,float Stagger,float Dt)
        {
            const bool Changed=bBarred!=Night;
            if(Changed)
            {
                bBarred=Night;
                Delay=Stagger;
            }
            if(Changed||Delay>0.f)
            {
                Delay-=Dt;
                if(Delay>0.f)
                {
                    if(Night&&Occupied)bOpen=true;
                    return;
                }
                bOpen=!Night;
            }
            // Someone already inside can always leave. Recheck at night
            // even after settling, for a restored visitor or a late arrival.
            if(Night)bOpen=Occupied;
        }

        float Next(float Step)const
        {
            const float T=Travel+(bOpen?Step:-Step);
            return T<0.f?0.f:(T>1.f?1.f:T);
        }

        static float Ease(float T){return T*T*(3.f-2.f*T);}
    };

    inline double GapSquared(double X,double Y,double Width)
    {
        const double Side=X<0.?X:(X>Width?X-Width:0.);
        return Side*Side+Y*Y;
    }

    // The visitor is expressed in the old and proposed leaf frames. For
    // a turn under 180 degrees the minimum gap to the radial segment is at
    // one endpoint of travel or on the ray crossing the visitor. This also
    // guards the full arc on a dropped frame. A door may retreat from a
    // visitor who is already touching its conservative hardware envelope.
    inline bool Swept(double X,double Y,double EndX,double EndY,double Turn,double Width,double Radius)
    {
        const double Before=GapSquared(X,Y,Width);
        const double After=GapSquared(EndX,EndY,Width);
        if(After<Radius*Radius&&After<=Before)return true;
        return Y*Turn>0.&&EndY*Turn<0.&&X*X+Y*Y<(Width+Radius)*(Width+Radius);
    }
}
