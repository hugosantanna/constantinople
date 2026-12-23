#pragma once
#include "YardModels.h"

// Both input and painting recompute the same layout after a resize.
namespace RegiaModelUI
{
    enum EButton : int32
    {
        PrevActor,Actors,NextActor,Weapons,Objects,Help,Language,Leave,
        PrevClip,Motions,NextClip,Timeline,Play,Previous,Next,Replay,Speed,Detail,Reset,Angle,
        Dismiss,PrevPage,NextPage,Cancel,Confirm,FirstRow,EndRows=FirstRow+8,
        Orbit,SwapLeft,SwapRight,AngleBack
    };
    struct FBox2
    {
        float X=0,Y=0,W=0,H=0;
        float Mid()const{return X+.5f*W;}
        float Centre()const{return Y+.5f*H;}
        bool Contains(float PX,float PY)const{return X<=PX&&PX<X+W&&Y<=PY&&PY<Y+H;}
    };
    struct FLayout
    {
        using EPanel=FYardModels::EPanel;
        const float Unit,W,H,Span,L,R,Footer;
        const EPanel Panel;
        const int32 First,Rows;
        FBox2 Boxes[EndRows];
        FBox2 Sheet;

        FLayout(int32 SX,int32 SY,const FYardModels& Desk):
            Unit(FMath::Max(.01f,FMath::Min(SX/930.f,SY/760.f))),W(SX/Unit),H(SY/Unit),
            Span(FMath::Min(1280.f,W-56.f)),L((W-Span)*.5f),R(L+Span),Footer(H-166.f),
            Panel(Desk.Panel),First(Desk.Row/8*8),Rows(FMath::Clamp(Desk.Count()-First,0,8))
        {
            if(Panel!=EPanel::None)
            {
                const bool LeaveNow=Panel==EPanel::Quit,Guide=Panel==EPanel::Help;
                const float Width=Guide?680.f:LeaveNow?466.f:526.f;
                const float Height=Guide?564.f:LeaveNow?206.f:574.f;
                const float A=.5f*(W-Width),B=.5f*(H-Height);
                Sheet={A,B,Width,Height};
                Boxes[Dismiss]={A+Width-61,B+16,44,40};
                if(LeaveNow)
                {
                    Boxes[Cancel]={A+25,B+130,200,48};
                    Boxes[Confirm]={A+241,B+130,200,48};
                }
                else if(!Guide)
                {
                    for(int32 I=0;I<Rows;++I)Boxes[FirstRow+I]={A+22,B+77+I*53,Width-44,51};
                    if(Desk.Count()>8)
                    {
                        Boxes[PrevPage]={A+22,B+516,54,40};
                        Boxes[NextPage]={A+Width-76,B+516,54,40};
                    }
                }
                return;
            }
            const float Heading=FMath::Min(405.f,Span*.393f);
            Boxes[PrevActor]={L,18,39,55};
            Boxes[Actors]={L+42,18,Heading-84,55};
            Boxes[NextActor]={L+Heading-39,18,39,55};
            if(Desk.Person())Boxes[Weapons]={L+Heading+13,18,Span-Heading-315,55};
            Boxes[Objects]={R-288,24,121,43};
            Boxes[Help]={R-161,24,53,43};
            Boxes[Language]={R-102,24,53,43};
            Boxes[Leave]={R-43,24,43,43};
            Boxes[PrevClip]={L,Footer+7,42,45};
            Boxes[Motions]={L+46,Footer+7,249,45};
            Boxes[NextClip]={L+299,Footer+7,42,45};
            Boxes[Timeline]={L,Footer+54,Span,27};
            Boxes[Angle]={R-196,Footer-50,196,40};
            const float B=Footer+87;
            const float Available=Span-106;
            const auto Add=[&](int32 Id,float X,float Size){Boxes[Id]={L+X,B,Size,45};};
            Add(Play,0,Available*.205f);
            Add(Previous,Available*.205f+7,42);
            Add(Next,Available*.205f+54,42);
            Add(Replay,Available*.205f+102,Available*.177f);
            Add(Speed,Available*.382f+108,Available*.144f);
            Add(Detail,Available*.526f+114,Available*.252f-12);
            Add(Reset,Available*.778f+108,Available*.222f-2);
        }

        const FBox2& Box(int32 Key)const{return Boxes[Key];}
        int32 Pick(float PX,float PY)const
        {
            for(int32 I=0;I<EndRows;++I)if(Boxes[I].Contains(PX/Unit,PY/Unit))return I;
            return INDEX_NONE;
        }
        int32 Scrub(float PX,int32 Limit)const
        {
            return FMath::RoundToInt(FMath::Clamp((PX/Unit-L)/Span,0.f,1.f)*Limit);
        }
    };
}
