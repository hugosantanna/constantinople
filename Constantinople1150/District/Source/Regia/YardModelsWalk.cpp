#include "YardModelsUI.h"
#include "YardModelsView.h"
#include "YardArms.h"
#include "YardShowcase.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"

void FYardModels::Record(FYard& Live,APlayerController& PC,int32 Step,FString& Notes)
{
    namespace UI=RegiaModelUI;
    constexpr int32 Span=12;
    constexpr int32 Shots=40;
    constexpr int32 FirstControl=Shots*Span;
    const auto Check=[&](bool Valid,const TCHAR* TestName)
    {
        Notes+=FString::Printf(TEXT("%s %d %s\n"),Valid?TEXT("PASS"):TEXT("FAILED"),Step,TestName);
    };
    const auto Safe=[&]()
    {
        return Live.Playback&&!Live.SaveEnabled&&Live.ProfileFile.IsEmpty()&&Test.TestOnly&&
            !Test.SaveEnabled&&Test.ProfileFile.IsEmpty()&&Live.Profile.Build==Initial.Build&&
            Live.Profile.Gear.FindRef("weapon")==Initial.Gear.FindRef("weapon")&&
            Live.Profile.Coins==Initial.Coins&&Live.Wins==0&&Live.Losses==0;
    };
    if(Step==-120)Test.Portuguese=Live.Portuguese;
    if(Step==-100)
    {
        bool Good=true;
        int32 Hits=0;
        for(const auto& Size:{FIntPoint(960,1080),FIntPoint(1024,768),FIntPoint(1600,900),
            FIntPoint(2560,1080),FIntPoint(1280,720),FIntPoint(900,1050)})
        {
            for(const auto Page:{EPanel::None,EPanel::Actors,EPanel::Weapons,EPanel::Motions,EPanel::Help,EPanel::Quit})
            {
                Open(Page);
                for(int32 I=0;I<FMath::Max(1,Count());I+=8)
                {
                    Row=I;
                    const UI::FLayout Layout(Size.X,Size.Y,*this);
                    for(int32 K=0;K<UI::EndRows;++K)
                    {
                        const auto& B=Layout.Box(K);
                        if(B.W<=0||B.H<=0)continue;
                        Good&=B.X>=0&&B.Y>=0&&B.X+B.W<=Layout.W&&B.Y+B.H<=Layout.H;
                        for(float U:{.01f,.5f,.99f})for(float V:{.01f,.5f,.99f})
                        {
                            ++Hits;
                            Good&=Layout.Pick((B.X+B.W*U)*Layout.Unit,(B.Y+B.H*V)*Layout.Unit)==K;
                        }
                    }
                }
            }
        }
        Open(EPanel::None);
        Check(Good,TEXT("model layout and hit targets"));
        Notes+=FString::Printf(TEXT("model target probes %d\n"),Hits);
    }
    // Pose every cooked subject once during pre-roll, then check the
    // actor and body actually rendered on the previous game tick.
    if(Step==-99)
    {
        const bool Invalid=!OpenPose(TEXT("absent/idle@001"))&&!OpenPose(TEXT("warden/sword/heavy@999999"))&&
            !OpenPose(TEXT("warden/axe/heavy@12x"))&&!OpenPose(TEXT("lion/heavy@-1"))&&
            !OpenPose(TEXT("warden/bow/cleave@020"))&&!OpenPose(TEXT("warden/sword/no-take@003"))&&
            !OpenPose(TEXT("warden/no-gear/idle@003"))&&!OpenPose(TEXT("lion/axe/heavy@106"));
        Check(Invalid,TEXT("reject unavailable model addresses"));
        const bool BadView=!OpenPose(TEXT("warden/sword/heavy@000:"))&&!OpenPose(TEXT("warden/sword/heavy@000:head"))&&
            !OpenPose(TEXT("warden/sword/heavy@000:head-up"))&&!OpenPose(TEXT("warden/sword/heavy@:head-front"))&&
            !OpenPose(TEXT("lion/heavy@000:off-front"))&&!OpenPose(TEXT("lion/heavy@000:hands-front"));
        Check(BadView,TEXT("reject unavailable views"));
        bool Views=true;
        for(int32 F=0;F<RegiaModelView::FocusCount;++F)for(int32 A=0;A<RegiaModelView::Count;++A)
        {
            const FString Name=FString::Printf(TEXT("warden/sword/heavy@000:%s-%s"),
                RegiaModelView::Targets[F],RegiaModelView::Angles[A].Id);
            Views&=OpenPose(Name)&&Focus==F&&RegiaModelView::Current(*this)==A&&Code().Replace(TEXT("  #"),TEXT("@"))==Name;
            Select(1);
            Views&=Focus==F&&RegiaModelView::Current(*this)==A;
            RegiaModelView::Turn(*this,1);RegiaModelView::Turn(*this,-1);
            Views&=RegiaModelView::Current(*this)==A;
            Orbit+=1.f;
            Views&=!Code().Contains(TEXT(":"));
        }
        Views&=OpenPose(TEXT("warden/sword/heavy@000"))&&!Code().Contains(TEXT(":"));
        Check(Views,TEXT("named views reopen and follow the cast"));
        ResetView();
        Select(0);
    }
    if(Step>=-97&&Step<0)
    {
        const int32 Index=Step+97;
        if(Index>0&&Subjects.IsValidIndex(Index-1))
        {
            const auto& Candidate=Subjects[Index-1];
            const bool Match=Ready&&Subject==Index-1&&Rendered==Candidate.Id&&Posed==0&&Parts>0&&Safe()&&
                (!Neighbour()||Mesh.StartsWith(TEXT("P_")))&&(!Person()||Held()==Samples[Frame].Body.Weapon());
            Notes+=FString::Printf(TEXT("%s model catalog=%d id=%s rig=%s parts=%d\n"),
                Match?TEXT("PASS"):TEXT("FAILED"),Index,*Candidate.Id.ToString(),*Mesh,Parts);
        }
        if(Index<96&&Subjects.IsValidIndex(Index)){Select(Index);Seek(0);}
        if(Index==96)Check(Subjects.Num()<=Index,TEXT("all subjects posed in pre-roll"));
    }
    if(Step<0)
    {
        Playing=false;
        Tick(Live,PC,0.f);
        return;
    }
    if(Step<FirstControl)
    {
        const int32 Index=Step/Span,BeatIndex=Step%Span;
        const bool Fitting=Index>=27&&Index<38;
        const auto WeaponView=[&]()
        {
            Focus=1;
            // A blade seen end-on hides its length. Let the string and
            // both hands read in profile, with a higher view of the bolt.
            Orbit=Held()=="crossbow"?52.f:Held()=="bow"||Held()=="longbow"?67.f:96.f;
            Pitch=Held()=="crossbow"?22.f:8.f;
            Cut=true;
        };
        if(BeatIndex==0)
        {
            static const FName CombatMotions[]={
                "cleave","chain","heavy","light","storm","guard","heavy",
                "heavy","guard","heavy","flame","heavy","flame","heavy","heavy",
                "storm","heavy","rise","move","hit"
            };
            Playing=false;
            if(Index<UE_ARRAY_COUNT(CombatMotions))Select(Index,CombatMotions[Index]);
            else if(Index<24)
            {
                constexpr int32 Boss[]={13,7,8,8};
                static const FName Sequence[]={"toll","hook","rush","double"};
                Select(Boss[Index-20],Sequence[Index-20]);
            }
            else if(Index<27)
            {
                const int32 Residents=Subjects.Num()-20;
                if(!Residents)Check(false,TEXT("missing cooked neighbours"));
                else
                {
                    static const FName Names[]={"city-cloth","city-clerk","city-spinner"};
                    static const FName Track[]={"talk","walk","idle"};
                    const int32 Chosen=Subjects.IndexOfByPredicate([&](const FSubject& S){return S.Id==Names[Index-24];});
                    Select(Chosen!=INDEX_NONE?Chosen:20+(Index-24)%Residents,Track[Index-24]);
                }
            }
            else if(Index<38)
            {
                Select(0,"heavy");
                Refit(Index-27);
                Focus=3;
                Check(Weapons.Num()==11&&Held()==FYardCollection::Items()[Index-27],TEXT("real weapon fitting"));
            }
            else if(Index==38)Select(1,"roll");
            else Select(14,"awaken");
            if(Fitting)Orbit=34.f;
            else if(Index==38)Orbit=86.f;
            if(Index==0)Check(Subjects.Num()>=20&&Safe(),TEXT("combat cast and read-only review profile"));
        }
        const int32 At=Contacts.IsEmpty()?Last()/3:Contacts.Last();
        if(BeatIndex==0)Seek(FMath::Max(0,At-22));
        if(Fitting&&Held()=="longsword"&&BeatIndex==1)
        {
            const int32 Before=Frame;
            Choose(Live,PC,UI::Detail);
            Check(Focus==RegiaModelView::BothHands&&Frame==Before,TEXT("both hands at the same sample"));
        }
        if(BeatIndex==4)
        {
            Check(CheckFrame(false),Focus==RegiaModelView::BothHands?TEXT("both hands in frame"):
                Fitting?TEXT("off hand in frame"):TEXT("windup in frame"));
            if(Fitting)WeaponView();
            Seek(At);
        }
        if(BeatIndex==8)
        {
            Probe=Detail;
            const auto& S=Samples[Frame];
            Check(CheckFrame(false),Fitting?TEXT("whole weapon in frame"):TEXT("model in frame"));
            bool Correct=Ready&&Posed==Frame&&Rendered==Actor().Id&&Safe();
            if(Neighbour())Correct&=Parts>0&&Mesh.StartsWith(TEXT("P_"));
            if(Person())Correct&=Held()==S.Body.Weapon()&&S.Body.Build==Actor().Rig;
            if(Fitting&&Held()=="longsword"&&Live.Arms)Live.Arms->CheckLongsword(Side,Notes);
            if(Actor().Role==ERole::Awake)Correct&=S.Body.AwakenedAt>=0&&S.Body.HP<=S.Body.Stats.HP*.5f;
            if(Actor().Role==ERole::Dead)Correct&=S.Body.ChapterSkin==Actor().Id;
            if(BossSequence())Correct&=Contacts.Num()>=(Motion()=="rush"?1:2);
            if(Motion()=="roll")Correct&=Samples.ContainsByPredicate([](const FSample& V){
                return V.Body.Action.Kind=="dodge"&&V.Step.Beat==FDelveStride::Evade;});
            if(Motion()=="cleave"||Motion()=="chain")Correct&=!Contacts.IsEmpty();
            if(Motion()=="move")Correct&=S.Body.Speed>1.f;
            if(Motion()=="hit")Correct&=S.Body.LastHurt>0;
            if(Motion()=="guard")Correct&=S.Body.Guarding;
            if(Motion()=="awaken")Correct&=S.Body.AwakenedAt>=0;
            if(Test.Spells.Contains(Motion()))Correct&=Samples.ContainsByPredicate([&](const FSample& V){
                return V.Body.Action.Kind=="cast"&&V.Body.Action.Spell==Motion();});
            Notes+=FString::Printf(TEXT("%s model shot=%d %s rig=%s parts=%d action=%s contacts=%d tip=%s\n"),
                Correct?TEXT("PASS"):TEXT("FAILED"),Step-1,*Code(),*Mesh,Parts,*S.Body.Action.Kind.ToString(),
                Contacts.Num(),*Detail.ToString());
            const auto Saved=Code();
            const auto ViewOrbit=Orbit,ViewPitch=Pitch,ViewZoom=Zoom;
            const auto Target=Focus;
            Check(OpenPose(Saved.Replace(TEXT("  #"),TEXT("@")))&&!Playing&&Code()==Saved,
                TEXT("reopen exact model address"));
            Orbit=ViewOrbit;Pitch=ViewPitch;Zoom=ViewZoom;Focus=Target;
            if(Fitting){Select(6,"idle");Seek(0);}
            else Seek(At-1);
        }
        if(BeatIndex==9)
        {
            if(Fitting)
            {
                // Force an intervening pose on the other side of the rig
                // before rebuilding the same fitting by a different seek.
                Check(Ready&&Rendered=="leon",TEXT("intervening trainer"));
                Select(0,"heavy");Refit(Index-27);
                WeaponView();
                Seek((Contacts.IsEmpty()?Last()/3:Contacts.Last())-1);
            }
            else Seek(At);
        }
        if(BeatIndex==10&&Fitting)Seek(At);
        if(BeatIndex==11)
        {
            Check(Ready&&Posed==At&&Detail.Equals(Probe,.015),TEXT("repeatable model socket"));
            Check(CheckFrame(true),TEXT("repeatable framing"));
        }
        Tick(Live,PC,0.f);
        return;
    }

    // This leg goes through the normal controller and the same timeline
    // pointer path. No test ever moves or clicks the desktop cursor.
    const auto Tap=[&](int32 At,FKey Key)
    {
        if(Step==At||Step==At+1)
            PC.InputKey(FInputKeyEventArgs::CreateSimulated(Key,Step==At?IE_Pressed:IE_Released,Step==At?1.f:0.f));
    };
    if(Step==480)
    {
        Check(OpenPose(TEXT("wayfarer/run@000"))&&Neighbour()&&Motion()=="run"&&
            !OpenPose(TEXT("wayfarer/talk@000"))&&OpenPose(TEXT("wayfarer/idle@000:head-front")),
            TEXT("playable street costume and tracks"));
        Speed=2;
        Live.UsingPad=false;
        Notes+=FString::Printf(TEXT("native model subjects=%d\n"),Subjects.Num());
    }
    Tap(483,EKeys::Period);Tap(485,EKeys::C);Tap(489,EKeys::Comma);Tap(491,EKeys::C);
    if(Step==494)
    {
        Check(Ready&&Rendered=="wayfarer"&&Code()==TEXT("wayfarer/idle  #000:head-right"),
            TEXT("street portrait front through profile"));
        Select(0,"idle");ResetView();Seek(0);
    }
    Tap(495,EKeys::Gamepad_DPad_Right);Tap(501,EKeys::Gamepad_DPad_Down);
    Tap(507,EKeys::SpaceBar);Tap(515,EKeys::SpaceBar);
    Tap(521,EKeys::P);Tap(527,EKeys::P);
    if(Step>=532&&Step<=537)
    {
        int32 X=0,Y=0;
        PC.GetViewportSize(X,Y);
        const UI::FLayout Board(X,Y,*this);
        const auto& B=Board.Box(UI::Timeline);
        WalkPointer=FVector2D(Board.Unit*B.Mid(),Board.Unit*B.Centre());
        Tap(533,EKeys::LeftMouseButton);
    }
    else WalkPointer=FVector2D(-1.,-1.);
    Tap(539,EKeys::F);Tap(544,EKeys::V);Tap(545,EKeys::C);Tap(549,EKeys::F8);Tap(556,EKeys::Right);
    Tap(563,EKeys::Escape);Tap(570,EKeys::Tab);Tap(576,EKeys::Down);Tap(582,EKeys::Enter);
    Tap(588,EKeys::Escape);Tap(594,EKeys::Gamepad_FaceButton_Right);
    Tick(Live,PC,1.f/30.f);
    if(Step==487)Check(Frame==1&&!Playing,TEXT("advance one sample"));
    if(Step==493)Check(Frame==0&&!Playing,TEXT("back one sample"));
    if(Step==499)Check(Subject==1&&Live.UsingPad,TEXT("pad model"));
    if(Step==505)Check(Motion()=="move"&&Live.UsingPad,TEXT("pad motion"));
    if(Step==512)Check(Playing,TEXT("play"));
    if(Step==519)Check(!Playing,TEXT("pause"));
    if(Step==525)Check(Live.Portuguese!=Test.Portuguese,TEXT("local language"));
    if(Step==531)Check(Live.Portuguese==Test.Portuguese,TEXT("restore language"));
    if(Step==537)Check(!Playing&&FMath::Abs(Frame-Last()*.5f)<1.1f,TEXT("scrub to midpoint"));
    if(Step==543)Check(Focus==1,TEXT("grip camera"));
    if(Step==548)Check(Speed==3,TEXT("playback speed"));
    if(Step==549)Check(Focus==1&&Code().EndsWith(TEXT(":grip-front")),TEXT("fixed angle"));
    if(Step==580)ResetView();
    if(Step==554||Step==561)
    {
        const auto* Shelf=Live.Gallery.Get();
        const bool Good=Shelf&&Shelf->Collection.Triangles()>0&&Shelf->Collection.Items().Num()==44&&
            Shelf->Collection.Items().IsValidIndex(Shelf->Index)&&
            Shelf->Collection.Items()[Shelf->Index]==(Step==554?FName("longsword"):FName("mace"));
        Check(Good,TEXT("44 piece gallery"));
    }
    if(Step==568)Check(!Live.Gallery&&Focus==1&&Subject==1&&Motion()=="move"&&!Playing,TEXT("return to the same take"));
    if(Step==574)Check(Panel==EPanel::Actors,TEXT("cast browser"));
    if(Step==586)Check(Panel==EPanel::None&&Subject==2,TEXT("choose scout"));
    if(Step==592)Check(Panel==EPanel::Quit,TEXT("review exit prompt"));
    if(Step==599)Check(Safe()&&Panel==EPanel::None&&Ready&&!Notes.Contains(TEXT("FAILED")),TEXT("model controls"));
}
