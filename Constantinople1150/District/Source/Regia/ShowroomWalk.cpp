#include "ShowroomWalk.h"
#include "DistrictMode.h"
#include "Yard.h"
#include "YardArms.h"
#include "YardHunt.h"
#include "YardMenu.h"
#include "InterfaceStyle.h"

// The previous paint supplies logical hit rectangles at the current aspect.
// Playback never moves the desktop pointer or reads a player's save.
struct FShowroomProbe
{
    static void Visit(ADistrictMode& Mode)
    {
        const int32 F=Mode.FilmFrame;
        auto& Notes=Mode.FilmNotes;
        if(F<0||Notes.Contains(TEXT("FAILED")))return;
        auto* Game=Mode.Yard.Get();
        if(!Mode.bFilm||Mode.FilmShot!="TestShowroom"||Mode.FilmLength!=ShowroomWalk::Frames||
            Mode.SessionOutfit||!Game||!Game->Playback||Game->SaveEnabled||Game->Cinematic||
            Game->ReturnRequested||!Game->Menu||Game->Profile.Build!="warden")
        {
            Notes+=TEXT("FAILED showroom requires a fresh unsaved Warden playback with HUD\n");
            return;
        }
        auto& G=*Game;
        auto& M=*G.Menu;
        auto Check=[&](bool Pass,const TCHAR* What)
        {
            Notes+=FString::Printf(TEXT("%s showroom frame=%d %s\n"),Pass?TEXT("PASS"):TEXT("FAILED"),F,What);
            return Pass;
        };
        using FTarget=FYardMenu::FTarget;
        if(G.Page=="menu")
        {
            M.Keyboard=false;
            M.PointerX=M.PointerY=-1.f;
        }
        auto Point=[&](FTarget T,bool Click=false)
        {
            const auto* Hit=M.Hits.FindByPredicate([&](const FYardMenu::FHit& H){return H.Target==T;});
            if(G.Page=="menu"&&Hit)
            {
                M.PointerX=Hit->X+Hit->W*.5f;
                M.PointerY=Hit->Y+Hit->H*.5f;
                const auto Top=M.Hover();
                if(Top==T)
                {
                    if(Click)M.Activate(G,Top);
                    return;
                }
            }
            Notes+=FString::Printf(TEXT("FAILED showroom frame=%d missing or covered %s %s %d\n"),
                F,*T.Op.ToString(),*T.Id.ToString(),T.Index);
        };

        if(F>=12&&F<36)Point({"pick","axe"});
        if(F==24)
        {
            auto Trial=G.Profile;
            Check(M.Tab=="gear"&&M.Hover().Id=="axe"&&M.Selected=="sword"&&
                G.Profile.Gear.FindRef("weapon")=="sword"&&G.Trial(Trial,"equip","axe")&&
                G.Attributes(Trial).Damage!=G.Attributes(G.Profile).Damage,TEXT("inventory-hover"));
        }
        if(F>=40&&F<56)Point({"leave",NAME_None},F==40);
        if(F==48)Check(M.Confirm.Op=="leave"&&G.Page=="menu",TEXT("inventory-leave-confirm"));
        if(F==56)Point({"pick","sword"},true);
        if(F==60)Check(M.Confirm.Op.IsNone()&&G.Page=="menu",TEXT("cancel exit by selecting the sword"));

        if(F==64)Point({"inspect",NAME_None},true);
        // Supply a small orbit and zoom, then exercise the actual reset control.
        if(F>=68&&F<80)
        {
            const float U=(F-67)/12.f;
            G.PreviewYaw=-8.f*U;
            G.PreviewZoom=1.f+.06f*U;
        }
        if(F>=84&&F<=100)Point({"view",NAME_None},F==100);
        if(F==96)Check(M.Hover().Op=="view"&&M.FocusedPiece()&&G.PreviewYaw<0.f&&G.PreviewZoom>1.f,
            TEXT("inventory-view-reset"));
        if(F==120)Check(!M.Inspecting&&M.CloseBlend<.002f&&G.PreviewYaw==0.f&&G.PreviewZoom==1.f&&
            M.Selected=="sword",TEXT("full view retains the sword"));
        if(F>=122&&F<=138)Point({"tab","train",2},F==138);
        if(F==132)Check(M.Tab=="gear"&&M.Hover()==FTarget{"tab","train",2},TEXT("inventory-class-shortcut"));

        if(F==144)
        {
            if(!Check(G.Tab=="train"&&M.Selected==G.Profile.Build&&G.Seals.IsEmpty()&&!G.Crossed,
                TEXT("class shortcut opens active class with no trophies")))return;
            // One story and one guardian. The real award route is covered by YardHuntTest.
            G.Seals.AddUnique("ferryman");
            G.Seals.AddUnique("keeper");
        }
        if(F==145&&RegiaInterface::WardrobeActive())Point({"classes",NAME_None},true);
        if(F==148)Point({"mode","hunt"},true);
        if(F==176||F==188)Point({"cycle",NAME_None,-1},true);
        if(F==168||F==216)
        {
            const FName Who=F==168?"ferryman":"keeper";
            const auto* Q=YardHunt::Find(Who);
            Check(G.HuntPreview()&&!G.Crossing()&&G.Profile.Quarry==Who&&G.Seals.Contains(Who)&&
                G.Seals.Num()==2&&YardHunt::Stories(G.Seals)==1&&Q&&!Q->Clue(G.Portuguese).IsEmpty()&&
                G.Arms&&G.Arms->CreatureParts()>12,F==168?TEXT("bestiary-clue"):TEXT("combat-earned-seal"));
        }
        if(F==224)Point({"relay",NAME_None,1},true);
        if(F==228)Check(G.Crossing()&&G.ContestLength()==2,TEXT("both guardians selected"));
        if(F==236)Point({"fight",NAME_None},true);
        if(F==324)
        {
            if(!Check(G.Page=="arena"&&G.Phase=="fight"&&G.Round==1&&G.Crossing()&&
                G.Fighters[1].Creature=="keeper",TEXT("first guardian after the countdown")))return;
            // Only the defeated guardian is staged. Scoring, banners and the
            // next opponent all come from the regular battle simulation.
            G.Fighters[1].HP=0.f;
            G.CheckRound();
        }
        if(G.Page=="arena")G.Advance(1.f/30.f,false);
        if(F==348||F==396)
        {
            const bool First=F==348;
            Check(G.Page=="arena"&&G.Crossing()&&G.Score[0]==1&&G.Score[1]==0&&G.Countdown>0.f&&
                (First?(G.Round==1&&G.Phase=="finish"&&G.Winner==0&&G.Fighters[1].Creature=="keeper"):
                    (G.Round==2&&G.Phase=="ready"&&G.Fighters[1].Creature=="lion"))&&
                !G.Crossed&&G.Seals.Num()==2&&G.WonCoins==0,
                First?TEXT("combat-crossing-change"):TEXT("second guardian keeps the first win"));
        }
        if(F==ShowroomWalk::Frames-1)Notes+=TEXT("PASS showroom controls\n");
    }
};

void ShowroomWalk::Rehearse(ADistrictMode& Mode)
{
    FShowroomProbe::Visit(Mode);
}
