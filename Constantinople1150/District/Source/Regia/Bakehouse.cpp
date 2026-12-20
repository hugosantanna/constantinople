#include "Passers.h"
#include "Acoustics.h"
#include "DistrictMode.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Components/CapsuleComponent.h"
#include "Camera/CameraComponent.h"
#include "CollisionQueryParams.h"

bool APassers::Counter(FVector& Site,FVector& Forward) const
{
    if(!HasVisitor()||!Neighbours.IsValidIndex(Seller)||!Neighbours.IsValidIndex(Buyer))return false;
    Site=Neighbours[Seller].Base;
    Forward=Neighbours[Seller].Facing;
    return true;
}
bool APassers::CheckBakehouses(const FVector& Home) const
{
    FVector Shop,Forward;
    if(!Counter(Shop,Forward)||FVector::DistSquared2D(Shop,Home)<FMath::Square(10000.))return false;
    if(FMath::Abs(FVector::Dist2D(Shop,Neighbours[Buyer].Base)-117.8)>.2)return false;
    const FNeighbour* Pair[2]={nullptr,nullptr};
    int32 Kneaders=0;
    for(const auto& N:Neighbours)
    {
        if(FVector::DistSquared2D(N.Base,Home)>FMath::Square(620.))continue;
        if(N.WorkStation==1)++Kneaders;
        if(N.WorkStation<3||N.WorkStation>4)continue;
        const int32 Slot=N.WorkStation-3;
        if(Pair[Slot]||N.bAway||N.bDay||N.Expression!=2)return false;
        Pair[Slot]=&N;
    }
    return Kneaders==1&&Pair[0]&&Pair[1]&&
        FMath::Abs(FVector::Dist2D(Pair[0]->Base,Pair[1]->Base)-117.8)<.2&&
        FMath::Abs(Pair[0]->Rest-Pair[1]->Rest)<.0001f&&
        FVector::DotProduct(Pair[0]->Facing,Pair[1]->Facing)<-.999;
}

bool APassers::Ready() const
{
    // A buyer can approach while the previous customer finishes the
    // walk to the window. A late order waits for his return trip.
    return bLeaving&&Window>=.294f&&Window<=.5001f;
}
bool APassers::PlaceWorker(FNeighbour& N,const FVector& Eye,float T,bool Trip,bool CheckSpace)
{
    const auto& Rig=Rigs[N.Costume];
    if(Rig.Drive==INDEX_NONE)return true;
    const auto& Track=Trip?Rig.Walk:Rig.Idle;
    const auto Root=Track.At(T,Rig.Joints,Rig.Drive);
    const FRotator Axis(0.,N.InitialHeading-90.,0.);
    const FVector Next=N.Base+Axis.RotateVector(FVector(Root.GetTranslation()));
    const double Gap=FVector::DistSquared2D(Next,Eye);
    if(CheckSpace&&FMath::Abs(Next.Z-Eye.Z)<156.&&Gap<FMath::Square(57.)&&
        Gap+.001<FVector::DistSquared2D(N.Location,Eye))return false;
    const float Step=FVector::Dist2D(Next,N.Location);
    if(!Trip)OvenTravel+=Step;
    N.Location=Next;
    N.Heading=N.InitialHeading+Root.GetRotation().Rotator().Yaw;
    N.Facing=FRotator(0.,N.Heading,0.).Vector();
    return true;
}
void APassers::Market(ADistrictMode* Mode,const FVector& Eye,float Dt)
{
    if(!Mode||!Neighbours.IsValidIndex(Buyer)||!Neighbours.IsValidIndex(Seller))return;
    auto& N=Neighbours[Buyer];
    const auto& T=Mode->Trade;
    if(Mode->ProofTime>=0.f)
    {
        Sale=FMath::Frac(Mode->ProofTime/Rigs[N.Costume].Idle.Duration);
        Window=N.Walk=N.WalkAlpha=0.f;
        PlaceWorker(N,Eye,0.f,true,false);
        return;
    }
    if(bLeaving)
    {
        const auto& Walk=Rigs[N.Costume].Walk;
        const bool Reserve=T.Active()||FVector::DistSquared2D(N.Base,Eye)<FMath::Square(107.);
        if(bAtWindow)
        {
            WindowWait+=Dt;
            if(!Reserve&&WindowWait>4.7f)bAtWindow=false;
        }
        else
        {
            float Next=Window+FMath::Min(.15f,Dt)/Walk.Duration;
            if(Window<.5f&&Next>=.5f)Next=.5f;
            const bool Arrived=Next>=1.f;
            if(PlaceWorker(N,Eye,Arrived?0.f:Next,true,true))
            {
                Window=Arrived?0.f:Next;
                if(Arrived)bLeaving=false;
                else if(Window==.5f){bAtWindow=true;WindowWait=0.f;++WindowTrips;}
            }
        }
        Sale=T.Selling()?T.Phase:0.f;
    }
    else
    {
        // A gesture asks for the next turn. Finish the pass already in
        // hand before moving aside. Both actors keep the same clock.
        const bool Asked=T.State==ETrade::Waiting;
        const float Advance=Dt*(Asked?2.67f:1.f)/Rigs[N.Costume].Idle.Duration;
        Sale+=Advance;
        if(Sale>=1.f||(Asked&&Sale<.035f)){Sale=0.f;bLeaving=true;}
    }
    N.WalkAlpha=bLeaving?1.f:0.f;
    N.Walk=Window;
}

void APassers::Work(FNeighbour& N,ADistrictMode* Mode,const FVector& Eye,float Dt)
{
    const float Previous=N.Rest;
    const auto& Rig=Rigs[N.Costume];
    const float Span=Rig.Idle.Duration;
    const bool Fixed=Mode&&Mode->ProofTime>=0.f;
    float Next=Fixed?FMath::Frac(N.WorkStart+Mode->ProofTime/Span):FMath::Frac(N.Rest+FMath::Min(.15f,Dt)/Span);
    const bool Trading=Neighbours.IsValidIndex(Seller)&&(&Neighbours[Seller]==&N);
    const bool Ordering=Neighbours.IsValidIndex(Buyer)&&(&Neighbours[Buyer]==&N);
    if(N.WorkStation==2)
    {
        if(!PlaceWorker(N,Eye,Next,false,!Fixed))Next=Previous;
        if(Previous<6.08f/Span&&Next>=6.08f/Span)++OvenTrips;
    }
    else if(Trading||Ordering)Next=Sale;
    // The second pair stay at their bench. Their idle clips share a clock
    // without borrowing the window walk or the original buyer's reservation.
    else if((N.WorkStation==3||N.WorkStation==4)&&!Fixed)Next=FMath::Frac(Time/Span);
    N.Rest=Next;
    if(Trading&&Mode&&!Fixed)
    {
        const auto& T=Mode->Trade;
        const bool Rest=bLeaving&&(!T.Selling()||T.State==ETrade::Withdraw)&&
            (bAtWindow||Window<.84f);
        N.WalkAlpha=FMath::FInterpConstantTo(N.WalkAlpha,Rest?1.f:0.f,Dt,Rest?2.47f:4.3f);
        N.Walk=FMath::Frac(N.Walk+Dt/FMath::Max(.1f,Rig.Walk.Duration));
        const FVector Toward=Eye-N.Location;
        const float Offset=FMath::FindDeltaAngleDegrees(N.Heading,float(Toward.Rotation().Yaw));
        const bool Interested=Rest&&Toward.Size2D()<380.&&FMath::Abs(Offset)<70.f;
        // A visitor can linger or cancel a purchase. Greet once at the
        // window, and reset only after they leave voice range.
        if(Toward.Size2D()>475.)N.bGreeted=false;
        if(!N.bGreeted&&((Interested&&Toward.Size2D()<288.)||T.State==ETrade::Approach))
        {
            N.bGreeted=true;
            N.WelcomeTime=0.f;
        }
        // Keep the crest of the greeting at eye contact. A long
        // queue or a visitor already at the stand changes the lead-in.
        if(T.State==ETrade::Approach&&T.Clock==0.f&&N.WelcomeTime>1.81f)
            N.WelcomeTime=FMath::Clamp(3.51f-N.WelcomeTime,.26f,1.51f);
        if(T.State==ETrade::Approach||(T.State==ETrade::Exchange&&T.Clock<FRegiaTrade::Greeting-.19f))
            N.WelcomeTime=FMath::FInterpConstantTo(N.WelcomeTime,1.37f,Dt,1.53f);
        else N.WelcomeTime=FMath::Min(7.2f,N.WelcomeTime+Dt);
        // Meet the visitor from under the brow. Distribute this across
        // the neck and head only. Both hands keep the baked sale timing.
        const float Smile=FMath::SmoothStep(.12f,1.04f,N.WelcomeTime)*
            (1.f-FMath::SmoothStep(1.84f,3.17f,N.WelcomeTime));
        float Look=Interested?FMath::Clamp(Offset*.93f,-37.f,37.f)*N.WalkAlpha:0.f;
        float Raise=Interested?5.f:0.f;
        float Contact=Interested?Smile:0.f;
        if(T.State==ETrade::Exchange||T.State==ETrade::Approach||T.State==ETrade::Withdraw)
        {
            if(T.State==ETrade::Exchange)N.WalkAlpha=0.f;
            const float Meet=T.LookUp()*T.Close;
            Contact=FMath::Lerp(Contact,Smile*Meet,T.Close);
            Look=FMath::Lerp(Look,-7.4f*T.LookUp(),T.Close);
            Raise=FMath::Lerp(Raise,2.13f*T.LookUp(),T.Close);
        }
        N.LookYaw=FMath::FInterpTo(N.LookYaw,Look-3.8f*Contact,Dt,8.7f);
        N.LookPitch=FMath::FInterpTo(N.LookPitch,Raise+11.63f*Contact,Dt,8.2f);
        N.Incline=FMath::FInterpTo(N.Incline,-12.10f*Contact,Dt,6.7f);
    }
    if(!Mode||!Mode->Acoustics||!Mode->Acoustics->IsEnabled()||FVector::DistSquared(Eye,N.Location)>FMath::Square(826.))return;
    const auto Crossed=[&](float Phase)
    {
        return Previous>N.Rest?(Previous<Phase||N.Rest>=Phase):(Previous<Phase&&N.Rest>=Phase);
    };
    const FVector Up=FVector::UpVector;
    if(N.WorkStation==1)
    {
        for(int32 J=0;J<4;++J)
            if(Crossed(.027f+.25f*J))Mode->Acoustics->Work(J%2?TEXT("Knead1"):TEXT("Knead0"),N.Location+N.Facing*45.+Up*89.,.274f);
    }
    else if(N.WorkStation==2)
    {
        for(float Beat:{.25f,6.41f,9.13f,15.12f})
            if(Crossed(Beat/Span))Mode->Acoustics->Work(TEXT("Peel0"),N.Location+N.Facing*136.+Up*97.,.211f);
        for(float Beat:{1.67f,7.56f,10.58f,16.41f})
            if(Crossed(Beat/Span))Mode->Acoustics->Work(TEXT("Peel1"),N.Location+N.Facing*142.+Up*97.,.158f);
        for(float Heel:{3.29f,3.72f,4.10f,4.49f,4.88f,5.26f,5.69f,6.08f,11.91f,12.34f,12.72f,13.11f,13.50f,13.88f,14.31f,14.75f})
            if(Crossed(Heel/Span))Mode->Acoustics->Other(N.Location,int32(Heel*10)%4);
    }
    else if(N.WorkStation==3&&Crossed(.775f)&&Previous>.63f)
        Mode->Acoustics->Work(TEXT("SmallChange"),N.Location+N.Facing*58.+Up*114.,.214f);
}

bool ADistrictMode::CounterInput(AVisitor* V,APlayerController* PC,float Dt)
{
    if(bMap||bHelp||bOptions)return false;
    auto Press=[PC](const FKey& K){return PC->WasInputKeyJustPressed(K);};
    FRegiaInput Input;
    Input.Use=Press(EKeys::E)||Press(EKeys::Gamepad_FaceButton_Bottom);
    Input.Bag=Press(EKeys::I)||Press(EKeys::Gamepad_DPad_Up);
    Input.Eat=Press(EKeys::F)||Press(EKeys::Gamepad_DPad_Down);
    Input.Back=Press(EKeys::Escape)||Press(EKeys::Gamepad_FaceButton_Right);
    PC->GetInputMouseDelta(Input.X,Input.Y);
    const float X=PC->GetInputAnalogKeyState(EKeys::Gamepad_RightX);
    const float Y=PC->GetInputAnalogKeyState(EKeys::Gamepad_RightY);
    Input.Pad=Press(EKeys::Gamepad_FaceButton_Bottom)||Press(EKeys::Gamepad_DPad_Up)
        ||Press(EKeys::Gamepad_DPad_Down)||FMath::Abs(X)+FMath::Abs(Y)>.24f
        ||FMath::Abs(PC->GetInputAnalogKeyState(EKeys::Gamepad_LeftY))>.2f;
    Input.X+=(X+float(PC->IsInputKeyDown(EKeys::Right))-float(PC->IsInputKeyDown(EKeys::Left)))*Dt*368.f;
    Input.Y+=(Y+float(PC->IsInputKeyDown(EKeys::Up))-float(PC->IsInputKeyDown(EKeys::Down)))*Dt*218.f;
    if(Trade.Active()&&Press(EKeys::Tab))bPhotograph=!bPhotograph;
    if(Trade.Active()&&Press(EKeys::P)){bPortuguese=!bPortuguese;SavePreferences();}
    return Deal(V,PC,Dt,Input,true);
}

bool ADistrictMode::Deal(AVisitor* V,APlayerController* PC,float Dt,const FRegiaInput& In,bool OfferConversation)
{
    auto* Crowd=Pedestrians.Get();
    FVector Site,Away;
    if(!Crowd||!Crowd->Counter(Site,Away))return false;
    auto& T=Trade;
    const FVector Here=V->GetActorLocation();
    const FVector Front=Here-Site;
    const double Forward=Front.Dot(Away);
    const double Side=Front.Dot(FVector(-Away.Y,Away.X,0.));
    const FVector Target=Site+FVector(0.,0.,136.);
    const auto Look=PC->GetControlRotation().GetNormalized();
    const FVector Eye=Here+FVector(0.,0.,80.);
    T.bInReach=Forward>=113.&&Forward<=253.&&Side>=-114.&&Side<=114.&&
        FMath::Abs(Front.Z-90.)<16.&&Look.Vector().Dot((Target-Eye).GetSafeNormal())>.717&&
        V->GetCharacterMovement()->IsMovingOnGround()&&
        !GetWorld()->LineTraceTestByChannel(Eye,Target,ECC_Visibility,FCollisionQueryParams(SCENE_QUERY_STAT(LoafReach),false,V));
    T.Reminder=FMath::Max(0.f,T.Reminder-Dt);
    if(In.Pad)T.bPad=true;
    else if(In.Bag||In.Use||In.Eat||FMath::Abs(In.X)+FMath::Abs(In.Y)>.03f)T.bPad=false;
    const auto Ease=[](float U){return FMath::SmoothStep(0.f,1.f,U);};
    const auto Release=[&]()
    {
        T.Start(ETrade::Free);
        T.Grip=T.Engage=T.Turn=T.Tilt=T.Close=T.Hold=T.Miss=0.f;
        T.Phase=0.f;
        PC->SetControlRotation(T.Original);
        V->Sight->SetFieldOfView(T.ReturnFov);
        V->bFocus=false;
        bSkipMouse=true;
    };
    if(!T.Active())
    {
        // Only the initial request opens a conversation. A chosen order
        // returns here through the same reach, payment and queue checks.
        if(OfferConversation&&In.Use&&T.bInReach&&SpeakTo("seller",*V,*PC,In.Pad))return true;
        if(T.Reminder<=0.f)T.Miss=0.f;
        const bool Buy=In.Use&&T.bInReach&&!T.bBread&&T.Coins>0;
        const bool Show=(In.Bag||(In.Use&&T.bInReach))&&T.bBread&&V->GetCharacterMovement()->IsMovingOnGround();
        if(!Buy&&!Show)
        {
            if(In.Bag&&!T.bBread)T.Reminder=1.7f;
            return false;
        }
        T.Original=Look;
        T.ReturnFov=V->Sight->FieldOfView;
        T.From=Here;
        T.Facing=Buy?(-Away).Rotation():FRotator(0.,V->Yaw,0.);
        T.Stand=Site+Away*121.;
        T.Stand.Z=Here.Z;
        T.Start(Buy?ETrade::Waiting:ETrade::Raise);
        T.Phase=Buy?.603f:.397f;
        T.Hold=Buy?0.f:1.f;
        T.Miss=T.Reminder=T.Tilt=T.Turn=T.Engage=T.Close=T.Grip=0.f;
        Intro=NoticeSeconds=0.f;
        V->bFocus=false;
        V->GetCharacterMovement()->StopMovementImmediately();
        return true;
    }
    T.Clock+=Dt;
    const float TimeInState=T.Clock;
    const bool Leaving=PC->IsInputKeyDown(EKeys::S)||PC->GetInputAnalogKeyState(EKeys::Gamepad_LeftY)<-.4f;
    const bool Cancel=In.Back||(T.State==ETrade::Waiting&&(In.Use||Leaving));
    if(Cancel&&(T.State==ETrade::Waiting||T.State==ETrade::Approach||T.State==ETrade::Exchange))
    {
        if(T.Close<=.001f){Release();return true;}
        // Freeze the sale before ownership changes. Give the arms
        // and the camera time to settle without sweeping through a wall.
        T.BackFrom=T.Close;
        T.BackHands=T.Engage;
        T.BackAngle=Look;
        T.BackLook=T.LookUp();
        T.Start(ETrade::Withdraw);
        return true;
    }
    if(T.State==ETrade::Withdraw)
    {
        const float P=Ease(TimeInState/FMath::Lerp(.19f,.65f,T.BackFrom));
        T.Close=T.BackFrom*(1.f-P);
        T.Engage=T.BackHands*(1.f-P);
        PC->SetControlRotation(FQuat::Slerp(T.BackAngle.Quaternion(),T.Original.Quaternion(),P).Rotator());
        if(P>=.9999f){Release();return true;}
    }
    else if(T.State==ETrade::Waiting)
    {
        if(FVector::Dist2D(Here,T.From)>27.||TimeInState>12.f)
        {
            Release();T.Miss=1.f;T.Reminder=2.f;return true;
        }
        if(Crowd->Ready())
        {
            T.From=Here;
            T.Start(ETrade::Approach);
        }
    }
    else if(T.State==ETrade::Approach)
    {
        const float Span=FMath::Clamp(float(FVector::Dist2D(T.Stand,T.From))/143.f,.48f,1.12f);
        const float P=Ease(TimeInState/Span);
        const FVector Goal=FMath::Lerp(T.From,T.Stand,P);
        FHitResult Hit;
        V->SetActorLocation(Goal,true,&Hit);
        PC->SetControlRotation(FQuat::Slerp(T.Original.Quaternion(),T.Facing.Quaternion(),P).Rotator());
        T.Close=P*.96f;
        T.Engage=Ease((P-.47f)/.53f);
        if(P>=.9999f)
        {
            if(FVector::Dist2D(V->GetActorLocation(),T.Stand)>1.4)
            {
                Release();T.Miss=1.f;T.Reminder=2.f;return true;
            }
            T.Close=1.f;T.Engage=1.f;
            T.Start(ETrade::Exchange);
        }
    }
    else if(T.State==ETrade::Exchange)
    {
        // Payment precedes delivery. Keep both bodies on the same phase.
        // Commit the debit and change of owner together, once, at contact.
        const float U=FMath::Max(0.f,TimeInState-FRegiaTrade::Greeting)/5.47f;
        T.Phase=FMath::Frac(.603f+U);
        if(U>=.794f)
        {
            T.Phase=.397f;
            T.bBread=true;
            --T.Coins;++T.Orders;
            T.Start(ETrade::Receive);
        }
    }
    else if(T.State==ETrade::Receive||T.State==ETrade::Raise)
    {
        const float P=Ease(TimeInState/.73f);
        if(T.State==ETrade::Raise)
        {
            T.Close=P;
            T.Hold=1.f-P;
        }
        T.Grip=P;
        if(P>=.9999f)
        {
            T.Close=1.f;T.Engage=0.f;T.Grip=1.f;
            T.Start(ETrade::Examine);
        }
    }
    else if(T.State==ETrade::Examine)
    {
        T.Turn=FMath::UnwindDegrees(T.Turn+In.X*.528f);
        T.Tilt=FMath::Clamp(T.Tilt+In.Y*.0108f,-1.f,1.f);
        if(In.Eat)T.Start(ETrade::Eat);
        else if(In.Use||In.Bag||In.Back)T.Start(ETrade::Stow);
    }
    else if(T.State==ETrade::Eat||T.State==ETrade::Stow)
    {
        const bool Eat=T.State==ETrade::Eat;
        const float P=Ease((TimeInState-(Eat?.62f:0.f))/.836f);
        T.Close=T.Grip=1.f-P;
        if(P>0.f)PC->SetControlRotation(FQuat::Slerp(PC->GetControlRotation().Quaternion(),T.Original.Quaternion(),P).Rotator());
        T.Hold=Eat?-Ease(TimeInState/.392f)*(1.f-Ease((TimeInState-.58f)/.49f)):P;
        if(Eat&&T.bBread&&TimeInState>=.454f)
        {
            Acoustics->Work(TEXT("Crust"),Here+FVector(0.,0.,58.),.21f);
            T.bBread=false;++T.Meals;
        }
        if(P>=1.f)
        {
            Release();
            if(T.bBread)T.Reminder=4.3f;
        }
    }
    V->Sight->SetFieldOfView(FMath::Lerp(T.ReturnFov,FMath::Lerp(74.f-20.f*T.LookUp(),64.f,T.Grip),T.Close));
    return true;
}
