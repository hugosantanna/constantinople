#include "DelveMarks.h"
#include "DelveHUD.h"
#include "Delve.h"
#include "YardMenuPaint.h"

namespace DelveMarks
{
using namespace RegiaYardUI;

struct FSlot
{
    float X,Y,HalfW,HalfH;
    const FDelvePulse* Event=nullptr; // null for a stationary bar
    bool EnemyBar=false;
    bool Body=false;
    bool Edge=false;
    bool GuardReserve=false;
    float At(float Age,float Ceiling)const
    {
        return Event?FMath::Max(Ceiling+HalfH,Y-Age*(104.f-24.f*Age)):Y;
    }
};

struct FLanes
{
    FHistory& History;
    const float W,H,Ceiling,Floor;
    TArray<FSlot,TInlineAllocator<32>> Taken;

    FLanes(const FDelveView& State,float Width,float Height,bool Narrow,FHistory& Previous):
        History(Previous),W(Width),H(Height),
        // The result panel flanks the fight. Leave the last blows in
        // their lanes under the panel as the top bars disappear.
        Ceiling((State.Phase==EDelvePhase::Won||State.Phase==EDelvePhase::Fallen?28.f:
            State.Compact&&!State.Expedition&&!State.Boss&&State.Phase==EDelvePhase::Fight&&State.Notice.IsEmpty()?28.f:
            State.Compact?(Narrow?149.f:94.f):Narrow?208.f:118.f)+
            (State.Expedition&&State.Pack.FoundMask&&
                (State.Phase==EDelvePhase::Fight||State.Phase==EDelvePhase::Offer)?DelveHUD::WeaponRow:0.f)+
            (State.Expedition&&State.Phase==EDelvePhase::Offer?
                DelveHUD::NoticeStep*(int32(State.Pack.LastWeapon!=INDEX_NONE)+int32(State.SaveFailed)):0.f)+
            (State.Notice.IsEmpty()?0.f:DelveHUD::NoticeStep)+
            ((State.Expedition||State.Notice.IsEmpty())&&State.Enemies.ContainsByPredicate(
                [](const FDelveEnemy& E){return E.Threat=="echo";})?44.f:0.f)),
        Floor(H-(State.Expedition&&State.Phase==EDelvePhase::Offer?DelveHUD::RouteHeight(Narrow)+22.f:
            State.Compact&&State.Phase==EDelvePhase::Fight?(RegiaInterface::IronActive()?108.f:98.f):Narrow?210.f:146.f))
    {
        if(State.Clock<History.Clock||State.Pulses.IsEmpty())History.Lanes.Reset();
        History.Clock=State.Clock;
        History.Lanes.RemoveAll([&](const auto& Mark){return State.Clock-Mark.Born>=1.f;});
    }

    // Check only the remaining rise. A moving bar may now occupy the
    // place a number was born after the number has cleared it completely.
    bool Free(const FSlot& Slot,bool Birth,bool IgnoreBody=false)const
    {
        const float Age=Slot.Event?History.Clock-Slot.Event->Time:0.f;
        for(const auto& Other:Taken)
        {
            if(IgnoreBody&&Other.Body)continue;
            if(!Slot.Event&&Other.GuardReserve)continue;
            // At birth, leave room for this bar to acquire focus or
            // extend an attack warning. Do not spread the bars themselves.
            const bool Warn=Birth&&Other.EnemyBar;
            // The alert, break and frozen markers sit to the right.
            // The left edge only has room for the focus brackets.
            const float Full=Warn?FMath::Max(Other.HalfW,64.f):Other.HalfW;
            const float Half=Other.EnemyBar&&Slot.X<Other.X?FMath::Min(46.f,Full):Full;
            const float ThisHalf=Slot.EnemyBar&&Other.X<Slot.X?FMath::Min(46.f,Slot.HalfW):Slot.HalfW;
            if(FMath::Abs(Slot.X-Other.X)>=ThisHalf+Half)continue;
            const float Last=Other.Event?History.Clock-Other.Event->Time:0.f;
            // Once placed the mark need only steer around the current
            // silhouette. A distant obstruction may never approach it.
            const float Span=FMath::Min(1.f-FMath::Max(Age,Last),Birth||Other.Event||!Slot.Event?1.f:.065f);
            if(Span<=0.f)continue;
            const float Gap=Slot.HalfH+(Warn?FMath::Max(14.f,Other.HalfH):Other.HalfH);
            const float Start=Slot.At(Age,Ceiling)-Other.At(Last,Ceiling);
            const float End=Slot.At(Age+Span,Ceiling)-Other.At(Last+Span,Ceiling);
            if((Start<Gap||End<Gap)&&(Start>-Gap||End>-Gap))return false;
        }
        return true;
    }

    FHistory::FLane* Previous(const FDelvePulse& E)
    {
        return History.Lanes.FindByPredicate([&](const auto& Mark)
            {return Mark.Serial==E.Serial&&Mark.Born==E.Time;});
    }

    bool Place(FSlot& Slot)
    {
        const auto* E=Slot.Event;
        const auto Saved=E?Previous(*E):nullptr;
        const float FromX=Slot.X,FromY=Slot.Y;
        // The camera can move a body an entire screen in half a second
        // when it picks up the next group. Follow small pans exactly but
        // never let a downward whip overwhelm the rise of a running mark.
        const float Dt=Saved?FMath::Clamp(History.Clock-Saved->Last,0.f,.075f):0.f;
        const float X=Saved?Saved->X+FMath::Clamp(FromX-Saved->AnchorX,-245.f*Dt,245.f*Dt):FromX;
        const float Y=Saved?Saved->Y+FMath::Clamp(FromY-Saved->AnchorY,-180.f*Dt,54.f*Dt):FromY;
        const float Hand=E&&(E->Target==0||(E->Serial&1))?-1.f:1.f;
        float Best=TNumericLimits<float>::Max();
        FSlot Choice=Slot;
        // Keep a chosen lane even after its neighbour vanishes. If an
        // approaching icon would cross it, try small adjustments first.
        auto Offset=[Saved](int32 Index,float Pitch)
        {
            const int32 Steps=(Index+1)/2;
            const float Gap=Saved&&Steps<=16?Steps*4.f:(Steps-(Saved?16:0))*Pitch+(Saved?64.f:0.f);
            return Index%2?-Gap:Gap;
        };
        const int32 Count=Saved?53:E?21:13;
        for(int32 I=0;I<Count;++I)
        {
            const float Row=Offset(I,E?28.f:Slot.HalfH*2.f);
            Slot.Y=FMath::Clamp(Y+Row,Ceiling+Slot.HalfH,Floor-Slot.HalfH);
            const float Cost=FMath::Square(Slot.Y-Y)*(Slot.Y>Y?1.6f:1.f);
            if(Cost>=Best)continue;
            for(int32 J=0;J<(E?Count:1);++J)
            {
                Slot.X=FMath::Clamp(X-Offset(J,30.f)*Hand,Slot.HalfW+6.f,W-Slot.HalfW-6.f);
                const float Score=Cost+FMath::Square(Slot.X-X);
                if(Score+.1f>=Best||!Free(Slot,E&&!Saved))continue;
                Choice=Slot;
                Best=Score;
                break;
            }
            if(Best==0.f)break;
        }
        if(Best==TNumericLimits<float>::Max())return false;
        // A running character can cross the projected point of contact.
        // Ease around their silhouette, preserving hard clearance around
        // health bars, attack prompts, other numbers and panel edges.
        if(Saved&&Best>0.f)
        {
            const float Limit=FMath::Clamp(224.f*(History.Clock-Saved->Last),1.f,14.f);
            const FVector2f Delta(Choice.X-X,Choice.Y-Y);
            if(Delta.SizeSquared()>Limit*Limit)
            {
                const FVector2f Step=Delta.GetSafeNormal()*Limit;
                FSlot Near=Choice;
                Near.X=FMath::Clamp(X+Step.X,Near.HalfW+6.f,W-Near.HalfW-6.f);
                Near.Y=FMath::Clamp(Y+Step.Y,Ceiling+Near.HalfH,Floor-Near.HalfH);
                if(Free(Near,false,true))Choice=Near;
            }
        }
        Slot=Choice;
        Taken.Add(Slot);
        if(E)
        {
            FHistory::FLane Lane{E->Serial,E->Time,Slot.X,Slot.Y,History.Clock,FromX,FromY,Slot.Edge};
            if(Saved)*Saved=Lane;
            else History.Lanes.Add(Lane);
        }
        return true;
    }
};

struct FWorldMarks final : FPaint,FLanes
{
    const FDelveView& View;
    const FTint Blood=Pigment(0xd74636),Hurt=Pigment(0xff9e8c),Mint=Pigment(0x88f4ba);
    const FTint Dark=Pigment(0x060b10),Flare=Pigment(0xffcb55);
    float LastPlayerCrit=-1.f;

    FWorldMarks(AHUD& Owner,UCanvas& Canvas,const FDelveView& State,float K,bool Narrow,FHistory& Previous):
        FPaint(Owner,Canvas,K,0,0),FLanes(State,Canvas.SizeX/K,Canvas.SizeY/K,Narrow,Previous),View(State)
    {
        UseGuideType();
        FineLines=true;
    }

    bool Project(const FVector& World,float& X,float& Y)const
    {
        const FVector P=Surface.Project(World,true);
        X=float(P.X)/Scale;
        Y=float(P.Y)/Scale;
        return P.Z>0.&&X>=0&&X<W&&Y>=0&&Y<H;
    }

    float Loss(int32 Id)const
    {
        float Value=0.f;
        for(const auto& E:View.Pulses)
        {
            const float Age=View.Clock-E.Time;
            if(E.Target!=Id||Age<0.f||Age>.52f)continue;
            if(E.Kind=="hit"||E.Kind=="crit"||E.Kind=="guard")
                Value+=FMath::Max(0.f,E.Amount)*(1.f-FMath::SmoothStep(.1f,.52f,Age));
        }
        return Value;
    }

    // An archer can be above the visible playfield at close zoom. Keep the
    // camera steady. Show a bearing at the HUD edge while a hidden arrow
    // would intercept the resident, even if the archer dies after release.
    void Bearing(FVector World,FVector From,FVector Direction,float Range,float Radius,float Progress,bool Flying)
    {
        if(!View.Game)return;
        const auto& G=*View.Game;
        const FVector Feet=G.Fighters[0].Feet;
        if(!FDelve::Incoming(View.Centre,From,Direction,Range,Radius,Feet,View.Room.Layout))return;
        const FVector P=Surface.Project(World,true);
        const double X=P.X/Scale,Y=P.Y/Scale;
        if(P.Z>0&&X>=0&&X<W&&Y>=FMath::Max(0.f,Ceiling-(Flying?0.f:38.f))&&
            Y<FMath::Min(H,Floor+(Flying?0.f:34.f)))return;
        const FVector Local=G.View.UnrotateVector(World-G.Eye);
        const FVector2D Dir=FVector2D(Local.Y,-Local.Z).GetSafeNormal();
        if(Dir.IsNearlyZero())return;
        const double HalfW=W*.5-25.,HalfH=(Dir.Y<0?H*.5-Ceiling:Floor-H*.5)-23.;
        if(HalfW<=0||HalfH<=0)return;
        const double T=FMath::Min(HalfW/FMath::Max(FMath::Abs(Dir.X),1.e-5),
            HalfH/FMath::Max(FMath::Abs(Dir.Y),1.e-5));
        FSlot Slot{float(W*.5+T*Dir.X),float(H*.5+T*Dir.Y),22.f,22.f};
        if(!Place(Slot))return;
        const FTint Tone=Mix(Pigment(0xff6843),Light,FMath::SmoothStep(.55f,1.f,Progress));
        const FVector2D C(Slot.X,Slot.Y),R(-Dir.Y,Dir.X);
        const FVector2D Tip=C+Dir*18.;
        for(double S:{-1.,1.})
        {
            const auto Tail=C+Dir*5.+R*(12.*S);
            Line(Tail.X,Tail.Y,Tip.X,Tip.Y,Dark,6.f);
            Line(Tail.X,Tail.Y,Tip.X,Tip.Y,Tone,3.f);
        }
        Diamond(Slot.X,Slot.Y,11.f,Dark,1.06f);
        Diamond(Slot.X,Slot.Y,9.f,Tone,1.06f);
        Rect(Slot.X-1.15f,Slot.Y-5.f,2.3f,6.4f,Dark);
        Diamond(Slot.X,Slot.Y+4.2f,1.6f,Dark);
        if(!Flying)
        {
            const FVector2D Rear=C-Dir*14.;
            const FVector2D A=Rear-R*11.,B=Rear+R*11.,Now=A+(B-A)*Progress;
            Line(A.X,A.Y,B.X,B.Y,Dark,4.f);
            Line(A.X,A.Y,Now.X,Now.Y,Tone,2.f);
        }
    }

    void Shield(float X,float Y)
    {
        const auto& Cue=View.Parry;
        const auto& Hitter=View.Game->Fighters[0];
        const float Return=Hitter.CounterTime;
        const auto Step=Cue.Reply(Hitter);
        const bool Reply=Step!=FDelveParry::EReply::None;
        const bool Lower=Step==FDelveParry::EReply::Lower;
        const bool Flip=X>W-166.f;
        const float U=FMath::Clamp(X+(Flip?-72.f:72.f),32.f,W-32.f);
        const float V=FMath::Clamp(Y+20.f,Ceiling+25.f,Floor-25.f);
        // Give the guard signal a permanent place by the shoulder.
        // A warning can begin while several hits are still rising.
        const bool Waiting=Cue.Source<=0&&!Reply&&!View.CanRecover;
        // Only long-lived damage marks must plan for an incoming guard.
        // Until the cue appears, bars can stay close to the moving head.
        Taken.Add(FSlot{U,V,30.f,26.f,nullptr,false,Waiting,false,Waiting});
        if(Waiting)return;
        if(View.CanRecover)
        {
            const FTint Tone=View.RollQueued?Mint:Flare;
            Plate(U-29,V-16,58,32,Fade(Tone,.95f),Fade(Dark,.94f),7,1.5f);
            Mid(View.Pad?TEXT("A"):View.PT?TEXT("Espaço"):TEXT("Space"),U,V-1,
                View.Pad?21.f:16.f,Tone,52.f);
            const float Beat=FMath::Clamp(Hitter.Action.Progress,0.f,1.f);
            Rect(U-22,V+10,44*(1.f-Beat),2,Tone);
            return;
        }
        // The waiting mark closes without showing a key. The key only
        // appears during a valid parry. A raised shield needs no second tap.
        const bool Now=Cue.Open();
        const FTint Tone=Now||Reply?Mint:Flare;
        const float Progress=Reply?FMath::Clamp(Return/FDelveParry::Counter,0.f,1.f):
            Now?1.f:FMath::Clamp((FDelveParry::Lead-Cue.Arrival)/
            (FDelveParry::Lead-Cue.Window),0.f,1.f);
        if(Lower)
        {
            const float Centre=U+(Flip?-46.f:46.f);
            Taken.Add(FSlot{Centre,V,40.f,19.f});
            Cut(Centre-40.f,V-14.f,80.f,28.f,Fade(Dark,.96f),Fade(Dark,.82f),6.f);
            Mid(View.PT?TEXT("Solte"):TEXT("Release"),Centre+(Flip?-5.f:5.f),V,17,Mint,58.f);
        }
        Disk(U,V,21.f,Dark,Fade(Dark,.84f));
        Arc(U,V,18.f,-90,-90+360*Progress,Tone,2.2f);
        // Keep the reward in the same place as the Q prompt and remove
        // it on the first frame of the reply. The Keeper's tell keeps
        // the message strip even when a parry interrupts a strike.
        if(Reply)
        {
            if(Lower)Mid(View.Pad?TEXT("LT"):TEXT("Q"),U,V,18,Mint,27.f);
            else Mid(View.Pad?TEXT("RT"):View.PT?TEXT("Esq."):TEXT("LMB"),U,V,16,Mint,31.f);
            return;
        }
        if(Now&&!Cue.Raised)
        {
            Disk(U,V,15.f,Light,Mint);
            Mid(View.Pad?TEXT("LT"):TEXT("Q"),U,V,18,Dark,25.f);
            return;
        }
        for(float Sign:{-1.f,1.f})
        {
            Line(U,V-9.f,U+9.f*Sign,V-6.f,Tone,2.f);
            Line(U+9.f*Sign,V-6.f,U+7.f*Sign,V+4.f,Tone,2.f);
            Line(U+7.f*Sign,V+4.f,U,V+10.f,Tone,2.f);
        }
        if(Cue.Raised)Diamond(U,V,4.f,Tone,1.35f);
    }
    void Bar(const FDelveEnemy& Enemy)
    {
        const auto* Body=Enemy.Body;
        if(!Body||Body->HP<=0.f)return;
        const bool Focus=Enemy.Id==View.Focus;
        const bool Danger=!Enemy.Threat.IsNone();
        const bool Shatter=Focus&&Enemy.Primed;
        const bool Stagger=Body->Action.Kind=="stagger"&&!Danger&&Enemy.Frozen<=0;
        const bool Kindle=Focus&&Enemy.Lit&&!Danger&&!Stagger;
        const bool Link=Kindle||Shatter;
        if(Enemy.Boss&&!Focus&&!Danger)return; // boss life is in the main HUD
        float X,Y;
        if(!Project(Body->Feet+FVector(0.,0.,Enemy.Height),X,Y))return;
        if(Y<Ceiling-38.f||Y>Floor+34.f)return;
        const float Half=Enemy.Boss?12.f:Focus?36.f:27.f;
        FSlot Slot{X,Y-13.f,Half+(Link?52.f:(Danger||Stagger)&&!Enemy.Boss?28.f:10.f),
            Danger||Stagger||Link?14.f:Focus?10.f:7.f,nullptr,!Enemy.Boss};
        if(!Place(Slot))return;
        const float U=Slot.X,V=Slot.Y;
        const float Warning=FMath::Clamp(Enemy.Warning,0.f,1.f);
        const FTint DangerColor=Mix(Pigment(0xff6843),Light,FMath::SmoothStep(.55f,1.f,Warning));
        if(Y>V+19.f&&Y<Floor)
        {
            Line(U,V+4.f,X,Y-3.f,Fade(Dark,.8f),2.4f);
            Line(U,V+4.f,X,Y-3.f,Fade(Focus?Light:Ivory,.55f),1.f);
        }
        if(!Enemy.Boss)
        {
            const float Cap=FMath::Max(Body->Stats.HP,1.f);
            const float Span=2.f*Half,L=U-Half;
            const float HP=Span*FMath::Clamp(Body->HP/Cap,0.f,1.f);
            const float LossW=FMath::Min(Span-HP,Span*Loss(Enemy.Id)/Cap);
            const float R=Focus?3.f:2.2f;
            Cut(L-2.5f,V-R-2.5f,Span+5.f,2*R+5.f,Dark,Dark,2.5f);
            Rect(L,V-R,Span,2*R,Pigment(0x41242a));
            Rect(L+HP,V-R,LossW,2*R,Gold);
            Gradient(L,V-R,HP,2*R,Focus?Hurt:Rose,Blood);
            Rect(L+HP-1.f,V-R,1.f,2*R,Light);
            if(Danger)
            {
                // Both ends meet at contact. A separate exclamation survives
                // at every zoom and while this same foe is targeted.
                for(float S:{-1.f,1.f})
                    Rect(S<0?L:U+Half*(1.f-Warning),V+R+1.f,Half*Warning,2.f,DangerColor);
            }
            else if(Enemy.Frozen>0)
            {
                Rect(L,V+R+1.f,Span*FMath::Clamp(Enemy.Frozen/.9f,0.f,1.f),2.6f,Pigment(0x83edff));
            }
            else if(const float Burn=Body->Effects.FindRef("burn");Burn>0)
            {
                Rect(L,V+R+1.f,Span*FMath::Clamp(Burn/4.01f,0.f,1.f),2.f,Pigment(0xff8e32));
            }
        }
        if(Focus)
        {
            for(float S:{-1.f,1.f})
            {
                const float A=U+S*(Half+7.f);
                for(float T:{-1.f,1.f})
                {
                    Line(A,V,A-S*5.f,V+T*6.f,Dark,4.4f);
                    Line(A,V,A-S*5.f,V+T*6.f,Light,2.1f);
                }
            }
        }
        if(Link)
        {
            // Allow enough time for a new heavy to reach contact.
            // Keep the warning and stagger glyphs clear on burning foes.
            const float A=U+Half+31.f;
            const FTint Tone=Pigment(Kindle?0xffab61:0x8eeeff);
            Plate(A-18.f,V-10.f,36.f,20.f,Tone,Pigment(Kindle?0x391708:0x0a273a),4.f);
            Mid(View.Pad?TEXT("RB"):View.PT?TEXT("Dir."):TEXT("RMB"),A,V,14.5f,Ivory,31.f);
        }
        if(Stagger&&!Enemy.Boss)
        {
            // Three little sparks settle as the creature recovers its footing.
            const float A=U+Half+16.f;
            const float T=FMath::Clamp(Body->Action.Progress,0.f,1.f);
            Disk(A,V,11.f,Dark,Fade(Dark,.48f));
            for(int32 I=0;I<3;++I)
            {
                const float Angle=I*(2.f*PI/3.f)+T*3.8f;
                Diamond(A+6.f*FMath::Cos(Angle),V+5.f*FMath::Sin(Angle),2.3f,Flare,1.23f);
            }
        }
        if(Danger)
        {
            const float A=Enemy.Boss?U:U+Half+15.f;
            const float R=8.f+2.f*Warning;
            Diamond(A,V,R+1.7f,Dark,1.12f);
            Diamond(A,V,R,DangerColor,1.12f);
            Rect(A-1.15f,V-5.f,2.3f,6.4f,Dark);
            Diamond(A,V+4.2f,1.6f,Dark);
        }
    }

    void Pulse(const FDelvePulse& E)
    {
        const float Age=View.Clock-E.Time;
        if(Age<0.f||Age>=1.f)return;
        const bool Crit=E.Kind=="crit",Heal=E.Kind=="heal",Guard=E.Kind=="guard";
        const bool Hero=E.Target==0;
        // Damage remains legible, but the old status no longer applies.
        if(Hero&&(E.Kind=="stagger"||E.Kind=="break")&&View.Pulses.ContainsByPredicate([&](const auto& P)
            {return P.Serial>E.Serial&&P.Kind=="dodge"&&P.Type=="recover";}))return;
        const bool Impact=Crit||E.Kind=="hit";
        if((Impact||Heal)&&(View.Numbers==0||(View.Numbers==1&&!Hero&&!Crit)))return;
        const bool LossTaken=Hero&&(Impact||Guard)&&E.Amount>0.f;
        FString Text;
        FTint Color=Ivory;
        if(Guard)
        {
            Text=View.PT?TEXT("Guarda"):TEXT("Guard");
            Color=Azure;
        }
        else if(E.Kind=="evade")
        {
            Text=View.PT?TEXT("Esquiva"):TEXT("Dodge");
            Color=Hero?Azure:Mist;
        }
        else if(E.Kind=="parry")
        {
            Text=View.PT?TEXT("Aparou"):TEXT("Parry");
            Color=Hero?Mint:Hurt;
        }
        else if(E.Kind=="break")
        {
            Text=View.PT?TEXT("Guarda rompida"):TEXT("Guard broken");
            Color=Hero?Hurt:Flare;
        }
        else if(E.Kind=="stagger")
        {
            if(!Hero&&!View.Enemies.ContainsByPredicate([&](const FDelveEnemy& F)
                {return F.Id==E.Target&&F.Boss;}))return;
            Text=View.PT?TEXT("Desequilíbrio"):TEXT("Staggered");
            Color=Hero?Hurt:Flare;
        }
        else if(Impact||Heal)
        {
            if(E.Amount<=0.f)return;
            if(Heal)Color=Mint;
            else if(Hero)Color=Hurt;
            else if(Crit)Color=Flare;
            else if(E.Type=="frost")Color=Pigment(0xacedef);
            else if(E.Type=="shock")Color=Pigment(0xdcc5ff);
            else if(E.Type=="fire")Color=Pigment(0xffc08b);
        }
        else return; // never label an unopposed roll or double-count a killing blow

        const auto Screen=Surface.Project(E.At,true);
        if(Screen.Z<=0.)return;
        const float X=float(Screen.X)/Scale,Y=float(Screen.Y)/Scale;
        const auto* Existing=Previous(E);
        const bool Beyond=Existing?Existing->Edge:X<0||X>W||Y<Ceiling-28.f||Y>Floor+46.f;
        // Missiles and conducted shocks can hit beyond the camera. Keep a
        // small directional number inside the free strip at the screen edge.
        if(Beyond&&(!Impact||Hero))return;
        if(View.Numbers&&(Heal||Impact||Guard)&&E.Amount>0.f)
        {
            if(Guard)Text+=TEXT(" ");
            if(Heal)Text+=TEXT("+");
            else if(Hero)Text+=TEXT("-");
            Text+=E.Amount<.5f?FString(TEXT("<1")):FString::FromInt(FMath::RoundToInt(E.Amount));
        }

        const bool Word=!Impact&&!Heal;
        // The first critical owns the flourish. Subsequent victims of the
        // same sweep keep a gold value without a second pair of flares.
        const bool Primary=Crit&&(Hero||LastPlayerCrit!=E.Time);
        if(Crit&&!Hero)LastPlayerCrit=E.Time;
        const float Peak=Beyond?22.f:Primary?41.f:Crit?33.f:Word?24.f:28.f;
        const float Wide=FMath::Min(176.f,Measure(Text,Peak));
        FSlot Slot{X,Y-10.f,Wide*.5f+(Primary?17.f:10.f),Primary?28.f:Crit?21.f:Word?16.f:17.f,&E};
        if(LossTaken&&!Beyond)
        {
            // The shield cue uses the other shoulder. Put health loss
            // beside the resident instead of over the incoming blade.
            Slot.X+=(X>W-166.f?1.f:-1.f)*(43.f+Slot.HalfW);
            Slot.Y=Y+15.f;
        }
        if(Beyond)
        {
            Slot.Edge=true;
            Slot.X=FMath::Clamp(X,Slot.HalfW+13.f,W-Slot.HalfW-13.f);
            Slot.Y=FMath::Clamp(Y,Ceiling+Slot.HalfH+6.f,Floor-Slot.HalfH-6.f);
        }
        if(!Place(Slot))return;

        const float A=E.Kind=="parry"?1.f-FMath::SmoothStep(.18f,.36f,Age):
            1.f-FMath::SmoothStep((Crit||Word)?.68f:.51f,1.f,Age);
        if(A<=0.f)return;
        const float Kick=1.f-FMath::SmoothStep(.025f,.22f,Age);
        const float Size=Peak-(1.f-Kick)*(Primary?6.f:Word?2.f:Hero?1.f:3.f);
        const float U=Slot.X,V=Slot.At(Age,Ceiling);
        if(History.Frame!=INDEX_NONE)
            History.Rows.Appendf(TEXT("mark %d %d %s %d %.3f %.3f %.2f %.2f %.2f %.2f %.2f %.2f %.2f\n"),
                History.Frame,E.Serial,*E.Kind.ToString(),E.Target,E.Amount,Age,
                X*Scale,Y*Scale,U*Scale,V*Scale,Slot.HalfW*Scale,Slot.HalfH*Scale,A);
        const float R=.5f*Wide+7.f;
        const FTint Shade=Fade(Dark,A*.96f);
        if(Beyond)
        {
            const FVector2D D=FVector2D(X-U,Y-V).GetSafeNormal();
            const FVector2D Right(-D.Y,D.X);
            const auto Tip=FVector2D(U,V)+D*(FMath::Abs(D.X)*R+21.);
            Tri(Tip+D*2.6,Tip-D*10.+Right*8.,Tip-D*10.-Right*8.,Shade);
            Tri(Tip,Tip-D*8.+Right*5.,Tip-D*8.-Right*5.,Fade(Color,A));
        }
        else if(Kick>.01f&&Y>Ceiling&&Y<Floor&&FMath::Abs(U-X)>R)
        {
            const float L=U+(U<X?R:-R);
            Triangle({X,Y},{L,V-1.4f},{L,V+1.4f},Fade(Color,A*Kick),Fade(Color,0),Fade(Color,0));
        }
        Disk(U,V,R+3.f,Shade,Fade(Dark,0),18,(Slot.HalfH-1.f)/(R+3.f));
        if(Word||LossTaken||Beyond)
        {
            const float T=Crit?21.f:13.f;
            const FTint Base=LossTaken?Pigment(0x4d131b):Dark;
            Cut(U-R,V-T,2*R,2*T,Fade(Base,.84f*A),Fade(Dark,.79f*A),5.f);
            if(LossTaken)
            {
                const FTint Rim=Fade(Hurt,A);
                Line(U-R+5.f,V+T-1.f,U+R-5.f,V+T-1.f,Rim,1.6f);
                Tri({U-5.f,V+T-1.f},{U,V+T+3.f},{U+5.f,V+T-1.f},Rim);
            }
        }
        if(Primary)
        {
            const FTint Spark=Fade(Hero?Hurt:Flare,A);
            for(float S:{-1.f,1.f})
            {
                const float Mark=U+S*(R+1.f);
                Diamond(Mark,V,2.f+Kick,Spark,3.f);
                Diamond(Mark,V,6.f+2.f*Kick,Spark,.28f);
            }
        }
        // Leave coloured geometry in the canvas batch, then outline the
        // moving text against both bright spell effects and dark stone.
        Mid(Text,U-1.f,V-1.f,Size,Shade,Wide);
        Mid(Text,U+1.f,V+1.6f,Size,Shade,Wide);
        Mid(Text,U,V,Size,Fade(Color,A),Wide);
    }

    void Paint()
    {
        if(View.Phase==EDelvePhase::Fight)
        {
            // With no banner, use the gap between the HUD corners. Pushing
            // all bars past the score used to cover tall enemies' faces.
            if(Ceiling<94.f)
            {
                Taken.Add(FSlot{132.f,48.f,134.f,47.f});
                Taken.Add(FSlot{W-128.f,48.f,130.f,47.f});
            }
            // Reserve the resident's body before distributing damage text.
            // Leave a gap for the weapon arm, even in a tight group.
            float X,Y;
            if(View.Game&&Project(View.Game->Fighters[0].Feet+FVector(0,0,96),X,Y))
            {
                Taken.Add(FSlot{X,Y,34.f,48.f,nullptr,false,true});
                Shield(X,Y);
            }
            for(const auto& E:View.Enemies)if(E.Body&&E.Body->HP>0&&E.Threat=="arrow")
                Bearing(E.Body->Feet+FVector(0,0,E.Height),E.Body->Feet,E.Aim,E.Reach,FDelve::ArrowSize,E.Warning,false);
            if(View.Game)for(const auto& Shot:View.Game->Shots)if(Shot.Owner>0&&Shot.Kind=="arrow")
                Bearing(Shot.Position,Shot.Position,Shot.Velocity,FDelve::ArcherRange-Shot.Distance,Shot.Radius,1.f,true);
            for(const auto& E:View.Enemies)if(E.Id==View.Focus)Bar(E);
            for(const auto& E:View.Enemies)if(E.Id!=View.Focus&&!E.Threat.IsNone())Bar(E);
            for(const auto& E:View.Enemies)if(E.Id!=View.Focus&&E.Threat.IsNone())Bar(E);
            // Keep a long break or guard caption off the Keeper's striking
            // hand. Apply this after her overhead warning has found its slot.
            for(const auto& E:View.Enemies)if(E.Boss&&E.Body&&E.Body->HP>0)
            {
                float BottomX,BottomY;
                if(Project(E.Body->Feet+FVector(0,0,E.Height),X,Y)&&Project(E.Body->Feet,BottomX,BottomY))
                    Taken.Add(FSlot{(X+BottomX)*.5f,(Y+BottomY)*.5f,
                        39.f+.5f*FMath::Abs(X-BottomX),.5f*FMath::Abs(Y-BottomY),nullptr,false,true});
            }
        }
        for(const auto& E:View.Pulses)Pulse(E);
        Flush();
    }
};

bool Verify(FString& Report)
{
    FDelveView V;
    V.Phase=EDelvePhase::Fight;
    V.Pulses.SetNum(3);
    for(int32 I=0;I<3;++I)V.Pulses[I].Serial=I+1;
    int32 Checks=0;
    bool OK=true;
    auto Check=[&](bool Good){++Checks;OK&=Good;};
    for(int32 Rate:{30,60,144})
    {
        FHistory Group;
        bool Clear=true,Stable=true,Follow=true;
        FSlot First{0,0,0,0};
        for(int32 Frame=0;Frame<Rate;++Frame)
        {
            V.Clock=float(Frame)/Rate;
            FLanes L(V,1351.f,760.f,false,Group);
            const float Pan=40.f*V.Clock;
            // The first mark must move aside. Do not reclaim the centre
            // once the guard vanishes, even when the camera is moving.
            if(V.Clock<.2f)L.Taken.Add(FSlot{624.f+Pan,300.f,36.f,68.f});
            for(int32 I=0;I<3;++I)
            {
                FSlot S{624.f+Pan,300.f,32.f,21.f,&V.Pulses[I]};
                Clear&=L.Place(S);
                if(!I)
                {
                    if(!Frame)First=S;
                    Follow&=FMath::IsNearlyEqual(S.X-Pan,First.X,.01f);
                    Stable&=FMath::IsNearlyEqual(S.Y,First.Y,.01f);
                }
            }
            for(int32 I=0;I<L.Taken.Num();++I)for(int32 J=0;J<I;++J)
            {
                const auto& A=L.Taken[I];
                const auto& B=L.Taken[J];
                Clear&=FMath::Abs(A.X-B.X)>=A.HalfW+B.HalfW-.01f||
                    FMath::Abs(A.At(V.Clock,L.Ceiling)-B.At(V.Clock,L.Ceiling))>=A.HalfH+B.HalfH-.01f;
            }
        }
        Check(Clear&&Group.Lanes.Num()==3);
        Check(Follow&&First.X!=624.f);
        Check(Stable);
        V.Clock=1.f;
        FLanes End(V,1351.f,760.f,false,Group);
        Check(End.History.Lanes.IsEmpty());
        FHistory Move;
        bool Rising=true;
        float Height=760.f;
        for(int32 I=0;I<Rate;++I)
        {
            V.Clock=float(I)/Rate;
            FLanes L(V,1351.f,760.f,false,Move);
            FSlot S{610.f+1240.f*V.Clock,370.f+996.f*V.Clock,37.f,28.f,&V.Pulses[0]};
            Rising&=L.Place(S)&&S.At(V.Clock,L.Ceiling)<Height&&S.X<=610.01f+245.f*V.Clock;
            Height=S.At(V.Clock,L.Ceiling);
        }
        Check(Rising&&Height<347.f);
    }
    // Another head can walk into the original impact point after the
    // number has passed above it. No need to jump to another lane.
    FHistory Solo;
    V.Clock=0.f;
    FLanes Start(V,1351.f,760.f,false,Solo);
    FSlot A{616.f,364.f,27.f,21.f,&V.Pulses[0]};
    Check(Start.Place(A));
    V.Clock=.62f;
    FLanes Later(V,1351.f,760.f,false,Solo);
    Later.Taken.Add(FSlot{616.f,364.f,84.f,20.f});
    Check(Later.Place(A)&&A.X==616.f&&A.Y==364.f&&Solo.Lanes.Num()==1);
    V.Clock=0.f;
    FLanes Restart(V,1351.f,760.f,false,Solo);
    Check(Restart.History.Lanes.IsEmpty());
    FSlot B{680.f,308.f,24.f,16.f,&V.Pulses[0]};
    Restart.Taken.Add(FSlot{620.f,245.f,37.f,7.f,nullptr,true});
    Check(Restart.Place(B));
    V.Clock=.15f;
    FLanes Warn(V,1351.f,760.f,false,Solo);
    Warn.Taken.Add(FSlot{620.f,245.f,64.f,14.f,nullptr,true});
    FSlot After{680.f,308.f,24.f,16.f,&V.Pulses[0]};
    Check(Warn.Place(After)&&After.X==B.X&&After.Y==B.Y);
    // The empty left side of the exclamation mark isn't an obstacle.
    Check(Warn.Free(FSlot{546.f,245.f,25.f,17.f,&V.Pulses[1]},true));
    Check(!Warn.Free(FSlot{559.f,245.f,25.f,17.f,&V.Pulses[1]},true));
    // A prompt on the right cannot make the whole bar jump over a
    // shoulder on its left. The mirrored case does need clearance.
    Warn.Taken.Reset();
    Warn.Taken.Add(FSlot{540.f,245.f,34.f,48.f,nullptr,false,true});
    Check(Warn.Free(FSlot{622.f,245.f,64.f,14.f,nullptr,true},false));
    Check(!Warn.Free(FSlot{458.f,245.f,64.f,14.f,nullptr,true},false));
    Warn.Taken.Reset();
    Warn.Taken.Add(FSlot{700.f,352.f,30.f,26.f,nullptr,false,true,false,true});
    Check(Warn.Free(FSlot{734.f,342.f,64.f,14.f,nullptr,true},false));
    Check(!Warn.Free(FSlot{734.f,342.f,24.f,18.f,&V.Pulses[0]},true));
    FHistory Chase;
    V.Clock=0.f;
    FLanes Still(V,1351.f,760.f,false,Chase);
    FSlot Fast{633.f,298.f,31.f,27.f,&V.Pulses[0]};
    Check(Still.Place(Fast));
    V.Clock=1.f/30;
    FLanes Running(V,1351.f,760.f,false,Chase);
    Running.Taken.Add(FSlot{585.f,344.f,34.f,48.f,nullptr,false,true});
    Check(Running.Place(Fast)&&FVector2f(Fast.X-633.f,Fast.Y-298.f).Size()<=7.5f);
    Report+=FString::Printf(TEXT("%s vault floating damage checks=%d\n"),OK?TEXT("PASS"):TEXT("FAILED"),Checks);
    return OK;
}

void Draw(AHUD& Hud,UCanvas& C,const FDelveView& V,FHistory& History)
{
    if(V.Phase==EDelvePhase::Ready||History.Size!=FIntPoint(C.SizeX,C.SizeY))
    {
        History.Lanes.Reset();
        History.Size=FIntPoint(C.SizeX,C.SizeY);
    }
    if(V.Help||V.Phase==EDelvePhase::Ready||!GEngine||!GEngine->GetMediumFont())return;
    if(V.Phase!=EDelvePhase::Fight&&V.Pulses.IsEmpty())return;
    if(C.SizeX<2||C.SizeY<2)return;
    // Keep in step with DelveHUD. Projected positions are physical pixels.
    const bool Narrow=C.SizeX<C.SizeY*1.28f;
    const float K=FMath::Min(C.SizeX/(Narrow?756.f:1160.f),C.SizeY/(Narrow?1000.f:760.f));
    FWorldMarks(Hud,C,V,K,Narrow,History).Paint();
    History.Frame=INDEX_NONE;
}
}
