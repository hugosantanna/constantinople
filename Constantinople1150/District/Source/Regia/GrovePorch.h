// Distances are measured along the actual porch route, in centimetres.
// The daylight clock stops when the curfew starts. Seeking back to dawn
// therefore retraces the same steps even after an interrupted departure.
#pragma once

#include <cmath>

namespace RegiaPorch
{
    enum class EFacing { Work, Street, Along, Back, IntoDoor, OutOfDoor };
    struct FPose
    {
        float Distance;
        EFacing Face;
    };

    inline FPose Day(float Clock,float Delay,float Junction)
    {
        // The sixteen staggered response times also give each household a
        // different watch length, start phase and walking speed.
        if(Junction<=0.f)return {0.f,EFacing::Street};
        const float Seed=std::fmod(Delay*5.927f+.107f,1.f);
        const float AtWork=6.2f+8.7f*Seed;
        const float Watch=9.5f+11.2f*std::fmod(Delay*3.82f+.44f,1.f);
        const float Trip=Junction/(91.f+22.f*Seed);
        const float Period=AtWork+2.f*Trip+Watch;
        const float T=std::fmod(Clock+Seed*Period,Period);
        const float Return=AtWork+Trip+Watch;
        if(T<AtWork-.48f)return {0.f,EFacing::Work};
        if(T<AtWork)return {0.f,EFacing::Along};
        if(T<AtWork+Trip)return {Junction*(T-AtWork)/Trip,EFacing::Along};
        if(T<Return-.54f)return {Junction,EFacing::Street};
        if(T<Return)return {Junction,EFacing::Back};
        return {Junction*(1.f-(T-Return)/Trip),EFacing::Back};
    }

    inline FPose Locate(float Clock,float Delay,float Junction,float End,float Curfew,bool Night)
    {
        const FPose Start=Day(Clock,Delay,Junction);
        if(Curfew<=Delay || (!Night&&Curfew<=Delay+.47f))return Start;
        // Turning to face the doorway precedes the walk. A resident already
        // looking out into the lane simply has less ground to cover.
        const float Time=Curfew-Delay-.47f;
        float Along=Start.Distance+(Time>0.f?Time:0.f)*End/3.56f;
        if(Along>=End)return {End,EFacing::IntoDoor};
        if(Along>=Junction)return {Along,Night?EFacing::IntoDoor:EFacing::OutOfDoor};
        return {Along,Night?EFacing::Along:EFacing::Back};
    }
}
