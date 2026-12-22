#pragma once
#include "YardModels.h"

// Named, repeatable views. Views use the stage axes. Left and right
// are the subject's own sides. A view is recognised from the live camera
// values. Any drag, tilt or zoom therefore drops the name from the code.
namespace RegiaModelView
{
    struct FAngle
    {
        const TCHAR* Id;
        const TCHAR* EN;
        const TCHAR* PT;
        float Orbit;
    };
    inline constexpr int32 Count=6;
    inline const FAngle Angles[Count]={
        {TEXT("front"),TEXT("Front"),TEXT("Frente"),0.f},
        {TEXT("right34"),TEXT("Right 3/4"),TEXT("3/4 direito"),45.f},
        {TEXT("right"),TEXT("Right side"),TEXT("Lado direito"),90.f},
        {TEXT("back"),TEXT("Back"),TEXT("Costas"),180.f},
        {TEXT("left"),TEXT("Left side"),TEXT("Lado esquerdo"),-90.f},
        {TEXT("left34"),TEXT("Left 3/4"),TEXT("3/4 esquerdo"),-45.f}
    };
    inline constexpr int32 BothHands=4;
    inline const TCHAR* const Targets[]={TEXT("full"),TEXT("grip"),TEXT("head"),TEXT("off"),TEXT("hands")};
    inline constexpr int32 FocusCount=UE_ARRAY_COUNT(Targets);

    // The face at eye level fills the stage below the title bar.
    inline float Tilt(int32 Focus){return Focus==2?0.f:8.f;}
    inline float Scale(int32 Focus){return Focus==2?1.45f:1.f;}

    inline int32 Current(const FYardModels& D)
    {
        if(!FMath::IsNearlyEqual(D.Pitch,Tilt(D.Focus),.01f)||
           !FMath::IsNearlyEqual(D.Zoom,Scale(D.Focus),.001f))return INDEX_NONE;
        for(int32 I=0;I<Count;++I)
            if(FMath::Abs(FMath::FindDeltaAngleDegrees(D.Orbit,Angles[I].Orbit))<.01f)return I;
        return INDEX_NONE;
    }
    inline void Apply(FYardModels& D,int32 Angle)
    {
        D.Orbit=Angles[Angle].Orbit;
        D.Pitch=Tilt(D.Focus);D.Zoom=Scale(D.Focus);D.Cut=true;
    }
    // From a free orbit, either direction starts at the front.
    inline void Turn(FYardModels& D,int32 Step)
    {
        const int32 At=Current(D);
        Apply(D,At==INDEX_NONE?0:(At+Step+Count)%Count);
    }
    inline FString Suffix(const FYardModels& D)
    {
        const int32 At=Current(D);
        return At==INDEX_NONE?FString():FString::Printf(TEXT(":%s-%s"),Targets[D.Focus],Angles[At].Id);
    }
    inline bool Read(const FString& Name,int32& Focus,int32& Angle)
    {
        FString Target,Side;
        if(!Name.Split(TEXT("-"),&Target,&Side))return false;
        Focus=Angle=INDEX_NONE;
        for(int32 I=0;I<FocusCount;++I)if(Target.Equals(Targets[I],ESearchCase::IgnoreCase))Focus=I;
        for(int32 I=0;I<Count;++I)if(Side.Equals(Angles[I].Id,ESearchCase::IgnoreCase))Angle=I;
        return Focus!=INDEX_NONE&&Angle!=INDEX_NONE;
    }
}
