#include "ChapterRun.h"
#include "ChapterMap.h"
#include "DistrictMode.h"
#include "StoryGuide.h"
#include "YardJournal.h"
#include "ChapelNave.h"
#include "CryptHall.h"
#include "ValleyHomes.h"
#include "ValleyDead.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "InputKeyEventArgs.h"

// Start immediately before the bakery verdict. TestKnot covers obtaining
// that evidence in the district. Everything from the verdict onward uses
// the normal journal, movement, interactions, damage and encounter rules.
void FChapterRun::Rehearse(ADistrictMode& Mode,APlayerController& PC)
{
    const int32 F=Mode.FilmFrame;
    if(F<0)return;
    auto& Notes=Mode.FilmNotes;
    auto& J=*Mode.Journal;
    const bool Movie=Mode.FilmShot=="TheBell",Valley=Mode.FilmShot=="Valley";
    const bool InspectBook=Mode.FilmShot=="TestChapter";
    const bool PT=Mode.bPortuguese;
    auto Expect=[&](bool OK,const TCHAR* Event)
    {
        Notes+=FString::Printf(TEXT("%s %d %s\n"),OK?TEXT("PASS"):TEXT("FAILED"),F,Event);
    };
    TArray<FKey,TInlineAllocator<10>> Held;
    auto Push=[&](FKey K){Held.AddUnique(K);};
    auto At=[&](int32 Frame,FKey K){if(F==Frame)Push(K);};
    if(F==0)
    {
        Expect(!J.Open&&J.File.IsEmpty()&&State.File.IsEmpty()&&State.Step==0,TEXT("isolated campaign"));
        if(Mode.FilmShot=="TestCampaign")
            Expect(J.Stage==5&&!J.Witness.IsNone()&&!J.Meeting.IsNone()&&J.Method=="drill"&&J.Path==0,
                TEXT("live evidence from the district"));
        else
        {
            J.Stage=5;J.Witness="Anna";J.Meeting="Leontios";J.Method="drill";
            J.Compose(PT);
        }
    }
    if(InspectBook)
    {
        // The locked chapter routes the reader back to the same live journal.
        At(0,EKeys::Tab);
        if(F==3)Expect(Book.Open&&Book.Focus==2&&!J.Open&&State.Step==0,TEXT("prologue tracked before verdict"));
        At(3,EKeys::Right);
        if(F==5)Expect(Book.Open&&Book.Focus==0&&State.Step==0,TEXT("chapter awaits prologue"));
        At(5,EKeys::E);
        if(F==8)Expect(J.Open&&!Book.Open&&J.Stage==5&&!J.Confirm,TEXT("locked chapter opens bakery journal"));
    }
    else At(3,EKeys::J);
    if(PT)At(7,EKeys::Right);
    At(11,EKeys::Enter);
    if(F==15)Expect(J.Confirm&&J.Stage==5,TEXT("consider bakery verdict"));
    At(18,EKeys::Enter);
    if(F==22)Expect(J.Stage==6&&J.Path==(PT?2:1)&&State.Step==1,TEXT("bakery unlocks upper valley"));
    At(24,EKeys::J);
    At(29,EKeys::Tab);
    if(F==34)Expect(Book.Open&&Book.Focus==0,TEXT("main campaign tracked"));
    At(36,EKeys::Gamepad_DPad_Down);
    if(F==40)Expect(Book.Open&&Book.Focus==1,TEXT("optional page is separate"));
    if(InspectBook)
    {
        At(40,EKeys::T);
        At(42,EKeys::Tab);
        if(F==44)
        {
            const auto Goal=StoryGuide::Resolve(Mode);
            Expect(!Book.Open&&!J.Open&&!Active&&State.Step==1&&State.TracksSide&&Goal.Side&&
                !Goal.Spatial&&!Goal.Hint.IsEmpty(),TEXT("optional street objective before travel"));
        }
        At(44,EKeys::Tab);
        if(F==46)Expect(Book.Open&&Book.Focus==1,TEXT("book reopens on tracked names"));
        At(46,EKeys::Gamepad_DPad_Up);

        // Both map edges pause the countdown. Twelve ticks preserve the
        // even-frame flask cadence once combat resumes.
        At(510,EKeys::M);
        if(F==516)Expect(Mode.bMap&&Fighting&&!Under&&State.Step==2&&Nave&&Mode.Yard&&
            Mode.Yard->Phase=="ready"&&Kills==0,TEXT("nave plan during defence countdown"));
        At(521,EKeys::M);
        if(F==526)Expect(!Mode.bMap&&Fighting&&State.Step==2&&Mode.Yard&&
            Mode.Yard->Phase=="ready"&&Kills==0,TEXT("nave defence resumes"));

        // Keep the eight scenes and single return used by the audio audit.
        At(3390,EKeys::Tab);
        if(F==3400)Expect(!Active&&Book.Open&&Book.Focus==0&&State.Step==8&&State.Choice==(PT?2:1),
            TEXT("completed chapter in the campaign book"));
        At(3420,EKeys::Right);
        if(F==3430)Expect(Book.Open&&Book.Focus==1&&State.SideDone&&State.Rescued==7&&!State.TracksSide,
            TEXT("all three names recorded"));
        At(3450,EKeys::Enter);
        if(F==3460)Expect(!Book.Open&&!J.Open&&!Active&&!Mode.Yard,TEXT("completed quest closes to the street"));
    }
    else At(44,EKeys::Gamepad_DPad_Up);
    const int32 Start=Movie?80:49;
    At(Start,EKeys::Enter);
    if(F==Start+5)
        Expect(Active&&Outside&&Mode.Yard&&!Mode.Yard->SaveEnabled&&Homes&&Homes->Ready()&&
            Homes->Doors()>0,TEXT("approach the church with residents"));
    if(Active&&Outside)
    {
        const int32 K=F-Start;
        if(!Movie&&!Valley)
        {
            if(K==7)Push(EKeys::M);
            if(K==12)Expect(Mode.bMap&&HasTarget&&AtGate==false,TEXT("map shows Saint Thekla’s gate"));
            if(K==20)Push(EKeys::Escape);
            if(K==24)Expect(!Mode.bMap&&Outside,TEXT("map closes before leaving the valley"));
        }
        if(K==15)Expect(Homes->Outside()>0&&ValleyHorde->ActiveCount()==0,TEXT("daylight street"));
        if(K==27)Push(EKeys::T);
        if(K>=34&&K<520&&!AtGate)Push(EKeys::W);
        if(K==353)
        {
            Notes+=FString::Printf(TEXT("night doors=%d outside=%d dead=%d detailed=%d\n"),Homes->Doors(),Homes->Outside(),
                ValleyHorde->ActiveCount(),ValleyHorde->DetailedCount());
            Expect(Homes->Shut()&&Homes->Outside()==0&&ValleyHorde->ActiveCount()>=24,
                TEXT("valley closes at dusk and the dead emerge"));
            if(Valley)Push(EKeys::T);
        }
        if(Valley)
        {
            if(K>=389&&K<448)Push(EKeys::Left);
            if(K==777)
            {
                Expect(!Homes->Shut()&&Homes->Outside()>0&&ValleyHorde->ActiveCount()==0,
                    TEXT("dawn reopens the valley"));
                if(!Notes.Contains(TEXT("FAILED")))Notes+=TEXT("PASS valley cycle\n");
            }
        }
        else if(AtGate&&K>=362)Push(EKeys::E);
    }
    if(Active&&!Outside&&Mode.Yard)
    {
        auto& G=*Mode.Yard;
        auto& Hero=G.Fighters[0];
        if(ReplayStep!=State.Step)
        {
            ReplayStep=State.Step;
            Tested|=1<<State.Step;
            if(State.Step==1)Expect(Nave&&Nave->Ready(),TEXT("the nave is present"));
            if(State.Step==3)Expect(Crypt&&Crypt->Ready()&&!Nave,TEXT("the stair reaches the crypt"));
        }
        if(Talk)
        {
            if(State.Step==7&&PT&&Focus!=2)Push(EKeys::Right);
            if(State.Step!=8&&Beat>(Movie?3.18f:.48f))Push(EKeys::Enter);
            if(State.Step==8&&!Movie&&Beat>1.5f)Push(EKeys::Enter);
        }
        else if(Failed)
        {
            if(++Turns==1)Notes+=FString::Printf(TEXT("retry step=%d frame=%d\n"),State.Step,F);
            if(Turns%27==0)Push(EKeys::Enter);
        }
        else if(Fighting)
        {
            // No direct damage, position, resistance or health overrides.
            if(G.Phase=="fight")
            {
                if(G.Range>Hero.Stats.Reach-22.f)Push(EKeys::W);
                if(Hero.Action.Kind=="idle"||Hero.Action.Kind=="move")
                {
                    if(Hero.HP<Hero.Stats.HP*.51f&&Hero.Stock.FindRef("red")>0&&
                        Hero.Cooldowns.FindRef("flask")<=0.f&&F%2==0)Push(EKeys::Four);
                    else if(G.Range<Hero.Stats.Reach+9.f&&Hero.Stamina>=Hero.Stats.Cost)
                        Push(G.Range<138.f&&Hero.Stamina>65.f&&G.Record[0].Landed%3==1?EKeys::C:EKeys::Z);
                }
            }
        }
        else if(!Movie&&State.Step==3&&!State.Rescued&&(MapCheckFrame==INDEX_NONE||F-MapCheckFrame<35))
        {
            if(MapCheckFrame==INDEX_NONE)MapCheckFrame=F;
            const int32 Age=F-MapCheckFrame;
            if(Age==2)Push(EKeys::Gamepad_Special_Left);
            if(Age==6)
            {
                Expect(Mode.bMap&&!State.TracksSide,TEXT("crypt map starts with main objective"));
                Push(EKeys::Gamepad_FaceButton_Left);
            }
            if(Age==12)
            {
                FVector Goal;
                int32 Name=INDEX_NONE;
                Expect(Mode.bMap&&State.TracksSide&&ChapterMap::Target(*this,Hero.Feet-Centre,Goal,Name)&&
                    Name==0&&Goal.Equals(ChapterMap::Tags[0]),TEXT("crypt map tracks the nearest lost name"));
            }
            if(Age==25)Push(EKeys::M);
            if(Age==32)Expect(!Mode.bMap&&HasTarget&&OptionalTarget&&TargetTag==0,
                TEXT("map and live marker agree after closing"));
        }
        else if(State.Step==3||State.Step==5)
        {
            const auto& Spots=ChapterMap::Tags;
            int32 Name=0;
            while(Name<3&&(State.Rescued&(1<<Name)))++Name;
            const bool Search=State.Step==3&&Name<3;
            const auto Target=Search?Spots[Name]:State.Step==3?ChapterMap::Seal:ChapterMap::Bell;
            const auto D=Centre+Target-Hero.Feet;
            if((Search&&NearTag==Name)||(!Search&&AtGoal))
            {
                if(!PC.IsInputKeyDown(EKeys::E))Push(EKeys::E);
            }
            else
            {
                if(D.X>28.)Push(EKeys::W);
                if(D.X< -28.)Push(EKeys::S);
                if(D.Y>28.)Push(EKeys::D);
                if(D.Y< -28.)Push(EKeys::A);
            }
        }
    }
    if(F%90==0)Notes+=FString::Printf(TEXT("bell frame=%d step=%d active=%d word=%d talk=%d kills=%d tags=%d\n"),
        F,State.Step,int32(Active),Focus,int32(Talk),Kills,State.Rescued);
    if(!Valley&&F==Mode.FilmLength-2)
    {
        Expect((Tested&510)==510&&State.Step==8&&State.Choice==(PT?2:1)&&State.Path==(PT?2:1),
            TEXT("finish all eight chapter beats"));
        Expect(State.SideDone&&State.Rescued==7,TEXT("recover all three names"));
        Expect(Movie?(Active&&Talk):(!Active&&!Mode.Yard&&!PC.bShowMouseCursor),TEXT("chapter exit or held epilogue"));
        if(!Notes.Contains(TEXT("FAILED")))Notes+=TEXT("PASS the bell below\n");
    }
    for(const auto K:{EKeys::J,EKeys::Tab,EKeys::Enter,EKeys::Left,EKeys::Right,EKeys::Gamepad_DPad_Down,EKeys::Gamepad_DPad_Up,
        EKeys::W,EKeys::A,EKeys::S,EKeys::D,EKeys::E,EKeys::Z,EKeys::C,EKeys::Four,EKeys::T,EKeys::M,EKeys::Escape,
        EKeys::Gamepad_Special_Left,EKeys::Gamepad_FaceButton_Left})
    {
        const bool Down=Held.Contains(K);
        if(PC.IsInputKeyDown(K)!=Down)
            PC.InputKey(FInputKeyEventArgs::CreateSimulated(K,Down?IE_Pressed:IE_Released,Down?1.f:0.f));
    }
}
