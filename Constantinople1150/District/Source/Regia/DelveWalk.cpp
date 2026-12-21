#include "Delve.h"
#include "DelveGround.h"
#include "YardArms.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "InputKeyEventArgs.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

// A live walker for captures and balance checks. It can only submit ordinary
// input. No damage, health, animation, movement, spawn or camera overrides.
FDelveInput FDelve::Pilot(bool ReturnHome,int32 Station,EPilot Policy) const
{
    FDelveInput I;
    const auto& H=G.Fighters[0];
    const bool Shot=Ranged(H.Weapon());
    const float BlockAt=Policy==EPilot::EarlyGuard ? .40f : .72f;
    const auto& A=H.Action;
    if(V.Phase==EDelvePhase::Offer)
    {
        const int32 Choice=V.Expedition&&Station!=0?Station:ReturnHome?1:2;
        const FVector Exit=V.Centre+CryptLayout::Station(Choice);
        I.Pointer=true;I.Cursor=Exit;
        if(FVector::Dist2D(H.Feet,Exit)>72)I.Press="light";
        else if(V.Near==Choice)I.Go=true;
        return I;
    }
    if(V.Phase!=EDelvePhase::Fight)return I;
    const FDelveEnemy* Selected=nullptr;
    float Best=MAX_flt;
    for(const auto& E:V.Enemies)
    {
        if(!E.Body||E.Body->HP<=0)continue;
        const auto& F=*E.Body;
        const float Gap=FVector::Dist2D(H.Feet,F.Feet);
        const float Rank=Gap+(DelveGround::Clear(V.Centre,H.Feet,F.Feet,10,V.Room.Layout)?0:390)-
            (E.Id==V.Focus?58.f:0.f)-(E.Primed?245.f:0.f);
        if(Rank<Best){Best=Rank;Selected=&E;}
    }
    if(!Selected)return I;
    const auto& Mark=*Selected->Body;
    I.Pointer=true;I.Cursor=Mark.Feet;
    I.Ray=G.View.Vector();
    const float Gap=FVector::Dist2D(H.Feet,Mark.Feet);
    const auto Direction=(Mark.Feet-H.Feet).GetSafeNormal2D();
    const bool Free=A.Kind=="idle"||A.Kind=="reload"||A.Fired;
    for(const auto& E:V.Enemies)
    {
        if(E.Threat.IsNone()||!E.Body||E.Body->HP<=0)continue;
        if(E.Threat=="echo")
        {
            // Once clear, hold the safe side until the second toll. Driving
            // back toward the Keeper too early crosses the ring a second time.
            if(E.Warning<.24f)continue;
            if(!InField(V.Centre,E,H.Feet,V.Room.Layout))
            {
                if(Shot||Gap>H.Stats.Reach+22)return I;
                continue;
            }
            const auto Away=(H.Feet-E.Target).GetSafeNormal2D();
            const double Range=FVector::Dist2D(H.Feet,E.Target);
            I.Move=Range<(E.Inner+E.Reach)*.5?-Away:Away;
            if(E.Warning>.58f&&V.Evade<=.05f&&Free&&H.Stamina>=17)I.Press="dodge";
            return I;
        }
        else if(E.Threat=="storm")
        {
            if(E.Warning>.37f&&FVector::Dist2D(H.Feet,E.Target)<E.Reach+64)
            {
                I.Move=(H.Feet-E.Target).GetSafeNormal2D();
                if(I.Move.IsNearlyZero())I.Move=FVector(0,1,0);
                if(V.Evade<=.05f&&Free&&H.Stamina>=17)I.Press="dodge";
                return I;
            }
        }
        else if(E.Threat!="arrow"&&E.Warning>BlockAt&&InArc(E.Body->Feet,E.Aim,H.Feet,HeroSize,E.Reach,E.HalfAngle))
        {
            I.Cursor=E.Body->Feet;
            I.Block=true;
            return I;
        }
    }
    if(H.HP<H.Stats.HP*.55f&&V.Flasks>0&&V.Flask<=0&&Free)
    {I.Press="red";return I;}
    if(Selected->Primed||Selected->Lit){I.Press="heavy";return I;}
    // NoKite removes only the retreat at short range. The same pilot can
    // still react to a storm or echo, aim, heal and walk to each exit.
    if(Shot&&Gap<306&&Policy!=EPilot::NoKite)I.Move=-Direction;
    if(!Shot&&Gap>H.Stats.Reach+38&&Gap<407&&Free)I.Move=Direction;
    if(A.Kind=="idle"&&!H.Guarding)
    {
        auto Ready=[&](FName Spell)
        {
            return H.Spells.Contains(Spell)&&H.Cooldowns.FindRef(Spell)<=0&&
                H.Effects.FindRef("silence")<=0&&H.Mana>=G.Spells.FindChecked(Spell).Cost;
        };
        if(Ready("storm")&&Gap<630&&V.Alive>1)I.Press="storm";
        else if(Ready("frost")&&Gap>325&&Gap<743)I.Press="frost";
        else if(Ready("flame")&&Gap>244&&Gap<768)I.Press="flame";
        else if(Ready("spark")&&Gap>252&&Gap<793)I.Press="spark";
        else if(Ready("ward")&&H.HP<H.Stats.HP*.8f&&Gap>193)I.Press="ward";
        else if(Free&&H.Stamina>=H.Stats.Cost*1.23f&&(Shot||Gap<H.Stats.Reach+22)&&
            (V.Alive>1||H.CounterTime>0||H.Chain==0))I.Press="heavy";
    }
    if(I.Press.IsNone())
    {
        I.Hold=true;
        if(!Repeat||(!Follow&&!Shot&&Gap>H.Stats.Reach+40))I.Press="light";
    }
    return I;
}

void FDelve::Rehearse(APlayerController& PC,FName Shot,int32 Frame,int32 Length,FString& Report)
{
    auto Note=[&](bool OK,const TCHAR* Text)
    {
        Report+=FString::Printf(TEXT("%s %d vault %s\n"),OK?TEXT("PASS"):TEXT("FAILED"),Frame,Text);
    };
    const bool Controls=Shot=="TestVault";
    const bool DrawTake=Shot=="VaultPack"&&FParse::Param(FCommandLine::Get(),TEXT("VaultDraw"));
    const bool MouseTake=DrawTake&&FParse::Param(FCommandLine::Get(),TEXT("VaultMouse"));
    const bool CatchTake=(Shot=="VaultPack"||Shot=="VaultSolo")&&FParse::Param(FCommandLine::Get(),TEXT("VaultCatch"));
    const bool FallTake=Shot=="VaultPack"&&FParse::Param(FCommandLine::Get(),TEXT("VaultFall"));
    const bool RollTake=Shot=="VaultPack"&&FParse::Param(FCommandLine::Get(),TEXT("VaultRecover"));
    const bool ForceTake=Shot=="VaultSolo"&&FParse::Param(FCommandLine::Get(),TEXT("VaultForce"));
    const bool BindTake=Shot=="VaultPack"&&FParse::Param(FCommandLine::Get(),TEXT("VaultBind"));
    const int32 Enter=Controls?64:24;
    const int32 Finish=Enter+104;
    if(!Controls&&Frame==0)
    {
        int32 Delay=0;
        FParse::Value(FCommandLine::Get(),TEXT("VaultDelay="),Delay);
        if(Delay==4||Delay==8)FilmOrders.Pending.SetNum(Delay);
        Report+=FString::Printf(TEXT("vaultDelay=%d\n"),FilmOrders.Pending.Num());
        FString Oblique;
        if(FParse::Value(FCommandLine::Get(),TEXT("VaultAngle="),Oblique))
        {
            const auto Label=Oblique.ToLower();
            if(Label=="left"||Label=="right")
            {
                Tune.TrackAction=Label=="left"?2:3;
                Report+=FString::Printf(TEXT("vaultAngle=%s\n"),*Label);
            }
        }
        if(FParse::Param(FCommandLine::Get(),TEXT("VaultNoOutline")))
        {
            Tune.Outline=0;
            Report+=TEXT("vaultOutline=0\n");
        }
    }
    FDelveInput I;
    if(Controls&&Frame<=Enter+1)
    {
        auto Tap=[&](int32 At,FKey Key)
        {
            if(Frame==At||Frame==At+1)
                PC.InputKey(FInputKeyEventArgs::CreateSimulated(Key,Frame==At?IE_Pressed:IE_Released,Frame==At?1.f:0.f));
        };
        Tap(6,EKeys::Right);Tap(10,EKeys::Right);
        Tap(16,EKeys::F1);Tap(32,EKeys::F1);
        Tap(35,EKeys::Gamepad_DPad_Down);Tap(43,EKeys::Tab);Tap(51,EKeys::Tab);
        Tap(55,EKeys::F2);Tap(57,EKeys::Right);
        Tap(58,EKeys::Gamepad_DPad_Up);Tap(58,EKeys::Gamepad_DPad_Left);
        Tap(59,EKeys::R);Tap(61,EKeys::F2);
        Tap(Enter,EKeys::F);
        Input(PC,I);
    }
    else if(Frame==Enter)I.Go=true;
    else if(BindTake&&Frame>Enter&&Frame<=Finish&&
        (FilmOrders.AnswerAt==INDEX_NONE||Frame<=FilmOrders.AnswerAt+34))
    {
        // Take the nearer side of the south column and challenge the
        // waiting shield before the rest of the pack closes in.
        if(FilmOrders.Threat==INDEX_NONE)
            for(const auto& E:Foes)
                if(E.Body.Creature=="sentinel"&&E.Body.Feet.Y<V.Centre.Y-400.)
                    FilmOrders.Threat=E.Info.Id;
        if(Foes.IsValidIndex(FilmOrders.Threat-1))
        {
            const auto& Hero=G.Fighters[0];
            const auto& Enemy=Foes[FilmOrders.Threat-1].Body;
            I.Pointer=true;I.Cursor=Enemy.Feet;I.Ray=G.View.Vector();
            if(FilmOrders.AnswerAt==INDEX_NONE)
            {
                const auto Delta=Enemy.Feet-Hero.Feet;
                I.Move=Delta.GetSafeNormal2D();
                if(Frame==Enter+3)I.Press="dodge";
                else if(Delta.Size2D()<181.&&Hero.Action.Kind=="idle")
                {
                    I.Move=FVector::ZeroVector;
                    I.Press="heavy";
                    FilmOrders.AnswerAt=Frame;
                }
            }
        }
    }
    else if(ForceTake&&Frame>Enter&&Frame<=Finish)
    {
        // Approach on the stick. Once the first circle is fixed, roll
        // across it and let normal pad aim pick the body on landing.
        const auto& A=G.Fighters[0].Action;
        if(FilmOrders.RollAt==INDEX_NONE)
        {
            if(V.Enemies.Num()==1&&V.Enemies[0].Threat=="storm"&&G.Range<=284.f)
            {
                I.Move=FVector(.8,.6,0);I.Press="dodge";FilmOrders.RollAt=Frame;
            }
            else if(Frame>=Enter+3)I.Move=FVector::ForwardVector;
        }
        else if(A.Kind=="dodge"&&A.Progress>=.56f&&Queue.IsNone())I.Press="light";
        else if(A.Kind=="light"&&A.Fired&&Queue.IsNone())I.Press="heavy";
    }
    else if(DrawTake&&Frame>Enter&&Frame<=Enter+31)
    {
        // Exercise both edges of the actual input binding. Only aim is
        // scripted. The mouse take holds the cursor at a fixed pixel
        // after the turn, even as the camera moves underneath it.
        const int32 Tick=Frame-Enter;
        if(Tick==1||Tick==29)
            PC.InputKey(FInputKeyEventArgs::CreateSimulated(MouseTake?EKeys::RightMouseButton:EKeys::Gamepad_RightShoulder,
                Tick==1?IE_Pressed:IE_Released,Tick==1?1.f:0.f));
        Input(PC,I);
        const double Turn=FMath::Clamp((Tick-3.)/15.,0.,1.);
        if(MouseTake)
        {
            int32 W=0,H=0;
            PC.GetViewportSize(W,H);
            FVector StartRay;
            I.Pad=I.KeepAim=false;
            I.Pointer=PC.DeprojectScreenPositionToWorld(W*FMath::Lerp(.545,.442,Turn),.212*H,StartRay,I.Ray)&&I.Ray.Z<-.025;
            if(I.Pointer)I.Cursor=StartRay+I.Ray*((V.Centre.Z-StartRay.Z)/I.Ray.Z);
        }
        else
        {
            I.Pad=true;I.Pointer=false;
            I.Stick=FVector(1.,FMath::Lerp(.18,-.202,Turn),0).GetSafeNormal2D();
        }
    }
    else if(CatchTake&&Frame>Enter&&
        (FilmOrders.AnswerAt==INDEX_NONE?Frame<=Enter+240:Frame<=FilmOrders.AnswerAt+10))
    {
        // Read the previous rendered warning, just as a player can. Give
        // the controller one tick to deliver Q and another to lower it.
        auto& O=FilmOrders;
        if(Frame<Enter+226&&O.GuardAt==INDEX_NONE&&V.Parry.Open()&&!V.Parry.Raised)
        {
            O.GuardAt=Frame;O.Threat=V.Parry.Source;
            PC.InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::Q,IE_Pressed,1.f));
        }
        if(O.AnswerAt==INDEX_NONE&&V.LastCatch()&&V.LastCatch()->Kind=="parry"&&
            V.LastCatch()->Actor==O.Threat)
            O.AnswerAt=Frame+3;
        const int32 Lower=O.AnswerAt==INDEX_NONE?Enter+239:O.AnswerAt+1;
        if(Frame==Lower&&O.GuardAt!=INDEX_NONE)
            PC.InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::Q,IE_Released,0.f));
        if(O.AnswerAt!=INDEX_NONE&&(Frame==O.AnswerAt||Frame==O.AnswerAt+1))
            PC.InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::RightMouseButton,
                Frame==O.AnswerAt?IE_Pressed:IE_Released,Frame==O.AnswerAt?1.f:0.f));
        Input(PC,I);
        const auto Aim=Pilot(false);
        I.Pointer=true;I.Pad=I.KeepAim=false;
        I.Ray=G.View.Vector();
        I.Cursor=Foes.IsValidIndex(O.Threat-1)?Foes[O.Threat-1].Body.Feet:Aim.Cursor;
        // The Keeper opens with an unblockable ground strike. Close the
        // distance once the warning fixes its centre and await the mace.
        if(Shot=="VaultSolo"&&Foes.Num()==1&&Foes[0].Info.Threat=="storm"&&
            FVector::Dist2D(Foes[0].Body.Feet,G.Fighters[0].Feet)>130.)
            I.Move=(Foes[0].Body.Feet-G.Fighters[0].Feet).GetSafeNormal2D();
        if(Frame==O.GuardAt+1&&O.GuardAt!=INDEX_NONE)Note(I.Block&&I.GuardPressed,TEXT("Q raised"));
        if(Frame==Lower&&O.AnswerAt!=INDEX_NONE)
            Note(I.Block&&I.Press=="heavy",TEXT("counter overlap"));
    }
    // Use the defeat take until the last stagger. Recover from the
    // overhead strike, evade the cut and let the pilot face the next blow.
    else if(RollTake&&V.Kills>0&&(FilmOrders.RollAt==INDEX_NONE||Frame<=FilmOrders.RollAt+9))
    {
        auto& At=FilmOrders.RollAt;
        const auto& Hero=G.Fighters[0];
        if(At==INDEX_NONE&&V.CanRecover&&Hero.HP<Hero.Stats.HP*.12f)
        {
            At=Frame+2;
            Report+=FString::Printf(TEXT("recoverCue %d %.1f\n"),Frame-1,Hero.HP);
        }
        if(At!=INDEX_NONE&&(Frame==At||Frame==At+1))
        {
            for(const auto& Key:{EKeys::D,EKeys::SpaceBar})
                PC.InputKey(FInputKeyEventArgs::CreateSimulated(Key,
                    Frame==At?IE_Pressed:IE_Released,Frame==At?1.f:0.f));
            Input(PC,I);
            if(Frame==At+1)Note(I.Move.Y>.99f&&I.Press=="dodge"&&V.CanRecover,TEXT("buffer a roll"));
        }
    }
    // Drop all input after the opening exchange. The same live attackers
    // must deal the last blow that the defeat panel will describe.
    else if(Frame>Enter&&!(FallTake&&V.Kills>0))I=FilmOrders.Submit(Pilot(false));
    if(ForceTake)
    {
        // Five ordinary wheel ticks on the ready screen. Keep this view
        // through the exchange and the rest of the pilot's fight.
        if(Frame<=Finish)I.Pad=true;
        if(Frame>=3&&Frame<=15&&Frame%3==0)I.Wheel=1;
    }
    else if(FilmOrders.Pending.IsEmpty())
    {
        if(Frame==Enter+182||Frame==Enter+336||Frame==Enter+463)I.Camera=true;
        if(Frame==Enter+222||Frame==Enter+230)I.Wheel=1;
        if(Frame==Enter+371||Frame==Enter+379)I.Wheel=-1;
    }
    if(Frame>Enter&&(!I.Press.IsNone()||I.Block!=Keys.Block||I.Hold!=Keys.Hold||I.Go))
        Report+=FString::Printf(TEXT("order %d %s %d %d %d\n"),Frame,*I.Press.ToString(),
            int32(I.Block),int32(I.Hold),int32(I.Go));
    const int32 Before=Serial;
    const auto Old=V.Phase;
    int32 Width=0,Height=0;
    PC.GetViewportSize(Width,Height);
    Play(I,1.f/30,Height?float(Width)/Height:16.f/9.f);
    // Passers ticks after the game mode. Read the actual weapon and
    // creature transforms there, after this input has been posed.
    if(!GUsingNullRHI)JointFrame=Frame;
    const auto& H=G.Fighters[0];
    if(Frame<0)return;
    if(Frame==0)Note(!G.SaveEnabled&&G.ProfileFile.IsEmpty()&&V.Phase==EDelvePhase::Ready&&
        (GUsingNullRHI||(G.Arms&&G.Arms->Socket(0,"eyes").Z>V.Centre.Z+70)),TEXT("isolated loadout and rig"));
    if(Frame==0&&!GUsingNullRHI&&G.Arms&&H.Weapon()=="longsword")G.Arms->CheckLongsword(0,Report);
    if(Controls)
    {
        if(Frame==12)Note(H.Weapon()=="longsword"&&H.Shield().IsNone(),TEXT("two handed selection"));
        if(Frame==20)Note(V.Help,TEXT("help open"));
        if(Frame==39)Note(!V.Help&&V.Pad&&V.Mode==EDelveMode::Solo&&V.Alive==1,TEXT("gamepad keeper"));
        if(Frame==47)Note(!V.Pad&&V.Mode==EDelveMode::Pack&&V.Alive==8,TEXT("keyboard crowd"));
        if(Frame==55)Note(V.Mode==EDelveMode::Passage&&V.Alive==5,TEXT("return to expedition"));
        if(Frame==58)Note(Tune.Open&&Tune.Speed==105,TEXT("pause to adjust attack speed"));
        if(Frame==59)Note(Tune.Open&&V.Pad&&Tune.Focus==11&&Tune.Trails==1,TEXT("controller soft trails"));
        if(Frame==63)Note(!Tune.Open&&Tune.Speed==100&&Tune.Trails==2,TEXT("restore tuning and return"));
    }
    // Simulated key events reach the player controller on its next input tick.
    if(Frame==Enter+1)Note(V.Phase==EDelvePhase::Fight&&V.Elapsed>0,TEXT("live fight"));
    if(BindTake&&Frame>Enter&&Frame<=Finish)
    {
        if(Frame==FilmOrders.AnswerAt)
            Note(H.Action.Kind=="heavy"&&PoseTarget==FilmOrders.Threat,TEXT("commit to the Sentinel"));
        if(H.Action.Kind=="heavy"&&V.Footwork.LeadPulse>Before&&FilmOrders.AnswerAt!=INDEX_NONE&&
            Frame<=FilmOrders.AnswerAt+34)
            Note(V.Footwork.Deflected&&PoseTarget==FilmOrders.Threat,TEXT("heavy met the shield"));
    }
    if(ForceTake&&Frame>Enter&&Frame<=Finish)
    {
        const auto& A=H.Action;
        if(I.Press=="dodge")Note(A.Kind=="dodge"&&A.Heading.X>.75&&A.Heading.Y>.55,
            TEXT("force diagonal roll"));
        if(I.Press=="light")Note(A.Kind=="dodge"&&Queue=="light"&&A.Progress>.55f,
            TEXT("force buffered cut"));
        if(I.Press=="heavy")Note(A.Kind=="light"&&Queue=="heavy"&&V.Roll.Count==3&&
            V.Footwork.LeadPulse!=INDEX_NONE&&V.Damage>0,TEXT("force opener landed"));
        if(A.Kind=="heavy"&&V.Footwork.LeadPulse>Before)
            Note(V.Combo==2&&H.HP==H.Stats.HP,TEXT("force heavy landed"));
        if(Frame==Finish)Note(A.Kind=="idle"&&V.BestCombo==2&&V.Zoom>.95f&&Camera==0,
            TEXT("force full recovery"));
    }
    if(RollTake&&FilmOrders.RollAt!=INDEX_NONE&&
        (Frame==FilmOrders.RollAt+8||Frame==FilmOrders.RollAt+22))
    {
        const auto* Escape=V.Pulses.FindByPredicate([](const auto& P)
            {return P.Kind=="dodge"&&P.Type=="recover"&&P.Direction.Y>.99;});
        const bool Slam=Escape&&V.Pulses.ContainsByPredicate([Escape](const auto& P)
            {return P.Serial<Escape->Serial&&P.Kind=="stagger"&&P.Target==0&&P.Type=="crush";});
        const bool Evaded=Escape&&V.Pulses.ContainsByPredicate([Escape](const auto& P)
            {return P.Serial>Escape->Serial&&P.Target==0&&P.Kind=="evade"&&P.Type=="cut";});
        const bool Clear=H.HP>0&&V.Phase==EDelvePhase::Fight&&Slam&&Evaded;
        if(Frame==FilmOrders.RollAt+8)
            Note(Clear&&H.Action.Kind=="dodge"&&H.Invulnerable>0,TEXT("roll through the follow-up cut"));
        else
            Note(Clear&&V.Roll.Count==3&&V.Roll.Serial==Escape->Serial&&H.Action.Kind!="dodge"&&
                H.Invulnerable<=0&&V.Evade>0&&H.Feet.Y-Escape->At.Y>250.,TEXT("land clear with the roll recharging"));
    }
    if(DrawTake&&Frame>Enter&&Frame<=Enter+31)
    {
        const int32 Expected=H.Weapon()=="bow"?5:1;
        if(!V.Sights.IsEmpty())
        {
            int32 Bodies=0,Shields=0;
            for(const auto& SightLine:V.Sights)
            {
                Bodies+=SightLine.Hits.Num();
                Shields+=SightLine.Shield;
            }
            Report+=FString::Printf(TEXT("sight %d %d %d %d %.3f\n"),
                Frame,V.Sights.Num(),Bodies,Shields,H.Draw);
        }
        int32 Released=0;
        for(const auto& P:V.Pulses)if(!P.Actor&&P.Kind=="shot")++Released;
        if(Frame==Enter+26)Note(I.HeavyHeld&&(MouseTake?I.Pointer:I.Pad)&&H.Draw==1&&V.Sights.Num()==Expected&&!Released,
            TEXT("held sight"));
        if(Frame==Enter+31)Note(!I.HeavyHeld&&V.Sights.IsEmpty()&&Released==Expected,
            TEXT("released shot"));
    }
    if(V.Parry.Source>0)
        Report+=FString::Printf(TEXT("parryCue %d %d %.4f %.4f %d %d\n"),
            Frame,V.Parry.Source,V.Parry.Arrival,V.Parry.Window,int32(V.Parry.Open()),int32(V.Parry.Raised));
    if(CatchTake&&FilmOrders.AnswerAt!=INDEX_NONE&&Frame==FilmOrders.AnswerAt+5)
        Note(!I.Block&&Counter&&H.Action.Kind=="heavy",TEXT("riposte out of guard"));
    if(CatchTake&&FilmOrders.AnswerAt!=INDEX_NONE&&Frame>=FilmOrders.AnswerAt&&
        Frame<FilmOrders.AnswerAt+24)
        for(const auto& P:V.Pulses)
            if(P.Serial>Before&&P.Kind=="crit"&&!P.Actor&&P.Target==FilmOrders.Threat&&Counter)
                Note(P.Amount>0,TEXT("counter struck the attacker"));
    if(Old!=V.Phase)
        Report+=FString::Printf(TEXT("phase %d %d kills=%d iron=%d\n"),Frame,int32(V.Phase),V.Kills,V.Iron);
    // The equipped item can describe a damage profile. The sound engine
    // uses the creature itself for a bite, a footfall or a warning call.
    if(Old!=V.Phase&&V.Phase==EDelvePhase::Fight)
        for(const auto& E:Foes)if(E.Body.HP>0)
            Report+=FString::Printf(TEXT("participant %d %d %s\n"),Frame,E.Info.Id,*E.Body.Creature.ToString());
    for(const auto& P:V.Pulses)if(P.Serial>Before)
        Report+=FString::Printf(TEXT("event %d %d %s %s %d %d %.1f\n"),Frame,P.Serial,*P.Kind.ToString(),
            *P.Type.ToString(),P.Actor,P.Target,P.Amount);
    Report+=FString::Printf(TEXT("vault %d %d %.3f %s %s %.1f %.1f %.1f %.1f %d %d %d %.1f %.1f %.1f\n"),
        Frame,int32(V.Phase),V.Clock,*H.Weapon().ToString(),*H.Action.Kind.ToString(),H.HP,H.Stamina,H.Mana,
        V.Damage,V.Alive,V.Combo,V.Iron,H.Feet.X,H.Feet.Y,G.View.Pitch);
    if(Frame==Length-1)
    {
        if(V.Phase==EDelvePhase::Fallen)
            for(const auto& Injury:V.Wounds)
                Report+=FString::Printf(TEXT("wound %.3f %s %s %.2f %d\n"),Injury.Time,
                    *Injury.Creature.ToString(),*Injury.Stroke.ToString(),Injury.Loss,int32(Injury.Opening));
        if(RollTake)Note(FilmOrders.RollAt>0&&Frame>=FilmOrders.RollAt+22,TEXT("recovery played"));
        if(FallTake)
        {
            Note(V.Phase==EDelvePhase::Fallen&&V.Wounds.Num()==3&&!V.Wounds.Last().Creature.IsNone()&&
                !V.Wounds.Last().Stroke.IsNone()&&V.Wounds.Last().Loss>0&&H.HP==0,TEXT("last blows"));
        }
        const bool Live=V.Damage>0&&V.Kills>0&&V.BestCombo>=2;
        const bool Won=V.Phase==EDelvePhase::Won&&V.Kills==6&&V.Iron==2;
        Report+=FString::Printf(TEXT("%s vault encounter\n"),Live&&(!Controls||Won)?TEXT("PASS"):TEXT("FAILED"));
    }
}
