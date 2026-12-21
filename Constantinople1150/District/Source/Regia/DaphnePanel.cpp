#include "DaphnePanel.h"
#include "DaphneWinch.h"
#include "CryptChoice.h"
#include "CryptThreats.h"
#include "YardMenuArt.h"

namespace DaphnePanel
{
const TCHAR* RouteName(int32 Room,bool PT)
{
    switch(Room)
    {
        case DaphneWinch::Watchers:return PT?TEXT("Vigias"):TEXT("Watchers");
        case DaphneWinch::Rack:return PT?TEXT("Estante de armas"):TEXT("Weapon rack");
        case DaphneWinch::Coffer:return PT?TEXT("Cofre"):TEXT("Coffer");
        default:return TEXT("");
    }
}

const TCHAR* Landmark(const DaphneWinch::FState& State,int32 Index,bool PT)
{
    const bool Second=State.Cue(Index)==1;
    switch(State.Route(Index))
    {
        case DaphneWinch::Watchers:return Second?(PT?TEXT("Três estátuas"):TEXT("Three statues")):
            (PT?TEXT("Caixão de ferro"):TEXT("Iron coffin"));
        case DaphneWinch::Rack:return Second?(PT?TEXT("Tijolos soltos"):TEXT("Scattered bricks")):
            (PT?TEXT("Quatro lanças"):TEXT("Four spears"));
        case DaphneWinch::Coffer:return Second?(PT?TEXT("Fechadura de bronze"):TEXT("Bronze lock")):
            (PT?TEXT("Cintas de ferro"):TEXT("Iron bands"));
        default:return TEXT("");
    }
}

using namespace RegiaYardUI;

// The capstan and the three scenes follow the existing palace props in
// palace_deposits.py and palace_guardians.py. The bright detail is the clue.
struct FEmblem final : FMark
{
    using FMark::FMark;
    const FTint Cedar=PanelTint(0x865039,Brass);
    const FTint Steel=PanelTint(0x73949c,Smoke);

    void Winch()
    {
        Dot(50,50,49,Slate,Ink,32);
        Arc(50,50,47,0,360,Brass,1.6f,32);
        Q(19,75,81,75,77,83,23,83,Steel,Slate);
        Q(32,34,68,34,73,74,27,74,Cedar,Ink);
        for(int32 I=0;I<9;++I)
        {
            const float Y=43+3.2f*I;
            L(32-I*.45f,Y,68+I*.45f,Y+1.8f,Brass,3.4f);
            L(32-I*.45f,Y-1,51,Y,Gold,1.3f);
        }
        Q(26,26,74,26,74,39,26,39,Honey,Cedar);
        for(float Sign:{-1.f,1.f})
        {
            L(50,30,50+34*Sign,30+13*Sign,Ink,9);
            L(50,30,50+34*Sign,30+13*Sign,Honey,5);
            L(50,30,50+34*Sign,30-13*Sign,Cedar,6);
            L(50,29,50+34*Sign,29-13*Sign,Gold,2);
        }
        Dot(50,30,12,Light,Brass,12);
        Jewel(50,30,5,Slate);
        L(20,74,80,74,Gold,2);
    }

    void Watchers(bool Statues)
    {
        for(int32 I=-1;I<=1;++I)
        {
            const float X=50+I*27,Y=I?38:31;
            const auto Robe=Statues?Ivory:Steel;
            Arc(X,Y,12,180,360,Brass,2);
            for(float D:{-11.f,11.f})L(X+D,Y,X+D,66,Steel,2);
            Dot(X,Y+2,8,Honey,Statues?Gold:Brass,16);
            Dot(X,Y+3,5,Light,Brass,12);
            Q(X-5,Y+10,X+5,Y+10,X+8,69,X-8,69,Robe,Steel);
            L(X-5,Y+11,X+4,Y+18,Brass,2);
            L(X,Y+17,X-3,61,Slate,1);
        }
        Q(11,67,89,67,87,84,13,84,Steel,Slate);
        Q(11,67,19,60,81,60,89,67,Statues?Smoke:Ivory,Steel);
        for(float X:{19.f,29.f,71.f,81.f})L(X,68,X,83,Ink,3);
        L(12,68,88,68,Statues?Smoke:Light,2);
        Q(37,61,63,61,60,87,40,87,Rose,Cedar);
        Sun(50,74,8,Gold);
    }

    void Rack(bool Bricks)
    {
        for(float X:{19.f,81.f})L(X,35,X,84,Cedar,7);
        for(float Y:{40.f,69.f})L(13,Y,87,Y,Brass,6);
        for(float X:{28.f,42.f,58.f,72.f})
        {
            L(X,30,X,82,Honey,2.7f);
            T(X-5,29,X,12,X,35,Bricks?Smoke:Ivory);
            T(X+5,29,X,12,X,35,Steel);
            L(X-3,34,X+3,34,Gold,2);
        }
        for(int32 I=0;I<5;++I)
        {
            const float X=9.f+I*17,Y=I%2?81.f:77.f;
            Q(X,Y,X+14,Y-1,X+15,Y+6,X+1,Y+8,Bricks?Down:Rose,Cedar);
            L(X,Y,X+14,Y-1,Bricks?Gold:Brass,1.3f);
        }
    }

    void Coffer(bool Lock)
    {
        Q(11,41,89,41,88,79,12,79,Cedar,Brass);
        Q(9,31,91,31,91,43,9,43,Honey,Cedar);
        Q(9,31,18,23,82,23,91,31,Brass,Gold);
        for(float X:{18.f,28.f,72.f,82.f})
        {
            L(X,31,X,79,Ink,7);
            L(X,31,X,79,Lock?Smoke:Azure,4);
            for(float Y:{36.f,51.f,63.f,74.f})Dot(X,Y,1.4f,Light,Honey,6);
        }
        L(10,44,90,44,Ink,3);
        Q(40,38,60,38,60,60,40,60,Lock?Light:Honey,Brass);
        Dot(50,46,3.6f,Ink,Ink);
        L(50,47,50,55,Ink,3);
        if(Lock)Sun(64,35,8,Light);
    }
};

struct FPanel final : FPaint
{
    const DaphneWinch::FState& S;
    const bool PT,Pad,Solved;
    const float W;
    const FTint Field=PanelTint(0x11212b,Slate);
    const FTint Wood=PanelTint(0x714537,Brass);
    const FTint Steel=PanelTint(0x617f87,Smoke);

    FPanel(AHUD& Owner,UCanvas& Canvas,const DaphneWinch::FState& State,bool Portuguese,bool Controller,
        float Width,float K):FPaint(Owner,Canvas,K,(Canvas.SizeX-K*Width)*.5f,(Canvas.SizeY-K*744)*.5f),
        S(State),PT(Portuguese),Pad(Controller),Solved(S.Solved()),W(Width)
    {
        UseGuideType();
        FineLines=true;
    }

    const TCHAR* T(const TCHAR* EN,const TCHAR* BR)const{return PT?BR:EN;}

    void Heading()
    {
        Rect(-Left/Scale,-Top/Scale,Surface.SizeX/Scale,Surface.SizeY/Scale,Fade(Ink,.53f));
        Plate(16,15,W-32,714,Brass,Fade(Ink,.95f),16,1.6f);
        FEmblem(*this,88,72,86).Winch();
        Label(FString::Printf(TEXT("%s   ·   %s %u"),T(TEXT("DAPHNE"),TEXT("DAFNE")),
            T(TEXT("Seed"),TEXT("Semente")),S.Seed),149,48,18,Gold,W-430);
        Label(Solved?T(TEXT("Choose a route"),TEXT("Escolha uma rota")):
            T(TEXT("Balance the winch"),TEXT("Equilibre o guincho")),147,87,43,Ivory,W-422);
        const int32 Total=S.Total();
        Mid(T(TEXT("Raised total"),TEXT("Peso erguido")),W-212,48,19,Mist,126);
        Mid(FString::FromInt(Total),W-212,86,39,Solved?Up:Total>S.Goal?Down:Ivory,102);
        Diamond(W-151,72,4,Brass,2.2f);
        Mid(T(TEXT("Target"),TEXT("Meta")),W-92,48,19,Gold,94);
        Mid(FString::FromInt(S.Goal),W-92,86,39,Gold,94);
        FlowerRule(42,125,W-84);
        Mid(Solved?T(TEXT("The winch is balanced. Look for the landmark on your route."),
                TEXT("Guincho equilibrado. Procure o ponto indicado na rota.")):
            T(TEXT("Raise the weights that add up to the target."),TEXT("Erga os pesos até que a soma atinja a meta.")),
            W*.5f,152,23,Ivory,W-96);
    }

    void Drum(float X,bool Raised)
    {
        Disk(X,231,29,Slate,Ink);
        Arc(X,231,27,0,360,Brass,3);
        for(int32 I=0;I<8;++I)
        {
            const float A=I*PI/4.f+(Raised?.39f:0.f);
            Line(X,231,X+24*FMath::Cos(A),231+24*FMath::Sin(A),Honey,3);
        }
        Disk(X,231,11,Light,Brass,12);
        Diamond(X,231,5,Ink,1.4f);
    }

    void Weight(int32 I,float X)
    {
        const bool Raised=S.Raised(I),Focus=I==S.Selected;
        const float Y=Raised?328.f:407.f;
        const FTint Rim=Focus?Light:Raised?Gold:Smoke;
        Line(X,256,X,Y-43,Brass,7);
        for(float V=259;V<Y-46;V+=7)Line(X-3,V,X+3,V+3,Gold,2);
        Arc(X,Y-39,9,155,385,Rim,3);
        // The same number travels with its weight. A shorter rope, the
        // lever angle and the caption each distinguish a lifted weight.
        Cut(X-43,Y-35,86,74,Rim,Raised?Honey:Steel,13);
        Cut(X-39,Y-31,78,66,Raised?Light:Slate,Raised?Honey:Ink,11);
        Arc(X,Y+2,27,0,360,Raised?Brass:Edge,1.5f);
        Mid(FString::FromInt(S.Weight[I]),X,Y+2,36,Raised?Ink:Ivory,50);
        for(float D:{-33.f,33.f})Disk(X+D,Y+2,2.5f,Gold,Brass,8);
        if(Focus)Diamond(X,465,6,Gold,1.35f);
    }

    void Lever(int32 I,float X,float Span)
    {
        const bool Raised=S.Raised(I),Focus=I==S.Selected;
        if(Focus)Cut(X,477,Span,80,Light,Honey,9);
        else Plate(X,477,Span,80,Raised?Brass:Edge,Field,9);
        const float Grip=X+43,Tip=Raised?493.f:539.f;
        Cut(Grip-22,488,44,58,Ink,Field,10);
        Line(Grip-11,517,Grip+9,Tip,Brass,9);
        Line(Grip-11,516,Grip+9,Tip-1,Light,3);
        Disk(Grip-11,517,7,Honey,Brass);
        Disk(Grip+9,Tip,9,Raised?Light:Rose,Raised?Brass:Wood);
        Label(FString::Printf(TEXT("%s %d"),T(TEXT("Lever"),TEXT("Alavanca")),I+1),X+81,501,20,Focus?Ink:Mist,Span-96);
        Label(Raised?T(TEXT("Raised"),TEXT("Erguida")):T(TEXT("Lowered"),TEXT("Baixada")),
            X+81,531,24,Focus?Ink:Raised?Gold:Ivory,Span-96);
    }

    void Puzzle()
    {
        const float Span=(W-124)/3;
        const auto Start=[&](int32 I){return 48+I*(Span+14);};
        for(int32 I=0;I<3;++I)
        {
            const float X=Start(I),CX=X+.5f*Span,R=FMath::Min(103.f,Span*.5f-9);
            const auto Trim=I==S.Selected?Gold:Edge;
            Disk(CX,184+R,R,Field,Field,44);
            Rect(CX-R,184+R,2*R,270-R,Field);
            Arc(CX,184+R,R,180,360,Trim,1.7f,32);
            for(float Side:{-1.f,1.f})
            {
                Line(CX+R*Side,184+R,CX+R*Side,454,Trim,1.7f);
                Diamond(CX+R*Side,447,4,Brass,1.6f);
            }
            Line(CX-R,454,CX+R,454,Trim);
        }
        Gradient(56,221,W-112,20,Brass,Wood);
        Rect(56,222,W-112,2,Honey);
        for(int32 I=0;I<3;++I)
        {
            const float X=Start(I),CX=X+.5f*Span;
            Drum(CX,S.Raised(I));
            Weight(I,CX);
            Lever(I,X,Span);
        }

        const int32 Sum=S.Total(),Max=S.Weight[0]+S.Weight[1]+S.Weight[2];
        const float Step=(W-316)/Max,Stop=51+S.Goal*Step;
        for(int32 N=0;N<Max;++N)
        {
            const auto Colour=N>=Sum?Slate:N>=S.Goal?Rose:Gold;
            Cut(52+Step*N,594,Step-3,13,Colour,Mix(Colour,Ink,.25f),2);
        }
        Line(Stop,584,Stop,617,Light,2);
        Diamond(Stop,584,4,Light);
        const int32 Gap=S.Goal-Sum;
        const FString Delta=Gap>0?FString::Printf(TEXT("%s %d"),T(TEXT("Short by"),Gap==1?TEXT("Falta"):TEXT("Faltam")),Gap):
            FString::Printf(TEXT("%s %d"),T(TEXT("Over by"),TEXT("Excesso de")),-Gap);
        End(Delta,W-54,600,24,Gap>0?Light:Down,185);
    }

    void Path(int32 I)
    {
        const bool Risk=I==1,Focus=I==S.Selected,Second=S.Cue(I)==1;
        const int32 Room=S.Route(I);
        const float Span=(W-116)*.5f,X=48+I*(Span+20),CX=X+Span*.5f;
        Plate(X,184,Span,388,Focus?Gold:Edge,Field,12,Focus?2.4f:1.2f);
        if(Focus)
        {
            Cut(X+5,189,Span-10,54,Light,Honey,9);
            Diamond(X+26,216,6,Ink,1.4f);
        }
        Mid(RouteName(Room,PT),CX,216,32,Focus?Ink:Ivory,Span-78);
        Disk(CX,328,78,Slate,Ink,48);
        Arc(CX,328,78,0,360,Focus?Brass:Edge,1.3f,48);
        FEmblem Mark(*this,CX,327,142);
        if(Room==DaphneWinch::Watchers)Mark.Watchers(Second);
        else if(Room==DaphneWinch::Rack)Mark.Rack(Second);
        else Mark.Coffer(Second);
        Mid(Landmark(S,I,PT),CX,429,24,Gold,Span-32);
        Rule(X+16,455,Span-32);
        const auto Preview=FCryptChoice::PalaceEntrance(S.Seed,Risk);
        const auto Count=Risk?T(TEXT("3 foes"),TEXT("3 inimigos")):T(TEXT("1 foe"),TEXT("1 inimigo"));
        Mid(CryptThreats::Title(Preview.Room,PT)+TEXT(" · ")+Count,CX,481,22,Risk?Down:Azure,Span-24);
        Mid(T(TEXT("Loot on victory"),TEXT("Saque ao vencer")),CX,515,18,Mist,Span-24);
        Mid(CryptLoot::Summary(Preview.Reward,PT),CX,544,23,Ivory,Span-25);
    }

    void Controls()
    {
        Rule(42,640,W-84,Brass);
        const float Step=(W-80)*.25f;
        for(int32 I=0;I<4;++I)
        {
            const auto Action=I==0?T(TEXT("Select"),TEXT("Selecionar")):
                I==1?(Solved?T(TEXT("Confirm"),TEXT("Confirmar")):S.Raised(S.Selected)?
                    T(TEXT("Lower"),TEXT("Baixar")):T(TEXT("Raise"),TEXT("Erguer"))):
                I==2?T(TEXT("Close"),TEXT("Fechar")):T(TEXT("Português"),TEXT("English"));
            const auto Key=I==1?(Pad?TEXT("A"):TEXT("E / Enter")):I==2?(Pad?TEXT("B"):TEXT("Esc")):TEXT("P");
            const float Keys=I==0?64.f:Pad||I==3?33.f:I==1?76.f:43.f;
            const float Words=FMath::Min(Measure(Action,20),Step-Keys-20);
            const float X=40+(I+.5f)*Step-(Keys+Words+10)*.5f;
            if(I==0)
            {
                for(int32 Side:{-1,1})
                {
                    const float U=X+32+Side*17;
                    if(Pad)DPad(*this,Side<0?0:2,U,683,Gold,26);
                    else
                    {
                        Plate(U-14,668,28,30,Brass,Slate,4);
                        Line(U-Side*3,676,U+Side*4,683,Gold,2.5f);
                        Line(U+Side*4,683,U-Side*3,690,Gold,2.5f);
                    }
                }
            }
            else
            {
                if(I==1)Cut(X,667,Keys,32,Light,Honey,5);
                else Plate(X,667,Keys,32,Brass,Slate,5);
                Mid(Key,X+Keys*.5f,683,18,I==1?Ink:Gold,Keys-6);
            }
            Label(Action,X+Keys+10,683,20,Ivory,Words);
        }
    }
};

void Draw(AHUD& Hud,UCanvas& Canvas,const DaphneWinch::FState& State,bool Portuguese,bool Pad)
{
    if(!GEngine||!GEngine->GetMediumFont()||!GWhiteTexture||Canvas.SizeX<2||Canvas.SizeY<2)return;
    const float K=FMath::Min(Canvas.SizeX/760.f,Canvas.SizeY/744.f);
    const float W=FMath::Min(Canvas.SizeX/K,1032.f);
    FPanel Page(Hud,Canvas,State,Portuguese,Pad,W,K);
    Page.Heading();
    if(Page.Solved)
    {
        Page.Path(0);
        Page.Path(1);
        const auto Key=Pad?TEXT("A"):TEXT("E");
        Page.Mid(Portuguese?FString::Printf(TEXT("Ao chegar ao ponto indicado, aperte %s para lutar."),Key):
            FString::Printf(TEXT("At the landmark, press %s to start the fight."),Key),W*.5f,606,22,Mist,W-100);
    }
    else Page.Puzzle();
    Page.Controls();
    Page.Flush();
}
}
