#include "DaphnePanel.h"
#include "Folio.h"
#include "DaphneWinch.h"
#include "CryptChoice.h"
#include "CryptThreats.h"
#include "YardMenuArt.h"

namespace DaphnePanel
{
int32 Pick(const DaphneWinch::FState& State,int32 SX,int32 SY,float PX,float PY)
{
    if(SX<2||SY<2)return INDEX_NONE;
    return FBoard(SX,SY,RegiaYardUI::CornerScale).Hit(State,PX,PY);
}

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
    const FBoard& Board;
    const int32 Hover;
    const float W;
    const FTint Field=PanelTint(0x11212b,Slate);
    const FTint Wood=PanelTint(0x714537,Brass);
    const FTint Steel=PanelTint(0x617f87,Smoke);

    FPanel(AHUD& Owner,UCanvas& Canvas,const DaphneWinch::FState& State,bool Portuguese,bool Controller,
        const FBoard& Frame,int32 Over):FPaint(Owner,Canvas,Frame.K,Frame.OX,Frame.OY),
        S(State),PT(Portuguese),Pad(Controller),Solved(S.Solved()),Board(Frame),Hover(Over),W(Frame.W)
    {
        UseGuideType();
        FineLines=true;
    }

    const TCHAR* T(const TCHAR* EN,const TCHAR* BR)const{return PT?BR:EN;}

    #include "IronWinch.inl"

    void Frontispiece()
    {
        Folio::Shade(*this);
        Folio::Book(*this,16,15,W-32,714);
        const float Width=W-306;
        Folio::Print(*this,Folio::EPlate::Catacomb,26,25,Width,104,.46f,.375f);
        Gradient(26,25,Width,104,Fade(Ink,.98f),Fade(Folio::Indigo,.68f),true);
        Gradient(26,25,Width,104,Fade(Ink,0),Fade(Ink,.56f));
        Folio::Seal(*this,76,76,33);
        Label(FString::Printf(TEXT("%s   /   %s %u"),T(TEXT("DAPHNE"),TEXT("DAFNE")),
                T(TEXT("Seed"),TEXT("Semente")),S.Seed),129,52,18,Gold,Width-118);
        Label(Solved?T(TEXT("Choose a route"),TEXT("Escolha uma rota")):
            T(TEXT("Balance the winch"),TEXT("Equilibre o guincho")),128,91,42,Ivory,Width-118);
        Folio::Leaf(*this,W-279,25,253,104);
        const int32 Total=S.Total();
        Mid(T(TEXT("Raised"),TEXT("Erguido")),W-211,53,19,Folio::Sepia,104);
        Mid(FString::FromInt(Total),W-211,91,41,Solved?Folio::Verdigris:Total>S.Goal?
            Folio::Rubric:Folio::Script,102);
        Diamond(W-151,77,3,Folio::Rubric,2.f);
        Mid(T(TEXT("Target"),TEXT("Meta")),W-92,53,19,Folio::Sepia,96);
        Mid(FString::FromInt(S.Goal),W-92,91,41,Folio::Rubric,95);
        Mid(Solved?T(TEXT("Balanced. Select a route, then confirm it."),
                TEXT("Em equilíbrio. Selecione uma rota e confirme.")):
            T(TEXT("Raise the weights that add up to the target."),TEXT("Erga os pesos até que a soma atinja a meta.")),
            W*.5f,155,23,Ivory,W-78);
    }

    void Portal(int32 I)
    {
        const auto B=Board.Route(I);
        const float X=B.X,U=B.CX(),Span=B.W;
        const bool Selected=I==S.Selected,Risk=I==1;
        const int32 Room=S.Route(I);
        const auto Route=FCryptChoice::PalaceEntrance(S.Seed,Risk);
        const auto Main=Selected?Folio::Script:Ivory;
        const auto Sub=Selected?Folio::Sepia:Mist;
        const auto Accent=Selected?Folio::Rubric:Gold;
        const auto Threat=Selected?(Risk?Folio::Rubric:Folio::Verdigris):(Risk?Down:Azure);
        const bool Hot=Hover==I;
        Cut(X,B.Y,Span,B.H,Hot?Light:Selected?Gold:Brass,Hot?Gold:Brass,B.Corner);
        Cut(X+2,B.Y+2,Span-4,B.H-4,Selected?Folio::Paper:Slate,
            Selected?Pigment(0xe8cfa4):Ink,B.Corner-1);
        if(Hot)Folio::Border(*this,X+6,B.Y+6,Span-12,B.H-12,Selected?Folio::Rubric:Gold,1.8f);
        if(Selected)
        {
            Folio::Bookmark(*this,X+17,184,28,47,Folio::Wax);
            Line(X+24,202,X+29,207,Light,2.4f);
            Line(X+29,207,X+38,196,Light,2.4f);
        }
        Mid(Selected?T(TEXT("SELECTED"),TEXT("SELECIONADA")):T(TEXT("ALTERNATIVE"),TEXT("ALTERNATIVA")),
            U,210,17,Accent,Span-100);
        Mid(RouteName(Room,PT),U,243,33,Main,Span-32);
        const float CY=341.f,R=68.f;
        Disk(U,CY,R+3,Folio::Lapis,Ink,48);
        Arc(U,CY,R,0,360,Brass,2,46);
        Arc(U,CY,R-5,0,360,Fade(Gold,.55f),1,46);
        for(int32 D:{-1,1})
        {
            const float Taper=FMath::Min(65.f,.5f*Span-R-40);
            Line(U+D*(R+11),CY,U+D*(R+Taper),CY,Fade(Accent,.55f));
            Diamond(U+D*(R+Taper+7),CY,3.5f,Accent,1.4f);
        }
        FEmblem Mark(*this,U,CY,121);
        if(Room==DaphneWinch::Watchers)Mark.Watchers(S.Cue(I)==1);
        else if(Room==DaphneWinch::Rack)Mark.Rack(S.Cue(I)==1);
        else Mark.Coffer(S.Cue(I)==1);
        Mid(Landmark(S,I,PT),U,435,22,Main,Span-30);
        Rect(X+22,455,Span-44,1,Fade(Accent,.54f));
        const auto Count=Risk?T(TEXT("3 foes"),TEXT("3 inimigos")):T(TEXT("1 foe"),TEXT("1 inimigo"));
        Mid(CryptThreats::Title(Route.Room,PT)+TEXT("  ·  ")+Count,U,480,22,Threat,Span-24);
        Mid(T(TEXT("LOOT ON VICTORY"),TEXT("SAQUE AO VENCER")),U,514,17,Sub,Span-32);
        Mid(CryptLoot::Summary(Route.Reward,PT),U,541,22,Main,Span-25);
    }

    void Portico()
    {
        if(Folio::Iron())
        {
            for(int32 I=0;I<3;++I)
            {
                const auto B=Board.Lever(I);
                const auto Wall=I==S.Selected?Pigment(0x2d2020):Pigment(0x1c1b1b);
                Gradient(B.X,191,B.W,271,Wall,Ink);
                Rect(B.CX()-1,253,2,190,Fade(Smoke,.2f));
                Rect(B.X,461,B.W,1,I==S.Selected?Folio::Wax:Edge);
            }
        }
        else for(int32 I=0;I<3;++I)
        {
            const auto B=Board.Lever(I);
            const float U=B.CX(),R=FMath::Min(103.f,.5f*B.W-8);
            const bool Focus=I==S.Selected;
            const auto Tile=Focus?Folio::Lapis:Slate;
            const auto Trim=Focus?Gold:Brass;
            Disk(U,188+R,R,Tile,Tile,48);
            Gradient(U-R,188+R,2*R,267-R,Tile,Ink);
            Arc(U,188+R,R,180,360,Trim,1.7f,40);
            Arc(U,188+R,R-8,180,360,Fade(Trim,.52f),1.f,40);
            for(int32 J=1;J<20;++J)
            {
                const float Angle=PI+PI*J/20.f;
                const float A=FMath::Cos(Angle),D=FMath::Sin(Angle);
                Line(U+(R-8)*A,188+R+(R-8)*D,U+R*A,188+R+R*D,Trim);
            }
            for(float Sign:{-1.f,1.f})
            {
                const float A=U+Sign*(R-4);
                Rect(A-3,188+R,6,266-R,Fade(Trim,.26f));
                Line(A,188+R,A,454,Trim);
                for(float Y:{188+R,450.f})
                {
                    Rect(A-8,Y,16,3,Trim);
                    Rect(A-5,Y+4,10,2,Trim);
                }
            }
            if(Focus)Disk(U,349,90,Fade(Gold,.25f),Fade(Gold,0),32,1.13f);
        }
        if(Folio::Iron())
        {
            Gradient(48,224,W-96,15,Pigment(0x555152),Ink);
            Rect(48,225,W-96,1,Smoke);
        }
        else
        {
            Gradient(56,221,W-112,20,Brass,Pigment(0x543425));
            Rect(56,222,W-112,2,Honey);
        }
        for(int32 I=0;I<3;++I)
        {
            const auto B=Board.Lever(I);
            Drum(B.CX(),S.Raised(I));
            Weight(I,B.CX());
            Lever(I,B.X,B.W);
        }
        // The scale and the remaining effort share one line. Each division
        // represents a single unit, including overrun past the vermilion pin.
        const int32 Sum=S.Total(),Max=S.Weight[0]+S.Weight[1]+S.Weight[2],Gap=S.Goal-Sum;
        const float Step=(W-316)/Max,Stop=51+S.Goal*Step;
        for(int32 N=0;N<Max;++N)
        {
            const auto Colour=N>=Sum?Folio::Lapis:N>=S.Goal?Rose:Gold;
            Rect(52+Step*N,594,Step-3,12,Colour);
            Rect(52+Step*N,594,Step-3,1,Fade(Light,.29f));
        }
        Line(Stop,583,Stop,616,Light,2);
        Diamond(Stop,583,6,Folio::Wax);
        Diamond(Stop,583,3,Light);
        const auto Caption=Gap>0?T(TEXT("Short by"),Gap==1?TEXT("Falta"):TEXT("Faltam")):
                T(TEXT("Over by"),TEXT("Excesso de"));
        End(FString::Printf(TEXT("%s %d"),Caption,FMath::Abs(Gap)),W-53,600,25,Gap>0?Light:Down,196);
    }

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
        Mid(Solved?T(TEXT("Select a route, then confirm it."),
                TEXT("Selecione uma rota e confirme.")):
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
        const auto Box=Board.Weight(S,I);
        const float Y=Box.Y+35;
        const FTint Rim=Focus?Light:Raised?Gold:Smoke;
        Line(X,256,X,Y-43,Brass,7);
        for(float V=259;V<Y-46;V+=7)Line(X-3,V,X+3,V+3,Gold,2);
        Arc(X,Y-39,9,155,385,Rim,3);
        // The same number travels with its weight. A shorter rope, the
        // lever angle and the caption each distinguish a lifted weight.
        Cut(Box.X,Box.Y,Box.W,Box.H,I==Hover?Light:Rim,Raised?Honey:Steel,Box.Corner);
        Cut(X-39,Y-31,78,66,Raised?Light:Slate,Raised?Honey:Ink,11);
        Arc(X,Y+2,27,0,360,Raised?Brass:Edge,1.5f);
        Mid(FString::FromInt(S.Weight[I]),X,Y+2,36,Raised?Ink:Ivory,50);
        for(float D:{-33.f,33.f})Disk(X+D,Y+2,2.5f,Gold,Brass,8);
        if(Focus&&!Folio::Iron())Diamond(X,465,6,Gold,1.35f);
    }

    void Lever(int32 I,float X,float Span)
    {
        const bool Raised=S.Raised(I),Focus=I==S.Selected;
        const auto B=Board.Lever(I);
        if(Folio::Iron())
        {
            Plate(B.X,B.Y,B.W,B.H,Hover==I?Light:Focus?Folio::Foil:Edge,Focus?Pigment(0x41201f):Slate,
                B.Corner,Focus||Hover==I?1.9f:1.f);
            if(Focus)Rect(B.X+1,B.Y+1,4,B.H-2,Folio::Wax);
        }
        else if(Focus)Cut(B.X,B.Y,B.W,B.H,Light,Honey,B.Corner);
        else Plate(B.X,B.Y,B.W,B.H,Hover==I?Light:Raised?Brass:Edge,Field,B.Corner);
        const float Grip=X+43,Tip=Raised?493.f:539.f;
        Cut(Grip-22,488,44,58,Ink,Field,10);
        Line(Grip-11,517,Grip+9,Tip,Brass,9);
        Line(Grip-11,516,Grip+9,Tip-1,Light,3);
        Disk(Grip-11,517,7,Honey,Brass);
        Disk(Grip+9,Tip,9,Raised?Light:Rose,Raised?Brass:Wood);
        Label(FString::Printf(TEXT("%s %d"),T(TEXT("Lever"),TEXT("Alavanca")),I+1),X+81,501,20,Focus&&!Folio::Iron()?Ink:Mist,Span-96);
        Label(Raised?T(TEXT("Raised"),TEXT("Erguida")):T(TEXT("Lowered"),TEXT("Baixada")),
            X+81,531,24,Focus&&!Folio::Iron()?Ink:Raised?Gold:Ivory,Span-96);
    }

    void Puzzle()
    {
        const float Span=Board.Lever(0).W;
        const auto Start=[&](int32 I){return Board.Lever(I).X;};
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
        const auto B=Board.Route(I);
        const float Span=B.W,X=B.X,CX=B.CX();
        Plate(X,B.Y,Span,B.H,Focus?Gold:Hover==I?Light:Edge,Field,B.Corner,Focus||Hover==I?2.4f:1.2f);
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
        if(Folio::On())Folio::Band(*this,42,640,W-84,Fade(Brass,.8f),.85f);
        else Rule(42,640,W-84,Brass);
        const float Step=Board.Step();
        for(int32 I=0;I<4;++I)
        {
            const auto Action=I==0?T(TEXT("Select"),TEXT("Selecionar")):
                I==1?(Solved?T(TEXT("Confirm"),TEXT("Confirmar")):S.Raised(S.Selected)?
                    T(TEXT("Lower"),TEXT("Baixar")):T(TEXT("Raise"),TEXT("Erguer"))):
                I==2?T(TEXT("Close"),TEXT("Fechar")):T(TEXT("Português"),TEXT("English"));
            const auto Key=I==1?(Pad?TEXT("A"):TEXT("E / Enter")):I==2?(Pad?TEXT("B"):TEXT("Esc")):TEXT("P");
            const float Keys=I==0?64.f:Pad||I==3?33.f:I==1?76.f:43.f;
            const float Words=FMath::Min(Measure(Action,20),Step-Keys-20);
            const float X=Board.KeyX(I)-(I==0?80.f:(Keys+Words+10)*.5f);
            if(I>0)
            {
                const int32 ActionId=Primary+I-1;
                const auto B=Board.Key(ActionId);
                const bool Hot=Hover==ActionId;
                if(Folio::Iron()&&I==1)
                    Plate(B.X,B.Y,B.W,B.H,Hot?Light:Pigment(0xb7574b),Hot?Pigment(0x84261f):Pigment(0x611a16),B.Corner,Hot?2:1);
                else Plate(B.X,B.Y,B.W,B.H,Hot?Light:I==1?Brass:Edge,Hot?Folio::Lapis:Field,B.Corner,Hot?2:1);
            }
            if(I==0)
            {
                for(int32 Side:{-1,1})
                {
                    const auto ActionId=Side<0?Previous:Next;
                    const auto B=Board.Key(ActionId);
                    const float U=B.CX();
                    if(Pad)DPad(*this,Side<0?0:2,U,683,Gold,26);
                    else
                    {
                        Plate(B.X,B.Y,B.W,B.H,Hover==ActionId?Light:Brass,Hover==ActionId?Folio::Lapis:Slate,B.Corner);
                        Line(U-Side*3,676,U+Side*4,683,Gold,2.5f);
                        Line(U+Side*4,683,U-Side*3,690,Gold,2.5f);
                    }
                }
            }
            else
            {
                if(I==1&&!Folio::Iron())Cut(X,667,Keys,32,Light,Honey,5);
                else Plate(X,667,Keys,32,Brass,Slate,5);
                Mid(Key,X+Keys*.5f,683,18,I==1&&!Folio::Iron()?Ink:Gold,Keys-6);
            }
            Label(Action,X+Keys+10,683,20,Ivory,Words);
        }
    }
};

void Draw(AHUD& Hud,UCanvas& Canvas,const DaphneWinch::FState& State,bool Portuguese,bool Pad,int32 Hover)
{
    if(!GEngine||!GEngine->GetMediumFont()||!GWhiteTexture||Canvas.SizeX<2||Canvas.SizeY<2)return;
    const FBoard Board(Canvas.SizeX,Canvas.SizeY,CornerScale);
    const float W=Board.W;
    FPanel Page(Hud,Canvas,State,Portuguese,Pad,Board,Hover);
    if(Folio::Iron())Page.IronHeading();
    else if(Folio::On())Page.Frontispiece();
    else Page.Heading();
    if(Page.Solved)
    {
        if(Folio::Iron()){Page.IronGate(0);Page.IronGate(1);}
        else if(Folio::On()){Page.Portal(0);Page.Portal(1);}
        else {Page.Path(0);Page.Path(1);}
        const auto Key=Pad?TEXT("A"):TEXT("E");
        Page.Mid(Portuguese?FString::Printf(TEXT("Ao chegar ao ponto indicado, aperte %s para lutar."),Key):
            FString::Printf(TEXT("At the landmark, press %s to start the fight."),Key),W*.5f,606,22,Mist,W-100);
    }
    else if(Folio::On())Page.Portico();
    else Page.Puzzle();
    Page.Controls();
    Page.Flush();
}
}
