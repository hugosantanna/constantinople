#include "CryptMap.h"
#include "CryptLayout.h"
#include "CryptLoot.h"
#include "CryptChoice.h"
#include "DaphnePanel.h"
#include "DaphneWinch.h"
#include "CryptThreats.h"
#include "DelveGround.h"
#include "DelveHUD.h"
#include "DelveView.h"
#include "DelveWater.h"
#include "YardMenuArt.h"
#include "Folio.h"

namespace CryptMap
{
using namespace RegiaYardUI;

struct FPage final : FPaint
{
    const FDelveView& V;
    const FYardFighter& Hero;
    const bool PT,Narrow,Clear;
    const float W,H;
    const bool Dark=Folio::Iron();
    const FTint Plum=Dark?Pigment(0xd9bdde):PanelTint(0xb58acc,Azure);

    FPage(AHUD& Owner,UCanvas& Canvas,const FDelveView& View,bool Tall,float Width,float Height,float K):
        FPaint(Owner,Canvas,K,(Canvas.SizeX-Width*K)*.5f,(Canvas.SizeY-Height*K)*.5f),
        V(View),Hero(View.Game->Fighters[0]),PT(View.PT),Narrow(Tall),Clear(View.Phase==EDelvePhase::Offer),
        W(Width),H(Height)
    {
        UseGuideType();
        FineLines=true;
    }

    const TCHAR* T(const TCHAR* EN,const TCHAR* BR)const{return PT?BR:EN;}
    const TCHAR* Theme(int32 Id)const
    {
        switch(Id)
        {
            case 0:return T(TEXT("Watchers"),TEXT("Vigias"));
            case 1:return T(TEXT("Veins"),TEXT("Veios"));
            case 2:return T(TEXT("Hearth"),TEXT("Fornalha"));
            default:return T(TEXT("Leathers"),TEXT("Couros"));
        }
    }

    void Heading()
    {
        Rect(-Left/Scale,-Top/Scale,Surface.SizeX/Scale,Surface.SizeY/Scale,Fade(Ink,.61f));
        if(Dark)
        {
            Folio::Stone(*this,15,14,W-30,H-28,.984f);
            if(!Narrow)Rect(485,144,1,564,Fade(Edge,.7f));
        }
        else Plate(15,14,W-30,H-28,Brass,Fade(Ink,.96f),15,1.6f);
        const auto& Room=V.Room;
        Label(FString::Printf(TEXT("%s %d   ·   %s %d/%d"),T(TEXT("Floor"),TEXT("Andar")),Room.Depth,
            T(TEXT("Room"),TEXT("Sala")),Room.Index+1,Room.Count),44,44,20,Gold,295);
        // Only the opening encounter belongs to the chosen palace landmark.
        // Its room theme is independent of the clue on the winch.
        const TCHAR* Title=Theme(Room.Theme);
        if(V.Pack.PalaceSeed&&Room.Depth==1&&Room.Index==0)
        {
            const DaphneWinch::FState Entry(V.Pack.PalaceSeed);
            Title=DaphnePanel::RouteName(Entry.Route(int32(V.Pack.TreasureEntry)),PT);
        }
        Label(Title,42,82,43,Ivory,Dark?(Room.Treasure?246:290):210);
        if(Room.Treasure)DelveHUD::StationSign(*this,3,Dark?311:267,80,43);

        // Progress only. Previous doors aren't stored, so don't draw a
        // particular path through the variants of a completed chamber.
        const float Pitch=134,Start=570-(Room.Count-1)*Pitch*.5f;
        for(int32 I=0;I<Room.Count;++I)
        {
            const bool Here=I==Room.Index,Passed=I<Room.Index,Last=I+1==Room.Count;
            const float X=Start+I*Pitch;
            const FTint Tint=Here?Gold:Passed?Up:Mist;
            if(Dark)
                Rect(X-.5f*Pitch+4,74,Pitch-8,Here?3:2,Here?Gold:Passed?Up:Edge);
            else
            {
                if(I)Line(X-Pitch+23,55,X-23,55,I<=Room.Index?Up:Edge,2);
                Disk(X,55,17,Here?Light:Slate,Here?Honey:Ink);
                Arc(X,55,18,0,360,Tint,Here?2.f:1.3f);
            }
            if(Passed)
            {
                Line(X-8,55,X-2,61,Up,3);
                Line(X-2,61,X+9,49,Up,3);
            }
            else Mid(FString::FromInt(I+1),X,55,21,Dark?Tint:Here?Ink:Ivory,26);
            const auto State=Passed?T(TEXT("Cleared"),TEXT("Concluída")):Here?
                (Last?T(TEXT("Here · Boss"),TEXT("Aqui · Chefe")):T(TEXT("Here"),TEXT("Aqui"))):
                Last?T(TEXT("Boss"),TEXT("Chefe")):T(TEXT("Ahead"),TEXT("Adiante"));
            Mid(State,X,94,18,Tint,Pitch-6);
        }
        if(Dark)Rect(41,121,W-82,1,Fade(Edge,.72f));
        else FlowerRule(41,121,W-82);
    }

    void Vitals()
    {
        const float X=Narrow?400:792,Y=Narrow?160:53,Span=W-44-X;
        const float Fraction=Hero.Stats.HP>0?FMath::Clamp(Hero.HP/Hero.Stats.HP,0.f,1.f):0.f;
        Label(T(TEXT("Health"),TEXT("Vida")),X,Y,21,Ivory,77);
        End(FString::Printf(TEXT("%d / %d"),FMath::CeilToInt(Hero.HP),FMath::CeilToInt(Hero.Stats.HP)),
            X+Span-121,Y,21,Fraction<.3f?Down:Ivory,Span-206);
        Rect(X,Y+24,Span-120,Dark?6:8,Fade(Mist,.23f));
        if(Dark)Gradient(X,Y+24,(Span-120)*Fraction,6,Folio::Wax,Rose,true);
        else Gradient(X,Y+24,(Span-120)*Fraction,8,Rose,Down,true);
        FMark(*this,X+Span-85,Y+13,43).Flask("red");
        Mid(T(TEXT("Flasks"),TEXT("Frascos")),X+Span-33,Y,18,Mist,64);
        Mid(FString::FromInt(V.Flasks),X+Span-33,Y+27,22,V.Flasks?Ivory:Down,64);
    }

    void Arrow(FPoint At,FPoint Facing,float R)
    {
        const FPoint Wing(-Facing.Y,Facing.X);
        const auto Head=[&](float Size,FTint Colour)
        {
            const FPoint Base=At-Facing*Size*.65;
            Tri(Base-Wing*Size*.6,At+Facing*Size,Base+Wing*Size*.6,Colour);
        };
        Head(R+3,Ink);
        Head(R,Ivory);
        Disk(At.X,At.Y,2.5f,Ink,Ink);
    }

    void Column(float X,float Y,float Radius)
    {
        Disk(X,Y,Radius,Dark?Edge:Brass,Ink,18);
        Arc(X,Y,Radius,0,360,Dark?Mist:Gold,1.5f,18);
        if(Radius>7&&!Dark)Arc(X,Y,Radius*.65f,0,360,Brass,1,16);
    }

    void Plan(const FCryptRoom& Room,float CX,float CY,float Height,bool Live)
    {
        // Straight ahead in the hall is up. Keep the stairs on the left
        // and the bell on the right regardless of the combat camera yaw.
        const auto Bounds=DelveGround::Constrain(FVector::ZeroVector,FVector(10000,10000,0),0,Room.Layout);
        const float K=Height/float(2*Bounds.X),Width=float(2*Bounds.Y)*K;
        const auto At=[&](FVector Local){return FPoint(CX+K*Local.Y,CY-K*Local.X);};
        const auto Field=Room.Theme==0?PanelTint(0x496373,Slate):Room.Theme==1?PanelTint(0x385e60,Slate):
            Room.Theme==2?PanelTint(0x724452,Slate):PanelTint(0x695546,Slate);
        const float X=CX-Width*.5f,Y=CY-Height*.5f;
        Rect(X-4,Y-4,Width+8,Height+8,Dark?Edge:Brass);
        Rect(X-3,Y-3,Width+6,Height+6,Ink);
        if(Dark)Gradient(X,Y,Width,Height,Mix(Slate,Edge,.22f),Mix(Ink,Edge,.09f));
        else Gradient(X,Y,Width,Height,Mix(Field,Slate,.46f),Mix(Field,Ink,.68f));
        if(Live&&!Dark)
        {
            for(int32 I=1;I<8;++I)Line(X+Width*I/8,Y,X+Width*I/8,Y+Height,Fade(Mist,.1f));
            for(int32 I=1;I<10;++I)Line(X,Y+Height*I/10,X+Width,Y+Height*I/10,Fade(Mist,.1f));
            Arc(CX,CY,180*K,0,360,Fade(Gold,.3f),2,36);
            Star(CX,CY,68*K,Fade(Gold,.38f));
        }
        for(int32 I:{0,1})
        {
            const float U=CX+K*DelveWater::Lane(I),R=K*DelveWater::Radius;
            const float A=CY-K*DelveWater::To,B=CY-K*DelveWater::From;
            const auto Pool=Mix(Slate,Azure,Dark?.24f:.38f);
            Disk(U,A,R,Pool,Pool);
            Disk(U,B,R,Pool,Pool);
            Rect(U-R,A,2*R,B-A,Pool);
            if(Live)Line(U-R*.55f,A,U-R*.55f,B,Fade(Azure,.65f),1.5f);
        }
        for(const auto& C:CryptLayout::Columns(Room.Layout))
        {
            const auto P=At(C);
            Column(P.X,P.Y,K*CryptLayout::PillarRadius);
        }
        for(int32 Id:{1,3,2})
        {
            const auto P=At(CryptLayout::Station(Id));
            const auto Tint=Id==1?Azure:Id==3?Plum:Gold;
            if(!Live){Diamond(P.X,P.Y,3,Tint);continue;}
            Disk(P.X,P.Y,21,Slate,Ink);
            const bool Near=Clear&&V.Near==Id;
            Arc(P.X,P.Y,21,0,360,Dark&&!Near?Fade(Tint,.63f):Tint,Near?3.f:1.3f);
            DelveHUD::StationSign(*this,Id,P.X,P.Y,35);
        }
        if(!Live)
        {
            Arrow(At(CryptLayout::Arrival()),{0,-1},6);
            return;
        }
        for(const auto& E:V.Enemies)
        {
            if(!E.Body||E.Body->HP<=0)continue;
            const auto P=At(E.Body->Feet-V.Centre);
            Diamond(P.X,P.Y,11,Ink);
            Diamond(P.X,P.Y,8,Down);
            if(E.Boss)Arc(P.X,P.Y,14,0,360,Down,2);
        }
        const auto Facing=Hero.Facing();
        Arrow(At(Hero.Feet-V.Centre),{Facing.Y,-Facing.X},14);
    }

    void Current()
    {
        const float X=43,Span=Narrow?329:435,Y=Narrow?588:Dark?714:724;
        Label(CryptThreats::Title(V.Room,PT),X,152,30,Ivory,Span-113);
        const FString State=Clear?FString(T(TEXT("Cleared"),TEXT("Concluída"))):
            FString::Printf(TEXT("%s  %d"),T(TEXT("Foes"),TEXT("Inimigos")),V.Alive);
        End(State,X+Span,152,20,Clear?Up:Down,104);
        Plan(V.Room,X+Span*.5f,Narrow?374:Dark?433:438,Narrow?369:501,true);

        const float Step=Span*.25f;
        Arrow({X+10,Y},{0,-1},10);
        Diamond(X+Step+5,Y,7,Down);
        Column(X+2*Step+15,Y,7);
        Rect(X+3*Step+9,Y-7,9,15,Azure);
        Label(T(TEXT("You"),TEXT("Você")),X+25,Y,18,Ivory,Step-28);
        Label(T(TEXT("Foe"),TEXT("Inimigo")),X+Step+18,Y,18,Ivory,Step-15);
        Label(T(TEXT("Pillar"),TEXT("Pilar")),X+2*Step+28,Y,18,Ivory,Step-24);
        Label(T(TEXT("Water"),TEXT("Água")),X+3*Step+25,Y,18,Ivory,Step-24);
    }

    void Stairs()
    {
        const float X=Narrow?400:510,Y=Narrow?224:141,Span=W-43-X;
        const auto Destination=V.Pack.PalaceSeed?T(TEXT("Stairs · Workshop"),TEXT("Escada · Oficina")):
            T(TEXT("Stairs · Return home"),TEXT("Escada · Voltar para casa"));
        const FString Goods=V.Pack.Carried.Empty()?FString(T(TEXT("Empty"),TEXT("Vazia"))):CryptLoot::Summary(V.Pack.Carried,PT);
        const int32 Finds=CryptLoot::DropCount(V.Pack);
        FString Action=T(TEXT("Store your finds in the home chest."),TEXT("Guarde os achados no baú de casa."));
        if(Finds)Action=FString::Printf(TEXT("%s  ·  %s"),T(TEXT("Weapons"),TEXT("Armas")),
            Finds<=2?*CryptLoot::WeaponSummary(V.Pack,PT):*FString::FromInt(Finds));
        const auto Failure=T(TEXT("Save failed. Retry at the stairs."),TEXT("Falha ao salvar. Tente de novo na escada."));
        if(V.SaveFailed&&!Dark)Action=Failure;
        if(Dark)
        {
            const bool Near=Clear&&V.Near==1;
            if(Near)Rect(X-9,Y+1,3,41,Azure);
            DelveHUD::StationSign(*this,1,X+18,Y+20,39);
            Label(Destination,X+48,Y+20,27,Azure,Span-(Near?134:52));
            if(Near)End(T(TEXT("Here"),TEXT("Aqui")),X+Span,Y+20,19,Ivory,79);
            Label(T(TEXT("Satchel at risk"),TEXT("Bolsa em risco")),X,Y+63,21,Gold,151);
            if(Narrow)Label(Goods,X,Y+96,21,Ivory,Span);
            else End(Goods,X+Span,Y+63,21,Ivory,Span-162);
            // A failed deposit leaves the weapons and materials in the
            // satchel. Retain the full list while offering the real retry.
            Folio::TextBlock(*this,Action,X,Y+(Narrow?120:83),Span,Narrow?50:28,20,Ivory,0,false);
            const auto Warning=V.SaveFailed?Failure:T(TEXT("If you die or quit, you lose the contents of your satchel."),
                TEXT("Se morrer ou sair, você perde o conteúdo da bolsa."));
            Folio::TextBlock(*this,Warning,X,Y+(Narrow?181:113),Span,Narrow?51:30,19,V.SaveFailed?Down:Mist,0,false);
            return;
        }
        Plate(X,Y,Span,Narrow?238:117,Clear&&V.Near==1?Light:Edge,Ink,11);
        DelveHUD::StationSign(*this,1,X+33,Y+34,45);
        Label(Destination,X+64,Y+32,27,Azure,Span-82);
        Paragraph(Action,X+(Narrow?19:64),Y+(Narrow?75:62),Span-(Narrow?38:82),20,V.SaveFailed?Down:Ivory,2);
        const float Row=Y+(Narrow?130:93);
        Label(T(TEXT("Satchel at risk"),TEXT("Bolsa em risco")),X+19,Row,19,Gold,143);
        if(Narrow)
        {
            Rule(X+13,Y+109,Span-26);
            Label(Goods,X+19,Row+34,21,Ivory,Span-38);
            Label(T(TEXT("If you fall or quit, you lose these finds."),TEXT("Se morrer ou sair, você perde os achados.")),
                X+19,Row+77,19,Down,Span-38);
        }
        else End(Goods,X+Span-20,Row,21,Ivory,Span-192);
    }

    void Branch(const FCryptChoice& Choice,float X,float Y,float Span)
    {
        const auto& Room=Choice.Room;
        const bool Coffer=Room.Treasure;
        const int32 Id=Coffer?3:2;
        const float CX=X+Span*.5f;
        const auto Tint=Coffer?Plum:Gold;
        const bool Near=Clear&&V.Near==Id;
        Plate(X,Y,Span,338,Near?Light:Tint,Ink,12,Near?2.8f:1.2f);
        DelveHUD::StationSign(*this,Id,CX-57,Y+30,40);
        Mid(Coffer?T(TEXT("Coffer"),TEXT("Cofre")):T(TEXT("Bell"),TEXT("Sino")),CX+18,Y+30,28,Tint,103);
        Plan(Room,CX,Y+122,126,false);
        Mid(CryptThreats::Title(Room,PT),CX,Y+214,28,Ivory,Span-22);
        if(Coffer)Mid(T(TEXT("Tougher foes · No healing"),TEXT("Luta difícil · Sem cura")),CX,Y+247,20,Down,Span-18);
        else if(!Clear)Mid(T(TEXT("Heal up to 15%"),TEXT("Cura até 15% da vida")),CX,Y+247,20,Up,Span-18);
        else Mid(FCryptChoice::Rest(Hero.HP,Hero.Stats.HP,PT),CX,Y+247,20,Up,Span-18);
        Rule(X+10,Y+268,Span-20,Edge);
        if(Choice.Weapon!=INDEX_NONE)
            Mid(TEXT("+ ")+CryptLoot::Label(Choice.Weapon,PT),CX,Y+287,19,Light,Span-20);
        else Mid(Coffer?T(TEXT("Extra loot on victory"),TEXT("Saque extra ao vencer")):
            T(TEXT("Loot on victory"),TEXT("Saque ao vencer")),CX,Y+287,18,Tint,Span-20);
        Mid(CryptLoot::Summary(Choice.Reward,PT),CX,Y+314,20,Ivory,Span-20);
    }

    // Forecasts are read-only. A player enters a route from the floor,
    // so only a nearby station receives emphasis. Use one shared column for
    // both forecasts to keep room geometry, risk and rewards aligned.
    void Forecast(const FCryptChoice& Choice,float X,float Y,float Span)
    {
        const auto& Room=Choice.Room;
        const bool Coffer=Room.Treasure;
        const int32 Id=Coffer?3:2;
        const auto Tone=Coffer?Plum:Gold;
        const bool Near=Clear&&V.Near==Id;
        Rect(X,Y,Span,1,Fade(Edge,.68f));
        if(Near)
        {
            Gradient(X,Y+1,Span,171,Fade(Tone,.12f),Fade(Tone,0),true);
            Rect(X,Y+1,3,171,Tone);
        }
        Plan(Room,X+61,Y+(Near?75:87),114,false);
        if(Near)Mid(T(TEXT("Here"),TEXT("Aqui")),X+61,Y+153,18,Tone,108);
        const float U=X+135,Width=Span-135;
        DelveHUD::StationSign(*this,Id,U+16,Y+33,34);
        Label(Coffer?T(TEXT("Coffer"),TEXT("Cofre")):T(TEXT("Bell"),TEXT("Sino")),
            U+43,Y+33,26,Tone,106);
        End(CryptThreats::Title(Room,PT),X+Span,Y+33,27,Ivory,Width-166);
        if(Coffer)Label(T(TEXT("Tougher foes · No healing"),TEXT("Inimigos mais fortes · Sem cura")),U,Y+69,21,Down,Width);
        else if(!Clear)Label(T(TEXT("Heal up to 15%"),TEXT("Cura até 15% da vida")),U,Y+69,21,Up,Width);
        else Label(FCryptChoice::Rest(Hero.HP,Hero.Stats.HP,PT),U,Y+69,21,Up,Width);
        const auto Earn=Coffer?T(TEXT("Extra loot on victory"),TEXT("Saque extra ao vencer")):
            T(TEXT("Loot on victory"),TEXT("Saque ao vencer"));
        const FString Reward=Choice.Weapon==INDEX_NONE?FString(Earn):
            FString(Earn)+TEXT("   +   ")+CryptLoot::Label(Choice.Weapon,PT);
        Label(Reward,U,Y+110,19,Mist,Width);
        Label(CryptLoot::Summary(Choice.Reward,PT),U,Y+141,21,Ivory,Width);
    }

    void Routes()
    {
        const bool Deeper=V.Room.Boss;
        const auto Bell=FCryptChoice::Preview(V.Pack,V.Room,Clear,false);
        const auto Coffer=FCryptChoice::Preview(V.Pack,V.Room,Clear,true);
        const auto& Next=Bell.Room;
        const float X=Narrow?43:510,Y=Narrow?666:326,Span=(W-43-X-17)*.5f,Centre=X+Span+8.5f;
        const auto Location=Deeper?FString::Printf(TEXT("%s %d  ·  %s  ·  %s"),T(TEXT("Floor"),TEXT("Andar")),
            Next.Depth,Theme(Next.Theme),T(TEXT("+1 flask on either route"),TEXT("+1 frasco nas duas rotas"))):
            FString::Printf(TEXT("%s %d/%d  ·  %s"),T(TEXT("Room"),TEXT("Sala")),Next.Index+1,Next.Count,
                Next.Boss?T(TEXT("Boss"),TEXT("Chefe")):T(TEXT("Next fight"),TEXT("Próxima luta")));
        if(Dark)
        {
            const float TopY=Narrow?617:287,Width=W-43-X;
            Label(Location,X,TopY+18,23,Gold,Width);
            Forecast(Coffer,X,TopY+47,Width);
            Forecast(Bell,X,TopY+225,Width);
            Label(T(TEXT("Both routes rejoin after the fight."),TEXT("As rotas se reencontram após a luta.")),
                X,TopY+417,19,Mist,Width);
            return;
        }
        Mid(Location,Centre,Y-43,23,Gold,Span*2);
        // Two versions of the same step. Both lead to the next decision.
        for(int32 Side:{-1,1})
        {
            const float EndX=Centre+Side*(Span+17)*.5f;
            for(float EdgeY:{Y,Y+338})
            {
                const float Join=EdgeY+(EdgeY==Y?-15:15);
                Line(EndX,EdgeY,EndX,Join,Brass,2);
                Line(EndX,Join,Centre,Join,Brass,2);
                if(Side==1)Diamond(Centre,Join,5,Gold);
            }
        }
        Branch(Coffer,X,Y,Span);
        Branch(Bell,X+Span+17,Y,Span);
        Mid(T(TEXT("Both routes rejoin after the fight."),TEXT("As rotas se reencontram após a luta.")),
            Centre,Y+378,20,Mist,Span*2);
    }

    void Footer()
    {
        const auto Instruction=Clear?
            (V.Pad?T(TEXT("Stand on a mark and press Y."),TEXT("Fique na marca e aperte Y.")):
                T(TEXT("Stand on a mark and press F."),TEXT("Fique na marca e aperte F."))):
            T(TEXT("Defeat every foe to open the doors."),TEXT("Vença todos os inimigos para abrir as portas."));
        const float Y=H-51;
        Rule(41,Y-32,W-82,Brass);
        Label(T(TEXT("Paused"),TEXT("Pausa")),43,Y,22,Gold,93);
        if(Narrow)
        {
            Paragraph(Instruction,411,506,W-464,22,Ivory,3);
            Label(Clear?T(TEXT("Doors open"),TEXT("Portas abertas")):T(TEXT("Doors closed"),TEXT("Portas fechadas")),
                411,576,20,Clear?Up:Gold,W-452);
        }
        else Label(Instruction,148,Y,20,Ivory,489);
        End(T(TEXT("P   Português"),TEXT("P   English")),W-270,Y,19,Mist,164);
        if(V.Pad)DPad(*this,3,W-199,Y,Gold,27);
        End(V.Pad?T(TEXT(" / B    Close map"),TEXT(" / B    Fechar mapa")):
            T(TEXT("Tab / Esc    Close map"),TEXT("Tab / Esc    Fechar mapa")),W-46,Y,19,Ivory,V.Pad?133:205);
    }
};

void Draw(AHUD& Hud,UCanvas& Canvas,const FDelveView& View)
{
    if(!View.Expedition||!View.Game||!GEngine||!GEngine->GetMediumFont()||!GWhiteTexture||
        Canvas.SizeX<2||Canvas.SizeY<2)return;
    // Fit both arrangements so a square window keeps the larger type.
    constexpr float WideW=1190,WideH=820,TallW=830,TallH=1150;
    const float Wide=FMath::Min(Canvas.SizeX/WideW,Canvas.SizeY/WideH);
    const float Tall=FMath::Min(Canvas.SizeX/TallW,Canvas.SizeY/TallH);
    const bool Narrow=Tall>Wide;
    FPage Page(Hud,Canvas,View,Narrow,Narrow?TallW:WideW,Narrow?TallH:WideH,FMath::Max(Tall,Wide));
    Page.Heading();
    Page.Vitals();
    Page.Current();
    Page.Stairs();
    Page.Routes();
    Page.Footer();
    Page.Flush();
}
}
