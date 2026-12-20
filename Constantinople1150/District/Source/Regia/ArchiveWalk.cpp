#include "ArchiveWalk.h"
#include "ChapterMap.h"
#include "ChapterRun.h"
#include "DistrictMode.h"
#include "StoryGuide.h"
#include "ValleyHomes.h"
#include "YardJournal.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "InputKeyEventArgs.h"

namespace ArchiveWalk
{
// The displayed warnings are fixtures. Only ChapterState::Verify exercises
// the save reader. Never create a backup or modify a user's profile here.
void Rehearse(ADistrictMode& Mode,AVisitor&,APlayerController& PC)
{
    const int32 F=Mode.FilmFrame;
    if(F<0)return;
    auto& Notes=Mode.FilmNotes;
    auto* G=Mode.Yard.Get();
    if(!Mode.bFilm||Mode.FilmShot!="TestArchive"||Mode.FilmLength!=Frames||!Mode.Chapter||
        !Mode.Chapter->Preview||!Mode.Journal||!Mode.Journal->File.IsEmpty()||
        !Mode.Chapter->State.File.IsEmpty()||Mode.SessionOutfit||Mode.Arrival||
        (G&&(G->SaveEnabled||G->Playback||!G->ChapterCombat)))
    {
        if(!Notes.Contains(TEXT("FAILED archive setup")))
            Notes+=TEXT("FAILED archive setup requires the isolated campaign preview\n");
        return;
    }
    auto& C=*Mode.Chapter;
    auto& S=C.State;
    auto& J=*Mode.Journal;
    const bool Street=!C.Active&&!G&&!Mode.bMap&&!J.Open;
    const bool Free=Street&&!C.Book.Open;
    const bool PT=Mode.bPortuguese;
    auto Check=[&](bool Pass,const TCHAR* Label)
    {
        Notes+=FString::Printf(TEXT("%s archive frame=%d %s\n"),Pass?TEXT("PASS"):TEXT("FAILED"),F,Label);
        if(!Pass)Notes+=FString::Printf(TEXT("step=%d stage=%d book=%d focus=%d names=%d track=%d active=%d ")
            TEXT("under=%d outside=%d map=%d tag=%d greeting=%d failed=%d hp=%.1f\n"),
            S.Step,J.Stage,int32(C.Book.Open),C.Book.Focus,S.Rescued,int32(S.TracksSide),int32(C.Active),
            int32(C.Under),int32(C.Outside),int32(Mode.bMap),C.NearTag,int32(C.CanGreet),int32(C.Failed),
            G?G->Fighters[0].HP:0.f);
    };
    auto Page=[&](int32 Id){return Street&&C.Book.Open&&!C.Book.Pad&&C.Book.Focus==Id;};
    auto NoRoute=[&]()
    {
        if(!G||!C.Active||C.HasTarget||C.OptionalTarget||C.TargetTag!=INDEX_NONE)return false;
        FVector To;
        int32 Tag=INDEX_NONE;
        return !ChapterMap::Target(C,G->Fighters[0].Feet-C.Centre,To,Tag)&&Tag==INDEX_NONE&&
            StoryGuide::Resolve(Mode).Title.IsEmpty();
    };

    TArray<FKey,TInlineAllocator<4>> Held;
    auto Press=[&](int32 At,FKey K){if(F==At)Held.AddUnique(K);};
    // Replace only inactive, memory-only checkpoints, always on the street.
    if(F==0)
    {
        if(!Free||S.Step!=0||J.Stage!=0){Check(false,TEXT("fresh start"));return;}
        Notes+=TEXT("Archive fixtures v1   warning flags, bakery verdict, epilogue and wounded defender\n");
        J.Writable=false;
    }
    Press(8,EKeys::Tab);
    if(F==24)Check(Page(2)&&!J.Writable&&!S.Writable&&!S.Recovered&&S.Step==0,
        TEXT("campaign-saving-unavailable"));
    Press(30,EKeys::Tab);
    if(F==36&&Free)
    {
        J.Writable=true;J.Stage=6;J.Path=1;
        J.Witness="Anna";J.Meeting="Leontios";J.Method="drill";
        J.Compose(PT);
        S.Init(FString(),J);
        S.Recovered=true;S.Writable=false;
        Notes+=TEXT("fixture frame=36 recovered chapter, matching verdict, temporary progress\n");
    }
    Press(44,EKeys::Tab);
    if(F==60)Check(Page(0)&&J.Writable&&S.Recovered&&!S.Writable&&S.Step==1&&S.Path==J.Path,
        TEXT("campaign-backup-restored"));
    Press(66,EKeys::Tab);
    if(F==72&&Free)S.Init(FString(),J);
    Press(80,EKeys::Tab);Press(86,EKeys::Up);
    if(F==108)Check(Page(2)&&J.Stage==6&&J.Reward()=="balance"&&S.Path==1&&S.Writable&&!S.Recovered,
        TEXT("campaign-prologue-reward"));
    Press(114,EKeys::Tab);
    if(F==120&&Free)
    {
        S.Init(FString(),J);
        S.Step=8;S.Choice=1;
        Notes+=TEXT("fixture frame=120 epilogue with all three names missing\n");
    }
    Press(128,EKeys::Tab);
    if(F==144)Check(Page(0)&&S.Step==8&&S.Choice==1&&S.Rescued==0&&!S.SideDone&&!S.TracksSide,
        TEXT("campaign-no-tracked-quest"));

    // Follow the shrouds using normal movement and the live interaction
    // radius. No name is seeded. Leave once to verify optional tracking.
    Press(150,EKeys::Down);Press(158,EKeys::Enter);
    const bool Crypt=C.Active&&C.SideVisit&&C.Under&&!C.Outside&&!C.Talk&&G&&G->Page=="chapter";
    if(F==168)Check(Crypt&&S.TracksSide&&S.Rescued==0&&C.OptionalTarget&&C.TargetTag==0,
        TEXT("entered the optional crypt"));
    const bool First=F>=164&&F<232;
    const bool Rest=F>=294&&F<552;
    if(Crypt&&!Mode.bMap&&((First&&S.Rescued==0)||(Rest&&!S.SideDone)))
    {
        int32 Id=0;
        while(Id<3&&(S.Rescued&(1<<Id)))++Id;
        if(Id<3)
        {
            if(C.NearTag==Id)
            {
                if(!PC.IsInputKeyDown(EKeys::E))Held.Add(EKeys::E);
            }
            else
            {
                const FVector Gap=C.Centre+ChapterMap::Tags[Id]-G->Fighters[0].Feet;
                if(FMath::Abs(Gap.X)>28.)Held.Add(Gap.X>0.?EKeys::W:EKeys::S);
                if(FMath::Abs(Gap.Y)>28.)Held.Add(Gap.Y>0.?EKeys::D:EKeys::A);
            }
        }
    }
    if(F==228)Check(Crypt&&S.Rescued==1&&!S.SideDone&&S.TracksSide,TEXT("first name recovered by E"));
    Press(236,EKeys::B);Press(252,EKeys::Tab);
    if(F==276)Check(Page(1)&&S.Step==8&&S.Rescued==1&&S.TracksSide&&!S.SideDone,
        TEXT("campaign-return-crypt"));
    Press(288,EKeys::Enter);
    if(F==312)Check(Crypt&&S.Rescued==1&&C.OptionalTarget&&C.TargetTag==1,
        TEXT("return points to a missing name"));
    if(F==420)Check(Crypt&&S.Rescued==3&&C.OptionalTarget&&C.TargetTag==2,
        TEXT("only the final shroud remains"));
    if(F>=570&&F<583&&Crypt&&S.SideDone)Held.Add(EKeys::Left);
    if(F==672)Check(Crypt&&S.Rescued==7&&S.SideDone&&!S.TracksSide&&!Mode.bMap&&NoRoute()&&
        C.NearTag==INDEX_NONE&&C.NoticeTime<=0.f&&C.Prompt.Contains(PT?TEXT("Voltar à cidade"):TEXT("Return to the city")),
        TEXT("crypt-return"));
    Press(684,EKeys::M);
    if(F==708)Check(Crypt&&Mode.bMap&&S.SideDone&&NoRoute(),TEXT("crypt-return-map"));
    Press(716,EKeys::M);Press(728,EKeys::E);
    if(F==740)Check(Free&&S.Rescued==7&&S.SideDone,TEXT("return prompt closes the crypt"));

    Press(744,EKeys::Tab);Press(756,EKeys::Enter);Press(772,EKeys::M);
    const bool Valley=G&&C.Active&&C.Outside&&!C.Under&&C.Homes&&C.Homes->Ready();
    if(F==792)Check(Valley&&Mode.bMap&&S.Step==8&&S.SideDone&&NoRoute(),TEXT("valley-revisit-map"));
    Press(798,EKeys::M);
    // The dyer lives on the right verge. Turn first, then approach her
    // from the lane, with the camera following its ordinary shoulder spring.
    if(Valley&&F>=802&&F<819)Held.Add(EKeys::Right);
    if(Valley&&F>=821&&F<850)Held.Add(EKeys::W);
    if(F==854)
    {
        const bool Greeting=Valley&&!Mode.bMap&&C.CanGreet&&C.Prompt.Contains(TEXT("Theano"));
        Check(Greeting,TEXT("dyer within greeting range"));
        if(Greeting)Held.Add(EKeys::E);
    }
    if(F==864)Check(Valley&&C.CanGreet&&!Mode.bMap&&C.Prompt.Contains(TEXT("Theano"))&&
        C.NoticeTime>0.f&&C.Notice.Contains(TEXT("Theano"))&&C.Notice.Contains(PT?TEXT("irmã"):TEXT("sister")),
        TEXT("valley-resident-reply"));
    Press(882,EKeys::B);

    // Replay a separate pre-battle checkpoint. After the countdown the
    // attendant must land a real hit. Neither failure nor retry is staged.
    if(F==894&&Free)
    {
        S.Init(FString(),J);
        S.Step=2;
        Notes+=TEXT("fixture frame=894 church defence checkpoint\n");
    }
    Press(900,EKeys::Tab);Press(906,EKeys::Enter);
    if(F==918)Check(G&&C.Active&&C.Talk&&!C.Outside&&!C.Under&&S.Step==2,TEXT("nave defence briefing"));
    Press(924,EKeys::Enter);
    if(F==936)
    {
        const bool Ready=G&&C.Fighting&&S.Step==2&&G->Phase=="ready"&&G->Countdown>0.f&&G->Winner<0;
        Check(Ready,TEXT("live church defence countdown"));
        if(Ready)
        {
            auto& Defender=G->Fighters[0];
            Defender.HP=1.f;
            Defender.LastHurt=G->Clock;
            Notes+=TEXT("fixture frame=936 defender begins with one health point\n");
        }
    }
    if(F>936&&F<1130&&G&&C.Fighting&&G->Phase=="fight"&&G->Range>110.f)Held.Add(EKeys::W);
    if(F==1140)Check(G&&C.Failed&&!C.Fighting&&!C.Talk&&S.Step==2&&G->Winner==1&&G->Fighters[0].HP<=0.f&&
        G->Record[1].Landed>0&&G->Profile.Coins==160&&G->Losses==0,TEXT("combat-chapter-retry"));
    Press(1148,EKeys::Enter);
    if(F==1164)Check(G&&C.Fighting&&!C.Failed&&C.Kills==0&&G->Winner<0&&G->Phase=="ready"&&
        G->Fighters[0].HP==G->Fighters[0].Stats.HP&&G->Record[1].Landed==0&&G->Profile.Coins==160,
        TEXT("retry restores health and restarts defence"));
    Press(1170,EKeys::B);
    if(F==1188)Check(Free&&S.Step==2&&J.Stage==6&&!PC.bShowMouseCursor,TEXT("returned to the street"));
    if(F==Frames-2&&!Notes.Contains(TEXT("FAILED")))Notes+=TEXT("PASS archive controls\n");

    for(const FKey& K:{EKeys::Tab,EKeys::Enter,EKeys::Up,EKeys::Down,EKeys::Right,EKeys::Left,
        EKeys::W,EKeys::A,EKeys::S,EKeys::D,EKeys::E,EKeys::M,EKeys::B})
    {
        const bool Down=Held.Contains(K);
        if(PC.IsInputKeyDown(K)!=Down)
            PC.InputKey(FInputKeyEventArgs::CreateSimulated(K,Down?IE_Pressed:IE_Released,Down?1.f:0.f));
    }
}
}
