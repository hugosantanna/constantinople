#include "YardMenu.h"
#include "InterfaceStyle.h"
#include "WardrobeLayout.h"
#include "Yard.h"
#include "YardAudio.h"
#include "Misc/ScopeExit.h"
#include "YardHunt.h"
#include "YardArms.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "InputKeyEventArgs.h"

void FYardMenu::Reset()
{
    *this=FYardMenu{};
}

// Follow the actual fitted item. A missing socket during the first pose
// uses a height above this actor's feet, never the world origin. Damping
// keeps the camera steady against the idle breathing and equipment changes.
FName FYardMenu::PreviewPart(const FYard& Game)const
{
    if(Keyboard&&Focus.Op=="socket")return Focus.Id;
    const auto* Piece=Game.Items.Find(Selected);
    return Piece?Piece->Slot:NAME_None;
}

void FYardMenu::InspectCamera(const FYard& Game,float Dt,FVector& Target,float& Height,float& Azimuth)
{
    if(!Inspecting&&CloseBlend<=0.f)return;
    const auto& Actor=Game.Fighters[0];
    const FName Part=PreviewPart(Game);
    const float Step=Dt>0.f?1.f-FMath::Exp(-12.f*Dt):1.f;
    if(Inspecting)
    {
        struct FEquipmentFrame {FName Slot,Pin;float Fallback,Size,Angle;};
        static const FEquipmentFrame Frames[]={
            {"head","uiHead",165,78,18},{"charm","uiCharm",136,72,43},
            {"torso","uiTorso",125,121,38},{"hands","uiHands",113,88,33},
            {"legs","uiLegs",57,99,31},{"feet","uiFeet",19,83,-17},
            {"weapon","uiWeapon",121,133,19},{"shield","shield",118,148,-16}
        };
        const FEquipmentFrame* Frame=nullptr;
        for(const auto& Row:Frames)if(Row.Slot==Part){Frame=&Row;break;}
        if(!Frame){Inspecting=false;}
        else
        {
            const auto* Weapon=Game.Items.Find(Actor.Weapon());
            const bool Bow=Weapon&&Weapon->Family=="bow";
            const bool Armed=!Actor.Shield().IsNone();
            // The far wrist sits behind a raised shield. Follow the bare side.
            const FName Pin=Part=="hands"&&Armed?FName("uiHandsR"):Frame->Pin;
            auto Point=[&](FName Id)
            {
                const FVector P=Game.Arms?Game.Arms->Socket(0,Id):FVector::ZeroVector;
                return !P.IsNearlyZero()&&FVector::DistSquared(P,Actor.Feet)<320.*320. ?
                    P-Actor.Feet:FVector(0.,0.,Frame->Fallback);
            };
            FVector Pivot=Point(Pin);
            float Size=Frame->Size,Angle=Frame->Angle;
            // Frame the seal between the shield and the raised weapon.
            // The flared ember guard and the crossbow need a narrower angle.
            if(Part=="charm"&&Weapon)
            {
                if(Weapon->Id=="emberblade"||Weapon->Id=="crossbow")Angle=23.f;
                else if(Weapon->Hands==1)Angle=27.f;
            }
            if(Part=="weapon")
            {
                // The bow marker is 37 cm above the grip. Aim closer to the hand so both tips fit.
                const bool HandBow=Bow&&Weapon->Id!="crossbow";
                Pivot=FMath::Lerp(Point(Bow?"left":"right"),Pivot,HandBow?.17:.53);
                if(HandBow){Size=Weapon->Id=="longbow"?195.f:184.f;Angle=-21.f;}
                else if(Bow){Size=173.f;Angle=-21.f;}
                else if(Weapon&&Weapon->Hands==2)Size=181.f;
            }
            if(Part=="shield"&&Armed)
            {
                // The callout is on the boss. Frame the rim, behind it, so
                // its left edge clears the main hand label on a narrow screen.
                const bool Small=Actor.Shield()=="buckler",Kite=Actor.Shield()=="kite";
                Pivot=FMath::Lerp(Point("left"),Pivot,Small?7.4/17.5:8./20.2);
                Size=Small?104.f:Kite?178.f:164.f;
                if(Kite)Pivot.Z-=15.9; // half the extra length below the grip
            }
            // The head marker sits near the crown. Centre the inspection on the brow.
            if(Part=="head")Pivot.Z-=7.;
            // Keep the boot toe above the lower camera controls.
            if(Part=="feet")Pivot.Z-=4.;
            if(Part=="hands"&&!Armed)Angle=-28.f;
            const float Ease=CloseBlend>0.f?Step:1.f;
            ClosePivot=FMath::Lerp(ClosePivot,Pivot,double(Ease));
            CloseSize=FMath::Lerp(CloseSize,Size,Ease);
            CloseAngle=FMath::Lerp(CloseAngle,Angle,Ease);
        }
    }
    CloseBlend=FMath::Lerp(CloseBlend,Inspecting?1.f:0.f,Step);
    if(!Inspecting&&CloseBlend<.002f){CloseBlend=0.f;return;}
    Target=FMath::Lerp(Target,Actor.Feet+ClosePivot,double(CloseBlend));
    Height=FMath::Lerp(Height,FMath::Max(62.f,CloseSize/Game.PreviewZoom),CloseBlend);
    Azimuth+=CloseBlend*CloseAngle;
}

FYardMenu::FTarget FYardMenu::Command(const FYard& Game)const
{
    const auto& P=Game.Profile;
    if(Selected.IsNone())return {};
    if(Tab=="train")return RegiaInterface::WardrobeActive()&&!ShowClasses?FTarget{}:FTarget{"build",Selected};
    if(Tab=="spells")return {"spell",Selected,SpellSlot};
    if(Tab=="talents")return {P.Talents.Contains(Selected)?FName("refund"):FName("learn"),Selected};
    const auto* Item=Game.Items.Find(Selected);
    if(!Item)return {};
    if(!P.Owned.Contains(Selected))return Item->Price>0?FTarget{"buy",Selected}:FTarget{};
    if(P.Gear.FindRef(Item->Slot)!=Selected)return {"equip",Selected};
    if(Item->Slot!="weapon")return {"remove",Item->Slot};
    return {};
}

bool FYardMenu::ChoosingRefund()const
{
    return RegiaInterface::IronPolishActive()&&(Confirm.Op=="sell"||Confirm.Op=="reset");
}

bool FYardMenu::Project(const FYard& Game,FYardProfile& Out)const
{
    Out=Game.Profile;
    // Selling a spare cannot change the worn load. Resetting every talent
    // cannot be modelled by toggling just the selected one either.
    if(ChoosingRefund())return false;
    const auto T=Command(Game);
    // Inspect without buying. A locked fighter can try a look, never change it.
    Out.Locked=false;
    if(T.Op=="buy")Out.Owned.AddUnique(Selected);
    if(T.Op=="equip"||T.Op=="buy")
        return Game.Trial(Out,"equip",Selected);
    if(T.Op=="build")
    {
        if(!Game.Trial(Out,T.Op,T.Id))return false;
        if(Out.Build!=Game.Profile.Build||Out.Spells!=Game.Profile.Spells||Out.Talents!=Game.Profile.Talents)return true;
        for(const auto& Pair:Game.Slots)
            if(Out.Gear.FindRef(Pair.Key)!=Game.Profile.Gear.FindRef(Pair.Key))return true;
        return false;
    }
    if(T.Op=="learn"||T.Op=="refund")return Game.Trial(Out,T.Op,T.Id);
    return false;
}

bool FYardMenu::Grid()const
{
    return Tab=="gear"&&RegiaInterface::IronActive()&&!Fitting();
}

bool FYardMenu::NeedsHand(const FYard& Game)const
{
    if(!RegiaInterface::IronPolishActive()||Tab!="gear"||Market||Game.Profile.Locked)return false;
    const auto* D=Game.Items.Find(Selected);
    const auto* Arm=Game.Items.Find(Game.Profile.Gear.FindRef("weapon"));
    return D&&D->Slot=="shield"&&Arm&&Arm->Hands==2;
}

void FYardMenu::ReturnToShield(FYard& Game)
{
    const FName Shield=ReturnShield;
    ReturnShield=Filter=NAME_None;
    Socket="shield";
    First=0;
    Refresh(Game,Shield);
}

bool FYardMenu::HasStock(const FYard& Game)const
{
    for(const auto& Pair:Game.Items)
        if(Pair.Value.Price>0&&!Game.Profile.Owned.Contains(Pair.Key))return true;
    return false;
}

int32 FYardMenu::LastStart()const
{
    const int32 Count=Entries.Num();
    const int32 Align=Grid()?Columns:1;
    return FMath::Max(0,((Count+Align-1)/Align)*Align-PageRows);
}

bool FYardMenu::MatchSocket(const FYard& Game)
{
    const auto* Piece=Game.Items.Find(Selected);
    if(!Piece)return false;
    const FTarget To{"socket",Piece->Slot};
    if(!Hits.ContainsByPredicate([To](const FHit& H){return H.Target==To;}))return false;
    Focus=To;
    return true;
}

void FYardMenu::Select(FYard& Game,FName Id)
{
    Purchase=NAME_None;
    Selected=Id;
    if(Selected.IsNone())Inspecting=false;
    Restored=false;
    Confirm={};
    const int32 At=Entries.IndexOfByKey(Id);
    if(At!=INDEX_NONE)
    {
        const int32 Stride=Grid()?Columns:1;
        const int32 Row=At-At%Stride;
        if(At<First)First=Row;
        if(At>=First+PageRows)First=Row-PageRows+Stride;
    }
    Focus=Id.IsNone()?FTarget{"filter",NAME_None,1}:FTarget{"pick",Id};
    FYardProfile Preview;
    const bool UseTrial=(Tab=="gear"||Tab=="train")&&Project(Game,Preview);
    Game.Preview(UseTrial?Preview:Game.Profile);
}

void FYardMenu::Refresh(FYard& Game,FName Prefer)
{
    if(Fitting()){FitSlot(Game,Socket,Prefer);return;}
    Entries.Reset();
    PageRows=Grid()?Columns*Rows:7;
    const auto& P=Game.Profile;
    if(Tab=="gear")
    {
        for(const auto& Pair:Game.Items)
        {
            const FName Id=Pair.Key;
            const FName Slot=Pair.Value.Slot;
            const bool Armor=Slot=="head"||Slot=="torso"||Slot=="hands"||Slot=="legs"||Slot=="feet";
            if(!Socket.IsNone()&&Slot!=Socket)continue;
            if(!ReturnShield.IsNone()&&(Slot!="weapon"||Pair.Value.Hands!=1))continue;
            if(!Filter.IsNone()&&!(Filter=="armor"?Armor:Filter==Slot))continue;
            // Quest seals are awarded, never sold or offered for inspection
            // before the verdict. Borrowed equipment is also not for sale.
            if(Market==P.Owned.Contains(Id)||(Market&&Pair.Value.Price<=0))continue;
            Entries.Add(Id);
        }
        if(Prefer.IsNone())Prefer=P.Gear.FindRef(Socket.IsNone()?FName("weapon"):Socket);
    }
    if(Tab=="train")
    {
        for(const auto& Pair:Game.Builds)Entries.Add(Pair.Key);
        if(Prefer.IsNone())Prefer=P.Build;
    }
    if(Tab=="spells")
    {
        for(const auto& Pair:Game.Spells)Entries.Add(Pair.Key);
        if(Prefer.IsNone()&&P.Spells.IsValidIndex(SpellSlot))Prefer=P.Spells[SpellSlot];
    }
    if(Tab=="talents")for(const auto& Pair:Game.Talents)Entries.Add(Pair.Key);
    First=FMath::Clamp(First,0,LastStart());
    Select(Game,Entries.Contains(Prefer)?Prefer:Entries.IsEmpty()?NAME_None:Entries[0]);
    if(Tab=="train"&&RegiaInterface::WardrobeActive()&&!ShowClasses)Focus={"mode",P.Mode};
}

void FYardMenu::Switch(FYard& Game,FName NewTab)
{
    if(Tab!=NewTab)Game.Feedback=0;
    Inspecting=false;CloseBlend=0;
    Tab=Game.Tab=NewTab;
    ReturnShield=NAME_None;
    Filter=Socket=NAME_None;
    ShowFigures=ShowClasses=false;
    ReturnShield=LastPurchase=BeforeShop=NAME_None;
    TradePause=0.f;
    Market=false;
    First=SpellSlot=0;
    Refresh(Game);
}

FYardMenu::FTarget FYardMenu::Hover()const
{
    if(Keyboard)return Focus;
    for(int32 I=Hits.Num()-1;I>=0;--I)
        if(Hits[I].Contains(PointerX,PointerY))return Hits[I].Target;
    return {};
}

bool FYardMenu::Execute(FYard& Game,FTarget T)
{
    if(T.Op.IsNone())return false;
    if(T.Op=="remove")return Game.Change(T.Op,NAME_None,T.Id);
    return Game.Change(T.Op,T.Id,NAME_None,T.Index);
}

void FYardMenu::Activate(FYard& Game,FTarget T)
{
    if(T.Op.IsNone())return;
    const bool IronGear=RegiaInterface::IronPolishActive()&&Tab=="gear";
    if(ChoosingRefund())
    {
        if(T.Op=="cancel"||T.Op=="close"){Confirm={};Focus={"pick",Selected};return;}
        if(T.Op=="action"||T.Op=="learn"||T.Op=="refund")return;
    }
    if(IronGear&&Confirm.Op=="sell")
    {
        // E/X means equip. It must never accept a sale or change what
        // is worn while the player is deciding whether to sell.
        if(T.Op=="equip"||T.Op=="remove"||T.Op=="buy"||T.Op=="compare")return;
    }
    if(T.Op=="compare"&&RegiaInterface::IronPolishActive()&&(Tab=="gear"||(Tab=="train"&&!Game.HuntPreview())))
    {
        // Only the model changes. Keep the selection, receipt, live camera
        // and both sets of numbers in place while the player compares.
        FYardProfile Trial;
        if(!Project(Game,Trial))return;
        Restored=T.Id.IsNone() ? !Restored : T.Id=="worn";
        Game.Preview(Restored?Game.Profile:Trial);
        if(!Keyboard)Focus={"pick",Selected};
        LastClick=NAME_None;DoubleClick=0;
        return;
    }
    if(IronGear&&T.Op=="freehand"&&NeedsHand(Game))
    {
        ReturnShield=Selected;
        Confirm={};Socket=NAME_None;Filter="weapon";First=0;
        Refresh(Game);
        return;
    }
    if(!ReturnShield.IsNone()&&(T.Op=="backshield"||(T.Op=="close"&&!Inspecting)))
    {
        ReturnToShield(Game);
        return;
    }
    if(Fitting()&&FitAction(Game,T))return;
    if(RegiaInterface::WardrobeActive()&&Tab=="train"&&(T.Op=="classes"||(T.Op=="close"&&ShowClasses)))
    {
        ShowClasses=!ShowClasses;
        Refresh(Game);
        return;
    }
    const bool Skills=RegiaInterface::WardrobeActive()&&Tab=="talents";
    if(Skills&&Confirm.Op=="reset"&&(T.Op=="reset"||T.Op=="close"))
    {
        Confirm={};
        Focus={"pick",Selected};
        return;
    }
    if(T.Op=="action")T=Skills&&Confirm.Op=="reset"?Confirm:Command(Game);
    if(Skills&&!Game.Profile.Locked&&(T.Op=="learn"||T.Op=="refund"))
    {
        // Follow the prerequisite first. A separate press spends the point.
        if(const auto* Talent=Game.Talents.Find(T.Id))
        {
            const auto& Learned=Game.Profile.Talents;
            if(T.Op=="learn"&&!Talent->Parent.IsNone()&&!Learned.Contains(Talent->Parent))
            {
                Select(Game,Talent->Parent);
                return;
            }
            if(T.Op=="refund")for(const auto Id:Learned)
            {
                const auto* Skill=Game.Talents.Find(Id);
                if(Skill&&Skill->Parent==T.Id){Select(Game,Id);return;}
            }
        }
    }
    if(T.Op=="sell"||T.Op=="reset"||T.Op=="leave")
    {
        if(!(Confirm==T))
        {
            Confirm=T;
            // An irreversible choice needs positive movement. Neither a
            // repeated confirm press nor a double click should accept it.
            const bool Choice=ChoosingRefund();
            if(Choice&&T.Op=="sell")
            {
                Restored=true;
                Game.Preview(Game.Profile);
            }
            ConfirmTime=Choice?0.f:3.f;
            Focus=Choice?FTarget{"cancel"}:T;
            return;
        }
    }
    Confirm={};
    if(T.Op=="gallery"&&Tab=="gear")
    {
        Game.GalleryRequest=Selected.IsNone()?Game.Profile.Gear.FindRef("weapon"):Selected;
        DoubleClick=0.f;Dragging=false;
        return;
    }
    if(T.Op=="inspect"||(T.Op=="close"&&Inspecting))
    {
        if(Tab=="gear"&&!Selected.IsNone())Inspecting=!Inspecting;
        return;
    }
    if(T.Op=="close"||T.Op=="fight"||T.Op=="leave")
    {
        Game.Feedback=0;
        Game.Preview(Game.Profile);
        if(T.Op=="fight")Game.Fight();
        else if(T.Op=="leave")Game.Leave();
        else Game.CloseMenu();
        return;
    }
    if(T.Op=="tab")
    {
        Switch(Game,T.Id);
        if(RegiaInterface::WardrobeActive()&&T.Id=="train"&&T.Index==2)
        {
            ShowClasses=true;
            Refresh(Game);
        }
        return;
    }
    if(T.Op=="lang"){Game.Portuguese=!Game.Portuguese;return;}
    if(T.Op=="site")
    {
        if(!Game.Profile.Locked)
        {
            Game.SetSite(1-Game.Site);
            if(Game.SaveEnabled)Game.Save();
            if(!Restored)Select(Game,Selected);
        }
        return;
    }
    if(T.Op=="view"){Game.PreviewYaw=0;Game.PreviewZoom=1;Inspecting=false;return;}
    if(T.Op=="pick")
    {
        Select(Game,T.Id);
        return;
    }
    if(T.Op=="scroll")
    {
        if(Grid())
        {
            const int32 Step=FMath::Abs(T.Index)==1?T.Index*Columns:T.Index;
            First=FMath::Clamp(First+Step,0,LastStart());
            // An explicit page change must never leave E/X pointing at an
            // invisible item. Preserve the column where the new row allows.
            const int32 At=Entries.IndexOfByKey(Selected);
            if(At>=0&&(At<First||At>=First+PageRows))
            {
                const int32 Row=At<First?First:First+PageRows-Columns;
                Select(Game,Entries[FMath::Min(Row+At%Columns,Entries.Num()-1)]);
            }
            else if(At>=0)Focus={"pick",Selected};
        }
        else First=FMath::Clamp(First+T.Index,0,LastStart());
        return;
    }
    if(T.Op=="filter"||T.Op=="market"||T.Op=="socket")
    {
        ReturnShield=NAME_None;
        if(T.Op=="market")
        {
            Market=T.Index!=0;
            if(IronGear&&Market&&!HasStock(Game))Market=false;
        }
        else if(T.Op=="filter"){Filter=T.Id;Socket=NAME_None;}
        else
        {
            Filter=NAME_None;
            Socket=Socket==T.Id?NAME_None:T.Id;
            Market=false;
        }
        First=0;
        Refresh(Game);
        return;
    }
    if(T.Op=="slot")
    {
        SpellSlot=T.Index;
        Focus=RegiaInterface::WardrobeActive()?FTarget{"pick",Selected}:T;
        return;
    }
    const FTarget Control=T;
    if(T.Op=="cycle"&&Game.Hunting())
    {
        T={"quarry",YardHunt::Cycle(Game.Profile.Quarry,T.Index)};
    }
    else if(T.Op=="cycle")
    {
        TArray<FName> Keys;
        for(const auto& Pair:Game.Builds)Keys.Add(Pair.Key);
        if(Keys.IsEmpty())return;
        const int32 N=Keys.Num();
        T={"trainer",Keys[(Keys.IndexOfByKey(Game.Profile.Trainer)+T.Index+N)%N]};
    }
    const auto Before=Selected;
    const int32 Purse=Game.Profile.Coins;
    if(Execute(Game,T))
    {
        if(T.Op=="equip"&&!ReturnShield.IsNone())
        {
            // Restore the exact shield the player asked about. It still
            // takes a separate explicit action to put that shield on.
            ReturnToShield(Game);
            return;
        }
        if(T.Op=="quarry"||(T.Op=="mode"&&T.Id=="hunt"))
        {
            Game.PreviewZoom=1.f;Game.PreviewYaw=0.f;
            Game.Feedback=0;
        }
        if(T.Op=="buy"&&Game.Profile.Owned.Contains(T.Id))Market=false;
        if(T.Op=="build"&&RegiaInterface::WardrobeActive())ShowClasses=false;
        const auto* Sold=IronGear&&T.Op=="sell"?Game.Items.Find(T.Id):nullptr;
        const FName ReturnTo=Sold?Game.Profile.Gear.FindRef(Sold->Slot):
            T.Op=="quarry"||(T.Op=="mode"&&T.Id=="hunt")?Game.Profile.Build:Before;
        Refresh(Game,ReturnTo);
        if(Sold)
        {
            // A transaction should not silently try on the first other
            // piece on the page, even when the sold slot is now empty.
            Restored=true;
            Game.Preview(Game.Profile);
            Game.Notice=(Game.Portuguese?TEXT("Vendido   ·   "):TEXT("Sold   ·   "))+Sold->Name(Game.Portuguese)
                +FString::Printf(TEXT("   +%d"),Game.Profile.Coins-Purse);
        }
        if(IronGear&&T.Op=="buy"&&Game.Profile.Owned.Contains(T.Id))
        {
            Purchase=T.Id;
            LastClick=NAME_None;DoubleClick=0;
            Restored=true;
            Game.Preview(Game.Profile);
        }
        if(Control.Op=="cycle"||Control.Op=="mode"||Control.Op=="rounds"||Control.Op=="difficulty"||Control.Op=="relay")
            Focus=Control;
        if(T.Op=="remove")
        {
            // Leave the newly bare slot visible until the player explicitly
            // inspects the removed piece again. Keep the sale action nearby.
            Restored=true;
            Game.Preview(Game.Profile);
        }
    }
}

void FYardMenu::Navigate(FYard& Game,int32 DX,int32 DY)
{
    Keyboard=true;
    // Keyboard, pointer and controller share a selection. Direction changes
    // never accept a pending sale, leave request or skill reset.
    if(ChoosingRefund())
    {
        const int32 Along=Confirm.Op=="sell"?DX:DY;
        if(Along)Focus=Along<0?Confirm:FTarget{"cancel"};
        else Activate(Game,{"cancel"});
        return;
    }
    Confirm={};
    if(Fitting()){BrowseFittings(Game,DX,DY);return;}
    if(Tab=="spells"&&RegiaInterface::WardrobeActive()&&!Entries.IsEmpty())
    {
        if(DX)SpellSlot=(SpellSlot+DX+3)%3;
        else if(DY)Select(Game,Entries[(Entries.IndexOfByKey(Selected)+DY+Entries.Num())%Entries.Num()]);
        return;
    }
    if(Tab=="train"&&RegiaInterface::WardrobeActive())
    {
        if(ShowClasses)
        {
            const int32 N=Entries.Num();
            if(N>0&&DY)Select(Game,Entries[(Entries.IndexOfByKey(Selected)+N+DY)%N]);
            return;
        }
        static const FName Modes[]={"duel","drill","dummy","hunt"};
        if(Focus.Op=="mode"&&DY)
        {
            const auto Order=MakeArrayView(Modes);
            const int32 At=FMath::Max(0,Order.IndexOfByKey(Focus.Id));
            Focus={"mode",Order[(At+4+DY)%4]};
            return;
        }
        if(Focus.Op=="mode"&&DX>0)
        {
            Focus=Game.Profile.Mode=="duel"||Game.Hunting()?FTarget{"cycle",NAME_None,-1}:FTarget{"site",NAME_None};
            return;
        }
        if(Focus.Op=="mode"&&DX<0)return;
        if(DX<0&&((Focus.Op=="cycle"&&Focus.Index==-1)||(Focus.Op=="difficulty"&&Focus.Id=="easy")||
            (Focus.Op=="rounds"&&Focus.Index==1)||(Focus.Op=="relay"&&Focus.Index==0)||
            Focus.Op=="site"||Focus.Op=="fight"))
        {
            Focus={"mode",Game.Profile.Mode};
            return;
        }
    }
    else if(Tab=="train"&&DX&&!Game.Profile.Locked)
    {
        const auto Modes=RegiaYardUI::TrainingModes();
        if(Focus.Op=="pick"&&DX>0&&Modes.Contains(Game.Profile.Mode))
        {
            Focus={"mode",Game.Profile.Mode};
            return;
        }
        if(Focus.Op=="mode")
        {
            const int32 At=Modes.IndexOfByKey(Focus.Id);
            if(At!=INDEX_NONE&&Modes.IsValidIndex(At+DX))
            {
                Focus={"mode",Modes[At+DX]};
                return;
            }
        }
    }
    auto Aim=[this,&Game](FTarget T)
    {
        if(!Hits.ContainsByPredicate([T](const FHit& H){return H.Target==T;}))return false;
        if(T.Op=="pick"&&T.Index==0)Select(Game,T.Id);
        else Focus=T;
        return true;
    };
    if(Grid()&&Focus.Op=="pick")
    {
        const int32 At=Entries.IndexOfByKey(Selected);
        if(At>=0)
        {
            const int32 Col=At%Columns;
            const int32 Next=At+DX+DY*Columns;
            if(Entries.IsValidIndex(Next)&&Col+DX>=0&&Col+DX<Columns)
            {
                Select(Game,Entries[Next]);
                return;
            }
            if(DY>0&&At-Col+Columns<Entries.Num())
            {
                Select(Game,Entries.Last());
                return;
            }
            if(DY<0&&Aim({"filter",Filter}))return;
        }
    }
    // Use the actual slot of the highlighted object. A nearest-centre search
    // alone can point at a filter or a different limb when the list scrolls.
    if(Focus.Op=="pick"&&Focus.Index==0&&DX)
    {
        if(Tab=="gear")
        {
            const auto* Piece=Game.Items.Find(Selected);
            if(DX>0&&Piece&&Aim({"socket",Piece->Slot}))return;
            if(DX<0&&Aim({"filter",Filter}))return;
        }
        if(Tab=="spells")
        {
            // Move the destination only. E/X still applies or swaps the spell.
            SpellSlot=(SpellSlot+DX+3)%3;
            return;
        }
    }
    if(Tab=="gear"&&Focus.Op=="socket"&&DX)
    {
        const FName Left[]={"head","torso","weapon","legs"};
        const FName Right[]={"charm","hands","shield","feet"};
        for(int32 I=0;I<4;++I)
        {
            if(DX>0&&Focus.Id==Left[I]&&Aim({"socket",Right[I]}))return;
            if(DX<0&&Focus.Id==Right[I]&&Aim({"socket",Left[I]}))return;
            if(DX<0&&Focus.Id==Left[I]&&Aim({"pick",Selected}))return;
            if(DX>0&&Focus.Id==Right[I]&&Aim({"action",NAME_None}))return;
        }
    }
    if(Tab=="train"&&DX)
    {
        if(Focus.Op=="cycle"&&Focus.Index==-DX&&Aim({"cycle",NAME_None,DX}))return;
        if(DX<0&&((Focus.Op=="mode"&&Focus.Id=="duel")||(Focus.Op=="cycle"&&Focus.Index==-1)||
            (Focus.Op=="difficulty"&&Focus.Id=="easy")||(Focus.Op=="rounds"&&Focus.Index==1)||
            Focus.Op=="site")&&Aim({"pick",Selected}))return;
    }
    if(!Grid()&&Tab!="talents"&&Focus.Op=="pick"&&DY!=0)
    {
        const int32 Next=Entries.IndexOfByKey(Selected)+DY;
        if(Entries.IsValidIndex(Next)){Select(Game,Entries[Next]);return;}
    }
    const auto* Origin=Hits.FindByPredicate([this](const FHit& H){return H.Target==Focus;});
    if(!Origin)
    {
        if(Aim({"pick",Selected})||Aim({"filter",NAME_None,1}))return;
        if(Entries.IsValidIndex(First))Select(Game,Entries[First]);
        return;
    }
    float Best=FLT_MAX;
    FTarget To;
    for(const FHit& H:Hits)
    {
        if(Tab=="train"&&RegiaInterface::WardrobeActive()&&H.Target.Op!="cycle"&&H.Target.Op!="difficulty"&&
            H.Target.Op!="rounds"&&H.Target.Op!="relay"&&H.Target.Op!="site"&&H.Target.Op!="fight")continue;
        const float X=H.X-Origin->X+.5f*(H.W-Origin->W);
        const float Y=H.Y-Origin->Y+.5f*(H.H-Origin->H);
        const float Along=X*DX+Y*DY;
        if(Along<=1)continue;
        const float Across=FMath::Abs(X*DY-Y*DX);
        const float Distance=Along+2.6f*Across;
        if(Distance<Best){To=H.Target;Best=Distance;}
    }
    if(To.Op=="pick"&&To.Index==0)Select(Game,To.Id);
    else if(!To.Op.IsNone())Focus=To;
}

bool FYardMenu::Input(APlayerController& PC,FYard& Game,float Dt)
{
    if(Tab!=Game.Tab)Switch(Game,Game.Tab);
    // All input paths must settle first, including the second click
    // of a quick equip and requests that open the full item gallery.
    ON_SCOPE_EXIT
    {
        const bool Fitted=Tab=="gear"&&!Restored&&Game.GalleryRequest.IsNone();
        if(Game.Audio)Game.Audio->TryOn(Game,Fitted?Selected:NAME_None,false,LastClick==Selected?DoubleClick:0.f);
    };
    auto Press=[&PC](const FKey& K){return PC.WasInputKeyJustPressed(K);};
    auto Held=[&PC](const FKey& K){return PC.IsInputKeyDown(K);};
    Controller=Game.UsingPad;
    if(Controller)Keyboard=true;
    DoubleClick=FMath::Max(0.f,DoubleClick-Dt);
    CommitClickTime=FMath::Max(0.f,CommitClickTime-Dt);
    const bool IronGear=RegiaInterface::IronPolishActive()&&Tab=="gear";
    const bool Choice=ChoosingRefund();
    TradePause=FMath::Max(0.f,TradePause-Dt);
    if(!Choice)
    {
        ConfirmTime=FMath::Max(0.f,ConfirmTime-Dt);
        if(RegiaInterface::WardrobeActive()&&Confirm.Op=="reset")ConfirmTime=3.f;
        if(ConfirmTime==0&&!(Fitting()&&Confirm.Op=="sell"))Confirm={};
    }
    if(IronGear&&(Press(EKeys::Q)||Press(EKeys::Gamepad_LeftTrigger)))
    {
        Controller=Game.UsingPad=Press(EKeys::Gamepad_LeftTrigger);
        Keyboard=true;
        Activate(Game,{"market",NAME_None,Market?0:1});
        return true;
    }
    if(Fitting())
    {
        if(Press(EKeys::F)||Press(EKeys::Gamepad_Special_Left))
        {
            Controller=Game.UsingPad=Press(EKeys::Gamepad_Special_Left);
            Activate(Game,{"prepare",NAME_None});
            return true;
        }
        if(Press(EKeys::V)||Press(EKeys::Gamepad_RightTrigger))
        {
            Controller=Game.UsingPad=Press(EKeys::Gamepad_RightTrigger);
            Keyboard=true;
            Activate(Game,{"figures",NAME_None});
            return true;
        }
        if(Press(EKeys::Q)||Press(EKeys::Gamepad_LeftTrigger))
        {
            Controller=Game.UsingPad=Press(EKeys::Gamepad_LeftTrigger);
            Keyboard=true;
            Activate(Game,{"market",NAME_None,Market?0:1});
            return true;
        }
        if(Socket=="weapon"&&ReturnShield.IsNone()&&
            (Press(EKeys::PageDown)||Press(EKeys::PageUp)||Press(EKeys::Gamepad_FaceButton_Top)))
        {
            Controller=Game.UsingPad=Press(EKeys::Gamepad_FaceButton_Top);
            Keyboard=true;
            Activate(Game,{"family",NAME_None,Press(EKeys::PageUp)?-2:-1});
            return true;
        }
        if(Press(EKeys::Delete)||Press(EKeys::Gamepad_FaceButton_Top))
        {
            Controller=Game.UsingPad=Press(EKeys::Gamepad_FaceButton_Top);
            Keyboard=true;
            Activate(Game,{"sell",Selected});
            return true;
        }
        if(!Entries.IsEmpty()&&(Press(EKeys::Home)||Press(EKeys::End)))
        {
            Controller=Game.UsingPad=false;
            Keyboard=true;
            Select(Game,Press(EKeys::Home)?Entries[0]:Entries.Last());
            return true;
        }
    }
    if(Grid()&&!Entries.IsEmpty())
    {
        if(Press(EKeys::V)||Press(EKeys::Gamepad_RightTrigger))
        {
            Controller=Game.UsingPad=Press(EKeys::Gamepad_RightTrigger);
            Keyboard=true;
            Confirm={};
            if(Focus.Op=="socket")Select(Game,Selected);
            else MatchSocket(Game);
            return true;
        }
        if(Press(EKeys::Home)||Press(EKeys::End)||Press(EKeys::PageUp)||Press(EKeys::PageDown))
        {
            Controller=Game.UsingPad=false;
            Keyboard=true;
            const int32 At=Entries.IndexOfByKey(Selected);
            const int32 Next=Press(EKeys::Home)?0:Press(EKeys::End)?Entries.Num()-1:
                FMath::Clamp(At+(Press(EKeys::PageDown)?PageRows:-PageRows),0,Entries.Num()-1);
            Select(Game,Entries[Next]);
            return true;
        }
    }
    if(Tab=="gear"&&(Press(EKeys::F8)||Press(EKeys::Gamepad_Special_Right)))
    {
        Controller=Game.UsingPad=Press(EKeys::Gamepad_Special_Right);
        Activate(Game,{"gallery",NAME_None});
        return true;
    }
    if(Press(EKeys::Escape)||Press(EKeys::Gamepad_FaceButton_Right)||Press(EKeys::RightMouseButton))
    {
        if(Choice)Activate(Game,{"cancel"});
        else if(RegiaInterface::WardrobeActive()&&Confirm.Op=="reset")Activate(Game,{"close",NAME_None});
        else if(Fitting()&&!Confirm.Op.IsNone())Activate(Game,{"cancel",NAME_None});
        else if(!Confirm.Op.IsNone())Confirm={};
        else Activate(Game,{"close",NAME_None});
        return true;
    }
    if(Tab=="talents"&&RegiaInterface::WardrobeActive()&&
       (Press(EKeys::Delete)||Press(EKeys::Gamepad_FaceButton_Top)))
    {
        Controller=Game.UsingPad=Press(EKeys::Gamepad_FaceButton_Top);
        Keyboard=true;
        if(!Game.Profile.Locked&&!Game.Profile.Talents.IsEmpty())Activate(Game,{"reset",NAME_None});
        return true;
    }
    if(Tab=="train"&&RegiaInterface::WardrobeActive()&&(Press(EKeys::V)||Press(EKeys::Gamepad_RightTrigger)))
    {
        Keyboard=true;
        Controller=Game.UsingPad=Press(EKeys::Gamepad_RightTrigger);
        Activate(Game,{"classes",NAME_None});
        return true;
    }
    if(Tab=="train"&&ShowClasses&&RegiaInterface::WardrobeActive()&&
        (Press(EKeys::H)||Press(EKeys::C)||Press(EKeys::LeftBracket)||Press(EKeys::RightBracket)||
         Press(EKeys::F)||Press(EKeys::Gamepad_FaceButton_Top)))return true;
    if((!RegiaInterface::WardrobeActive()||Tab=="train")&&
        (Press(EKeys::F)||Press(EKeys::Gamepad_FaceButton_Top)))
    {
        Activate(Game,{"fight",NAME_None});
        return true;
    }
    if(Tab=="train"&&Game.Hunting()&&YardHunt::Guardian(Game.Profile.Quarry)&&Press(EKeys::C))
    {
        Activate(Game,{"relay",NAME_None,Game.Crossing()?0:1});
        return true;
    }
    if(Tab=="train"&&Press(EKeys::H))
    {
        Activate(Game,{"mode",Game.Hunting()?FName("duel"):FName("hunt")});
        return true;
    }
    if(Tab=="train"&&Game.Hunting()&&(Press(EKeys::LeftBracket)||Press(EKeys::RightBracket)))
    {
        Activate(Game,{"cycle",NAME_None,Press(EKeys::LeftBracket)?-1:1});
        return true;
    }
    if(Tab=="gear"&&(Press(EKeys::R)||Press(EKeys::Gamepad_RightThumbstick)))
    {
        Controller=Game.UsingPad=Press(EKeys::Gamepad_RightThumbstick);
        Keyboard=true;
        Activate(Game,{"inspect",NAME_None});
        return true;
    }
    if(Press(EKeys::P))Game.Portuguese=!Game.Portuguese;
    if(Press(EKeys::Y)&&(!RegiaInterface::IronPolishActive()||Tab=="train"))Activate(Game,{"site",NAME_None});
    const FName Tabs[]={"gear","spells","talents","train"};
    const FKey Keys[]={EKeys::One,EKeys::Two,EKeys::Three,EKeys::Four};
    for(int32 I=0;I<4;++I)if(Press(Keys[I])||(I==0&&Press(EKeys::I))||(I==2&&Press(EKeys::K)))
    {
        Keyboard=true;
        if(Tab==Tabs[I]&&(Press(EKeys::I)||Press(EKeys::K)))Activate(Game,{"close",NAME_None});
        else Switch(Game,Tabs[I]);
        return true;
    }
    const int32 Cycle=int32(Press(EKeys::Tab)||Press(EKeys::Gamepad_RightShoulder))-int32(Press(EKeys::Gamepad_LeftShoulder));
    if(Cycle)for(int32 I=0;I<4;++I)if(Tab==Tabs[I])
    {
        Keyboard=true;
        Switch(Game,Tabs[(I+Cycle+4)%4]);
        return true;
    }

    float X=0,Y=0;
    const bool Probe=!Game.SaveEnabled&&WalkPointer.X>=0.;
    const bool Mouse=Probe||PC.GetMousePosition(X,Y);
    if(Probe){X=float(WalkPointer.X);Y=float(WalkPointer.Y);}
    const bool Click=Mouse&&Press(EKeys::LeftMouseButton);
    if(!Mouse||!Held(EKeys::LeftMouseButton))Dragging=false;
    if(Mouse)
    {
        PointerX=(X-OffsetX)/Scale;
        PointerY=(Y-OffsetY)/Scale;
        if(Click||(MouseX>=0&&MouseY>=0&&(X!=MouseX||Y!=MouseY)))
        {
            Keyboard=false;
            Controller=Game.UsingPad=false;
        }
        if(Dragging)Game.PreviewYaw=FMath::UnwindDegrees(Game.PreviewYaw+(X-MouseX)*.42f/Scale);
        MouseX=X;MouseY=Y;
        const int32 Wheel=int32(Press(EKeys::MouseScrollDown))-int32(Press(EKeys::MouseScrollUp));
        if(Click)
        {
            const FTarget Hit=Hover();
            if(!Hit.Op.IsNone())
            {
                // A purchase, sale, refund or return to a shield can put a
                // different action under the same pointer. A trailing click
                // must not unequip the item just restored to the selection.
                if(CommitClickTime>0&&(Hit.Op=="action"||Hit.Op=="sell")&&
                    FMath::Abs(PointerX-CommitClickX)<14&&FMath::Abs(PointerY-CommitClickY)<14)return true;
                const bool Buying=IronGear&&Hit.Op=="action"&&Command(Game).Op=="buy";
                const bool Accepting=Choice&&Hit==Confirm;
                const bool Returning=IronGear&&Hit.Op=="action"&&!ReturnShield.IsNone();
                const bool Quick=Hit.Op=="pick"&&Tab=="gear"&&Hit.Id==Selected&&LastClick==Hit.Id&&DoubleClick>0;
                LastClick=Hit.Op=="pick"?Hit.Id:NAME_None;
                DoubleClick=Quick?0.f:.36f;
                Focus=Hit;
                // A second click can only equip an owned piece. Spending or
                // refunding always needs its own explicit command.
                if(Quick&&Command(Game).Op=="equip")Activate(Game,Command(Game));
                else Activate(Game,Hit);
                if((Buying&&Purchase==Selected)||(Accepting&&Confirm.Op.IsNone())||(Returning&&ReturnShield.IsNone()))
                {
                    CommitClickX=PointerX;CommitClickY=PointerY;CommitClickTime=.36f;
                }
            }
            else if(Tab!="talents"&&Stage.Contains(PointerX,PointerY))Dragging=true;
            return true;
        }
        if(Wheel&&Tab!="talents")
        {
            if(List.Contains(PointerX,PointerY))Activate(Game,{"scroll",NAME_None,Wheel});
            else if(Stage.Contains(PointerX,PointerY))Game.PreviewZoom=FMath::Clamp(Game.PreviewZoom-Wheel*.10f,.8f,2.1f);
        }
    }
    // Unreal has already removed the configured hardware dead zone.
    // Ease into small adjustments without a jump from rest. Keep keyboard
    // speed independent of stick drift and leave the unseen talent view alone.
    if(Tab!="talents")
    {
        auto Axis=[&](const FKey& Stick,const FKey& Positive,const FKey& Negative)
        {
            const int32 KeysDown=int32(Held(Positive))-int32(Held(Negative));
            if(KeysDown)return float(KeysDown);
            const float V=PC.GetInputAnalogKeyState(Stick);
            const float U=FMath::Clamp((FMath::Abs(V)-.06f)/.94f,0.f,1.f);
            return FMath::Sign(V)*U*(.3f+.7f*U);
        };
        const float Turn=Axis(EKeys::Gamepad_RightX,EKeys::D,EKeys::A);
        const float Zoom=Axis(EKeys::Gamepad_RightY,EKeys::W,EKeys::S);
        if(Turn!=0)Game.PreviewYaw=FMath::UnwindDegrees(Game.PreviewYaw+Turn*120*Dt);
        if(Zoom!=0)Game.PreviewZoom=FMath::Clamp(Game.PreviewZoom+Zoom*.85f*Dt,.8f,2.1f);
    }
    // Comparing changes the fighter under the camera. Keep processing both
    // orbit axes even on the frame View is pressed during a turn.
    if((IronGear||(Tab=="train"&&RegiaInterface::IronPolishActive()&&!Game.HuntPreview()))&&
        (Press(EKeys::SpaceBar)||Press(EKeys::Gamepad_Special_Left)))
    {
        Controller=Game.UsingPad=Press(EKeys::Gamepad_Special_Left);
        Keyboard=true;
        Activate(Game,{"compare"});
    }
    else if(Fitting()&&(Press(EKeys::Enter)||Press(EKeys::Gamepad_FaceButton_Bottom)||
        Press(EKeys::E)||Press(EKeys::Gamepad_FaceButton_Left)))
    {
        Keyboard=true;
        Activate(Game,{"action",NAME_None});
    }
    else if(RegiaInterface::WardrobeActive()&&Confirm.Op=="reset"&&
        (Press(EKeys::E)||Press(EKeys::Gamepad_FaceButton_Left)))Activate(Game,{"action",NAME_None});
    else if(Press(EKeys::E)||Press(EKeys::Gamepad_FaceButton_Left))
        Activate(Game,Tab=="train"&&RegiaInterface::WardrobeActive()&&!ShowClasses?Focus:Command(Game));
    else if(Press(EKeys::Enter)||Press(EKeys::Gamepad_FaceButton_Bottom))
    {
        Keyboard=true;
        if(Focus.Op=="pick"&&Focus.Index==0&&NeedsHand(Game))Activate(Game,{"freehand"});
        else Activate(Game,Focus.Op=="pick"&&Focus.Index==0?Command(Game):Focus);
    }
    else
    {
        int32 DX=int32(Held(EKeys::Right)||Held(EKeys::Gamepad_DPad_Right))-int32(Held(EKeys::Left)||Held(EKeys::Gamepad_DPad_Left));
        int32 DY=int32(Held(EKeys::Down)||Held(EKeys::Gamepad_DPad_Down))-int32(Held(EKeys::Up)||Held(EKeys::Gamepad_DPad_Up));
        const float LX=PC.GetInputAnalogKeyState(EKeys::Gamepad_LeftX);
        const float LY=PC.GetInputAnalogKeyState(EKeys::Gamepad_LeftY);
        if(!DX&&!DY&&FMath::Max(FMath::Abs(LX),FMath::Abs(LY))>.57f)
        {
            Controller=Game.UsingPad=true;
            if(FMath::Abs(LX)>FMath::Abs(LY))DX=LX>0?1:-1;
            else DY=LY>0?-1:1;
        }
        const bool Tap=Press(EKeys::Right)||Press(EKeys::Left)||Press(EKeys::Up)||Press(EKeys::Down)||
            Press(EKeys::Gamepad_DPad_Right)||Press(EKeys::Gamepad_DPad_Left)||Press(EKeys::Gamepad_DPad_Up)||Press(EKeys::Gamepad_DPad_Down);
        Repeat-=Dt;
        if(!DX&&!DY)Repeat=0;
        if((DX||DY)&&(Tap||Repeat<=0))
        {
            Navigate(Game,DX,DX?0:DY);
            Repeat=Tap?.33f:.11f;
        }
    }
    return true;
}

// The controller rehearsal goes through the walk's real player controller,
// cursor capture and HUD layout. This test must not move focus, mutate the
// trial profile or feed intent directly, even during the ready countdown.
void FYardMenu::TestPad(APlayerController& PC,const FYard* Game,int32 Frame,FString& Report)
{
    auto Check=[&](int32 At,bool OK,const TCHAR* Note)
    {
        if(Frame==At)Report+=FString::Printf(TEXT("%s %d %s\n"),OK?TEXT("PASS"):TEXT("FAILED"),Frame,Note);
    };
    if(Game&&(Game->SaveEnabled||Game->Playback))
    {
        if(!Report.Contains(TEXT("FAILED unsafe")))Report+=TEXT("FAILED unsafe controller rehearsal\n");
        return;
    }
    auto Key=[&](int32 At,FKey Which,int32 Hold=1)
    {
        if(Frame==At||Frame==At+Hold)
            PC.InputKey(FInputKeyEventArgs::CreateSimulated(Which,Frame==At?IE_Pressed:IE_Released,Frame==At?1.f:0.f));
    };
    const FYardMenu* Panel=Game&&Game->Page=="menu"?Game->Menu.Get():nullptr;
    auto Focused=[Panel](FName Op,FName Id)
    {
        return Panel&&Panel->Controller&&Panel->Keyboard&&Panel->Focus==FTarget{Op,Id}&&
            Panel->Hits.ContainsByPredicate([Panel](const FHit& H){return H.Target==Panel->Focus;});
    };
    const FYardFighter* Visitor=Game?&Game->Fighters[0]:nullptr;
    const FYardIntent* Intent=Game?&Game->Input[0]:nullptr;
    const bool Released=Intent&&!Intent->Block&&!Intent->Hold&&Intent->Press.IsNone()&&Intent->Buffer<=0&&
        Intent->Ahead==0&&Intent->Right==0;

    // Inspect both hand sockets. The shield on the model changes before
    // the inventory does. Equipping it must neither sell nor buy anything.
    Check(5,!Game,TEXT("on foot"));
    Key(8,EKeys::Gamepad_LeftThumbstick);
    Check(18,Focused("pick","sword")&&Game->UsingPad&&Game->Cursor,TEXT("pad inventory"));
    const bool GridUI=RegiaInterface::IronActive();
    const bool Fitted=RegiaInterface::WardrobeActive();
    Key(22,GridUI?EKeys::Gamepad_RightTrigger:EKeys::Gamepad_DPad_Right);
    Check(27,Fitted?Focused("pick","sword")&&Panel->ShowFigures:Focused("socket","weapon"),TEXT("weapon anchor"));
    Key(30,Fitted?EKeys::Gamepad_DPad_Down:EKeys::Gamepad_DPad_Right);
    Check(35,Fitted?Focused("pick","kite")&&Panel->Socket=="shield":Focused("socket","shield"),TEXT("off hand anchor"));
    Key(37,Fitted?EKeys::Gamepad_RightTrigger:EKeys::Gamepad_FaceButton_Bottom);
    Key(40,EKeys::Gamepad_RightThumbstick);
    Check(43,Focused("pick","kite")&&Panel->Socket=="shield"&&Panel->Entries.Num()==3,TEXT("inspect fitted shield"));
    // A diagonal nudge and its inverse through both Unreal input axes. The
    // player can try another shield without losing the inspection angle.
    if((Frame>=43&&Frame<=46)||(Frame>=51&&Frame<=54))
    {
        const float V=Frame==46||Frame==54?0.f:Frame<46?.68f:-.68f;
        PC.InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::Gamepad_RightX,IE_Axis,V));
        PC.InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::Gamepad_RightY,IE_Axis,V));
    }
    const bool Compare=RegiaInterface::IronPolishActive();
    // Give the selection and View their own controller ticks before the
    // shared orbit check. Other styles keep their original input trace.
    Key(Compare?46:47,GridUI?EKeys::Gamepad_DPad_Left:EKeys::Gamepad_DPad_Up);
    if(Compare)
    {
        Key(47,EKeys::Gamepad_Special_Left);
        Key(51,EKeys::Gamepad_Special_Left);
    }
    Check(49,Panel&&Panel->Inspecting&&Game->PreviewYaw>1.f&&Game->PreviewZoom>1.004f&&
        (!Compare||(Focused("pick","roundshield")&&Panel->Restored&&Visitor->Shield()=="kite"))&&
        Game->LookSide==1.f,TEXT("right stick turns and zooms the inspection camera"));
    Check(53,Focused("pick","roundshield")&&Game->Profile.Gear.FindRef("shield")=="kite"&&
        Visitor->Shield()=="roundshield"&&(!Compare||!Panel->Restored),TEXT("try round shield without equipping"));
    Check(56,Panel&&Panel->Inspecting&&FMath::Abs(Game->PreviewYaw)<.5f&&
        FMath::Abs(Game->PreviewZoom-1.f)<.004f,TEXT("right stick returns the orbit"));
    Key(57,EKeys::Gamepad_FaceButton_Left);
    bool Centred=false;
    if(Frame==59&&Panel&&Visitor)
    {
        const FVector Pivot=Visitor->Feet+Panel->ClosePivot;
        if(Fitted)
        {
            // The stacked camera deliberately looks to one side. Verify
            // the fitted shield in the same screen units as the live actor.
            int32 SX=0,SY=0;
            PC.GetViewportSize(SX,SY);
            const Wardrobe::FLayout Layout(SX,SY);
            const FVector2D Aim(Panel->OffsetX+Layout.StageX()*Panel->Scale,
                                Panel->OffsetY+Layout.StageY()*Panel->Scale);
            FVector2D At=FVector2D::ZeroVector;
            Centred=PC.ProjectWorldLocationToScreen(Pivot,At)&&FVector2D::Distance(Aim,At)<24.f*Panel->Scale;
            if(!Centred)Report+=FString::Printf(TEXT("shield projection %s on %s\n"),*At.ToString(),*Aim.ToString());
        }
        else Centred=FVector::DotProduct(Game->View.Vector(),(Pivot-Game->Eye).GetSafeNormal())>.998;
    }
    Check(59,Panel&&Panel->Inspecting&&Panel->CloseBlend>.95f&&FMath::Abs(Panel->CloseSize-164.f)<2.f&&Centred,
        TEXT("inspect fitted shield in orbit"));
    Key(61,EKeys::Gamepad_FaceButton_Right);
    Check(62,Panel&&Game->Profile.Gear.FindRef("shield")=="roundshield"&&Game->Profile.Coins==160,
        TEXT("equip shield in place"));

    // Bind the spell by destination, then select an idle target to keep
    // both the guard timing and the resource checks independent of AI.
    Check(64,Panel&&!Panel->Inspecting,TEXT("back leaves inspection in inventory"));
    Key(65,EKeys::Gamepad_RightShoulder);
    Check(70,Focused("pick","ward")&&Panel->Tab=="spells"&&Game->Feedback<=0.f,TEXT("spells without stale notice"));
    Key(73,EKeys::Gamepad_DPad_Left);
    Check(78,Panel&&Panel->SpellSlot==2&&Game->Profile.Spells.IsValidIndex(2)&&Game->Profile.Spells[2]=="mend",
        TEXT("inspect spell destination"));
    Key(81,EKeys::Gamepad_FaceButton_Left);
    Check(86,Panel&&Game->Profile.Spells.Num()==3&&Game->Profile.Spells[0]=="mend"&&Game->Profile.Spells[2]=="ward",
        TEXT("swap spell bindings"));
    Key(88,EKeys::Gamepad_RightShoulder);
    Check(92,Panel&&Panel->Tab=="talents",TEXT("talents"));
    Key(95,EKeys::Gamepad_RightShoulder);
    if(Fitted){Key(101,EKeys::Gamepad_DPad_Down);Key(107,EKeys::Gamepad_DPad_Down);}
    else {Key(101,EKeys::Gamepad_DPad_Right);Key(107,EKeys::Gamepad_DPad_Right);Key(113,EKeys::Gamepad_DPad_Right);}
    Check(117,Focused("mode","dummy")&&Panel->Tab=="train"&&Game->Profile.Mode=="duel",TEXT("inspect training mode"));
    Key(119,EKeys::Gamepad_FaceButton_Bottom);
    if(Compare){Key(121,EKeys::Gamepad_Special_Left);Key(125,EKeys::Gamepad_Special_Left);}
    Check(124,Panel&&Game->Profile.Mode=="dummy"&&(!Compare||(Panel->Restored&&Focused("mode","dummy")&&
        Visitor->Shield()=="roundshield"&&Visitor->Spells==Game->Profile.Spells)),TEXT("choose free practice"));
    Key(127,EKeys::Gamepad_FaceButton_Top);
    Check(140,Game&&Game->Page=="arena"&&!Game->Cursor&&Visitor->Shield()=="roundshield",TEXT("begin with chosen gear"));

    Key(146,EKeys::Gamepad_RightThumbstick);
    Check(151,Game&&Game->Page=="arena"&&Game->UsingPad&&Game->LookSide==-1.f&&Released,
        TEXT("R3 swaps combat shoulder"));
    Key(166,EKeys::Q);
    Check(171,Game&&Game->Page=="arena"&&!Game->UsingPad&&Game->LookSide==1.f&&Released,
        TEXT("Q restores combat shoulder"));

    // Release the trigger while paused. The paused fighter snapshot can
    // retain its pose but no command should remain for the resume frame.
    Key(205,EKeys::Gamepad_LeftTrigger,15);
    Check(211,Game&&Game->Phase=="fight"&&Intent->Block&&Visitor->Guarding,TEXT("hold guard"));
    Key(213,EKeys::Gamepad_Special_Right);
    Check(217,Game&&Game->Page=="pause"&&Released,TEXT("pause clears held input"));
    Key(227,(Fitted||RegiaInterface::IronPolishActive())?EKeys::Gamepad_FaceButton_Bottom:EKeys::Gamepad_Special_Right);
    Check(233,Game&&Game->Page=="arena"&&Released&&!Visitor->Guarding,TEXT("resume without guard"));
    Key(236,EKeys::Gamepad_DPad_Up);
    Check(244,Visitor&&Visitor->Action.Spell=="spark"&&Visitor->Mana<Visitor->Stats.Mana,TEXT("cast with up"));

    // Mid-bout equipment changes apply to the next bout. Returning to
    // play must preserve the spent mana, current equipment and flasks.
    Key(258,EKeys::Gamepad_Special_Left);
    Check(264,Panel&&Game->HasKept&&Game->Kept[0].Mana<Game->Kept[0].Stats.Mana&&Released,TEXT("keep bout"));
    Key(268,GridUI?EKeys::Gamepad_DPad_Right:EKeys::Gamepad_DPad_Down);
    Check(273,Focused("pick","axe")&&Visitor->Weapon()=="axe"&&Game->Profile.Gear.FindRef("weapon")=="sword",
        TEXT("inspect bearded axe"));
    Key(276,EKeys::Gamepad_FaceButton_Left);
    Key(278,EKeys::R);
    Check(281,Panel&&Panel->Inspecting&&!Game->UsingPad,TEXT("inspect with keyboard"));
    Key(282,EKeys::Escape);
    Check(282,Panel&&Game->Profile.Gear.FindRef("weapon")=="axe"&&Game->Kept[0].Weapon()=="sword",
        TEXT("next bout equipment"));
    Check(285,Panel&&!Panel->Inspecting&&Game->HasKept,TEXT("escape leaves inspection in inventory"));
    Key(286,EKeys::Gamepad_FaceButton_Right);
    Check(291,Game&&Game->Page=="pause"&&Game->HasNext&&Game->NextBuild.Gear.FindRef("weapon")=="axe"&&
        Visitor->Weapon()=="sword"&&Visitor->Mana==Game->Kept[0].Mana&&Released&&
        Visitor->Stock.FindRef("red")==3&&Visitor->Stock.FindRef("blue")==3&&Visitor->Stock.FindRef("green")==3,
        TEXT("return to previous fighter"));
    Key(295,RegiaInterface::IronPolishActive()?EKeys::Enter:EKeys::Gamepad_Special_Right);
    Check(301,Game&&Game->Page=="arena"&&Released&&Visitor->Weapon()=="sword"&&Visitor->Mana<Visitor->Stats.Mana&&
        Visitor->Stock.FindRef("green")==3,TEXT("resume without using flask"));
    Key(304,EKeys::Gamepad_Special_Left);
    Check(310,Focused("pick","axe")&&Game->HasKept&&Game->Kept[0].Weapon()=="sword",TEXT("staged loadout retained"));
    Key(314,EKeys::Two);
    Check(320,Panel&&!Game->UsingPad&&!Panel->Controller&&Panel->Tab=="spells",TEXT("desktop prompts"));
    Key(325,EKeys::Gamepad_LeftShoulder);
    Check(333,Focused("pick","axe")&&Game->UsingPad,TEXT("pad prompts"));
    if(Fitted)Key(334,EKeys::Gamepad_FaceButton_Top);
    Check(338,Focused("pick",Fitted?"longsword":"axe")&&Game->Profile.Gear.FindRef("weapon")=="axe",
        TEXT("keep the axe equipped while browsing"));
    Key(340,EKeys::Gamepad_LeftThumbstick);
    Check(353,!Game&&!PC.bShowMouseCursor,TEXT("return to walk"));
}

// Review reels follow the same paths as mouse and keyboard. Only an isolated
// game with saves disabled may commit demo purchases or change a spell key.
void FYardMenu::StageShot(FYard& Game,FName Shot,int32 Frame)
{
    const FName Screen=Shot=="Talent"?"talents":Shot=="Magic"?"spells":Shot=="Train"?"train":"gear";
    if(Tab!=Screen||Game.Tab!=Screen)Switch(Game,Screen);
    Keyboard=true;
    auto Pick=[this,&Game](FName Id)
    {
        if(Selected!=Id&&Entries.Contains(Id))Select(Game,Id);
    };
    auto Use=[this,&Game](FTarget Action)
    {
        if(!Game.SaveEnabled)Activate(Game,Action);
    };
    if(Shot=="Fare"&&!Game.SaveEnabled)
    {
        if(Socket!="charm")Use({"socket","charm"});
        Pick("fare");
        if(Frame>=4&&!Inspecting)Use({"inspect",NAME_None});
        if(Frame==30)Use({"equip","fare"});
        const float U=FMath::Clamp(Frame/119.f,0.f,1.f);
        Game.PreviewYaw=FMath::Lerp(3.f,-8.f,U*U*(3.f-2.f*U));
        Game.PreviewZoom=1.f;
        return;
    }
    if(Shot=="Fitting")
    {
        // The short edit continues the last view of Arm. Request 300 frames
        // to inspect the other four slots. Exercise the menu's own filtering,
        // anchors and framing, including the first movement into close view.
        static const FName Parts[]={"weapon","shield","head","charm","torso","hands","legs","feet"};
        static const FName Pieces[]={"emberblade","roundshield","helm","wave","mail","bracers","chausses","boots"};
        static constexpr int32 Starts[]={0,37,75,112,150,187,225,262,300};
        // Keep the pendant between the sword and the round shield through the neck close-up.
        static constexpr float Turn[]={15.f,-6.f,3.f,-3.f,-4.f,-17.f,7.f,-11.f,7.f};
        static_assert(UE_ARRAY_COUNT(Starts)==UE_ARRAY_COUNT(Turn)&&
            UE_ARRAY_COUNT(Starts)==UE_ARRAY_COUNT(Parts)+1&&UE_ARRAY_COUNT(Parts)==UE_ARRAY_COUNT(Pieces));
        int32 Section=0;
        while(Section<7&&Frame>=Starts[Section+1])++Section;
        if(Section>0&&Socket!=Parts[Section])Use({"socket",Parts[Section]});
        Pick(Pieces[Section]);
        if(Frame>=2&&!Inspecting)Use({"inspect",NAME_None});
        if(Frame==38||Frame==115)Use({"equip",Pieces[Section]});
        const float U=FMath::Clamp(float(Frame-Starts[Section])/(Starts[Section+1]-Starts[Section]),0.f,1.f);
        Game.PreviewYaw=FMath::Lerp(Turn[Section],Turn[Section+1],U*U*(3.f-2.f*U));
        Game.PreviewZoom=1.f;
        return;
    }
    const float T=FMath::Clamp(Frame/(Screen=="gear"?149.f:119.f),0.f,1.f);
    const float Ease=T*T*(3-2*T);
    if(Screen=="gear")
    {
        Pick(Frame<42?"sword":Frame<97?"spear":"emberblade");
        Game.PreviewYaw=-10+25*Ease;
        Game.PreviewZoom=1.f;
    }
    else if(Screen=="talents")
    {
        Pick(Frame<60?"step":"fletch");
        if(Frame==42&&!Game.Profile.Talents.Contains("step"))Use({"learn","step"});
        if(Frame==89&&!Game.Profile.Talents.Contains("fletch"))Use({"learn","fletch"});
    }
    else if(Screen=="spells")
    {
        SpellSlot=1;
        Pick(Frame<84?"storm":"flame");
        if(Frame==55)Use({"spell","storm",1});
        Game.PreviewYaw=-9+14*Ease;
        Game.PreviewZoom=1.f;
    }
    else
    {
        if(RegiaInterface::WardrobeActive()&&!ShowClasses)Use({"classes",NAME_None});
        Pick("scout");
        if(Frame==50)Use({"trainer","sage"});
        if(Frame==78)Use({"difficulty","expert"});
        Game.PreviewYaw=13-19*Ease;
        Game.PreviewZoom=1.f;
    }
}

// Native, headless regression checks. The real command handler and the same
// content database run on an isolated visitor with no file or audio access.
bool FYardMenu::Verify(FString& Report)
{
    FYard G;
    G.Sound=false;
    G.SaveEnabled=false;
    G.TestOnly=true;
    G.Init();
    G.Page="menu";
    auto& P=G.Profile;
    FYardMenu M;
    auto Do=[&](FName Op,FName Id=NAME_None,int32 Index=0){M.Activate(G,{Op,Id,Index});};
    auto Bad=[&](const TCHAR* Why)
    {
        Report+=FString(TEXT("Yard menu failed: "))+Why+TEXT("\n");
        return false;
    };
    M.Switch(G,"gear");
    if(M.Selected!=P.Gear.FindRef("weapon")||(!M.Fitting()&&M.Entries.Num()<=M.PageRows))return Bad(TEXT("initial gear"));
    const FName Weapon=M.Selected;
    // A first-frame camera can run before the animation rig is available.
    // Exercise every slot without a render device and restore the overview.
    M.Keyboard=true;
    Do("inspect");
    for(const auto& Pair:G.Slots)
    {
        M.Focus={"socket",Pair.Key};
        FVector Pivot=G.Fighters[0].Feet;
        float Size=288.f,Angle=0;
        M.InspectCamera(G,0,Pivot,Size,Angle);
        const double Height=Pivot.Z-G.Fighters[0].Feet.Z;
        if(!M.Inspecting||Pivot.ContainsNaN()||Height<5.||Height>185.||Size<60.f||Size>195.f)
            return Bad(TEXT("equipment inspection camera"));
    }
    Do("close");
    if(M.Inspecting||G.ReturnRequested||M.Selected!=Weapon)return Bad(TEXT("leave inspection"));
    M.Select(G,Weapon);
    if(M.Fitting())
    {
        if(!M.CheckFittings(G,Report))return false;
    }
    else
    {
        M.Hits={{40,300,315,61,{"pick",Weapon}},
            {49,221,201,39,{"filter",NAME_None}},
            {431,153,99,105,{"socket","head"}},
            {431,409,99,105,{"socket","weapon"}},
            {1019,452,99,105,{"socket","shield"}},
            {1200,687,370,54,{"action",NAME_None}}};
        if(M.Grid())
        {
            M.Navigate(G,1,0);
            if(M.Selected!="axe")return Bad(TEXT("first row neighbour"));
            M.Navigate(G,0,1);
            if(M.Selected!="spear")return Bad(TEXT("same column neighbour"));
            M.Navigate(G,0,-1);M.Navigate(G,-1,0);
            if(M.Selected!=Weapon||!M.MatchSocket(G))return Bad(TEXT("weapon to slot shortcut"));
        }
        else M.Navigate(G,1,0);
        if(M.Focus.Op!="socket"||M.Focus.Id!="weapon")return Bad(TEXT("selection to matching body part"));
        M.Navigate(G,1,0);
        if(M.Focus.Id!="shield")return Bad(TEXT("matching hand slots"));
        M.Navigate(G,-1,0);M.Navigate(G,-1,0);
        if(M.Focus.Op!="pick"||M.Selected!=Weapon)return Bad(TEXT("return to inventory"));
        M.Hits.Reset();
        Do("filter","weapon");Do("market",NAME_None,1);
        if(!M.Entries.IsEmpty()||M.Focus.Op!="filter"||M.Focus.Index!=1)return Bad(TEXT("empty merchant focus"));
        Do("tab","gear");
        const FName Shield=P.Gear.FindRef("shield");
        for(int32 I=0;I<(M.Grid()?Rows:M.PageRows);++I)M.Navigate(G,0,1);
        if(M.Grid())
        {
            if(M.First%Columns||M.Entries.IndexOfByKey(M.Selected)!=M.PageRows)
                return Bad(TEXT("row-aligned scroll"));
            Do("scroll",NAME_None,-1);
            if(M.First||M.Entries.IndexOfByKey(M.Selected)!=M.PageRows-Columns)
                return Bad(TEXT("visible wheel selection"));
            M.Navigate(G,0,1);
        }
        if(M.First==0||P.Gear.FindRef("weapon")!=Weapon||P.Gear.FindRef("shield")!=Shield)return Bad(TEXT("scroll preview"));
        Do("socket","weapon");
        Do("pick","spear");
        if(G.Fighters[0].Weapon()!="spear"||!G.Fighters[0].Shield().IsNone()||P.Gear.FindRef("shield")!=Shield)
            return Bad(TEXT("preview should stow only the preview shield"));
        Do("action");
        if(!P.Gear.FindRef("shield").IsNone()||P.Gear.FindRef("weapon")!="spear")return Bad(TEXT("two-hand stow"));
        Do("socket","shield");
        Do("pick","kite");
        Do("action");
        if(!P.Gear.FindRef("shield").IsNone())return Bad(TEXT("unavailable off hand"));
        if(RegiaInterface::IronPolishActive())
        {
            if(!M.NeedsHand(G))return Bad(TEXT("missing blocked shield route"));
            Do("freehand");
            for(FName Id:M.Entries)
            {
                const auto& D=G.Items.FindChecked(Id);
                if(D.Hands!=1||D.Slot!="weapon")return Bad(TEXT("incompatible weapon offered"));
            }
            Do("close");
            if(M.Selected!="kite"||M.Socket!="shield"||P.Gear.FindRef("weapon")!="spear")
                return Bad(TEXT("cancel shield recovery"));
        }
        Do("socket","weapon");
        Do("pick",Weapon);
        Do("action");
        Do("socket","shield");
        Do("pick",Shield);
        Do("action");
        if(P.Gear.FindRef("weapon")!=Weapon||P.Gear.FindRef("shield")!=Shield)return Bad(TEXT("rearm"));

        const int32 Purse=P.Coins;
        const FName Sale="lamellar";
        const auto* Coat=G.Items.Find(Sale);
        if(!Coat)return Bad(TEXT("merchant content"));
        Do("socket","torso");
        Do("market",NAME_None,1);
        if(!M.Entries.Contains(Sale))return Bad(TEXT("shopping by slot"));
        Do("pick",Sale);
        Do("action");
        if(P.Coins!=Purse-Coat->Price||!P.Owned.Contains(Sale)||M.Market||P.Gear.FindRef("torso")==Sale)
            return Bad(TEXT("buy does not equip"));
        if(RegiaInterface::IronPolishActive())
        {
            const auto Worn=P.Gear.FindRef("torso");
            Do("compare","preview");
            if(M.Restored||G.Fighters[0].Gear.FindRef("torso")!=Sale||M.Purchase!=Sale||
                P.Gear.FindRef("torso")!=Worn||P.Coins!=Purse-Coat->Price)return Bad(TEXT("compare a purchase"));
            Do("compare","worn");
            if(!M.Restored||G.Fighters[0].Gear.FindRef("torso")!=Worn||M.Purchase!=Sale||M.Selected!=Sale)
                return Bad(TEXT("return to the worn outfit"));
            Do("sell",Sale);Do("action");Do("compare");
            if(M.Confirm.Op!="sell"||P.Gear.FindRef("torso")==Sale||P.Coins!=Purse-Coat->Price)
                return Bad(TEXT("equip crossed pending sale"));
            if(!M.Restored||G.Fighters[0].Gear.FindRef("torso")!=Worn)return Bad(TEXT("sale changed the model"));
            if(M.Focus.Op!="cancel")return Bad(TEXT("sale needs an explicit choice"));
            M.Navigate(G,-1,0);
            if(!(M.Focus==M.Confirm))return Bad(TEXT("sale confirmation is reachable"));
            M.Navigate(G,0,-1);
            if(!M.Confirm.Op.IsNone()||M.Focus.Op!="pick"||M.Focus.Id!=Sale)
                return Bad(TEXT("directional cancel lost selection"));
            Do("compare","preview");
            if(G.Fighters[0].Gear.FindRef("torso")!=Sale)return Bad(TEXT("try the coat before selling"));
            Do("sell",Sale);
            FYardProfile Shown;
            if(M.Project(G,Shown)||!M.Restored||G.Fighters[0].Gear.FindRef("torso")!=Worn||Shown.Gear.FindRef("torso")!=Worn)
                return Bad(TEXT("sale shows the worn gear and load"));
            M.Activate(G,M.Focus);
            if(!M.Confirm.Op.IsNone()||M.Focus.Id!=Sale||!P.Owned.Contains(Sale))return Bad(TEXT("cancel sale restores selected item"));
            Do("sell",Sale);Do("close");
            if(!M.Confirm.Op.IsNone()||M.Focus.Id!=Sale||G.ReturnRequested||G.Page!="menu")
                return Bad(TEXT("clicking Back during a sale must stay in inventory"));
        }
        Do("action");
        if(P.Gear.FindRef("torso")!=Sale||M.Execute(G,{"sell",Sale}))return Bad(TEXT("equipped sale"));
        Do("action");
        if(!P.Gear.FindRef("torso").IsNone()||!G.Fighters[0].Gear.FindRef("torso").IsNone())return Bad(TEXT("bare torso preview"));
        Do("sell",Sale);
        if(!P.Owned.Contains(Sale))return Bad(TEXT("sale requires confirmation"));
        Do("sell",Sale);
        if(P.Owned.Contains(Sale)||P.Coins!=Purse-Coat->Price+Coat->Price*3/5)return Bad(TEXT("resale accounting"));
        if(RegiaInterface::IronPolishActive())
        {
            if(!G.Fighters[0].Gear.FindRef("torso").IsNone())return Bad(TEXT("empty slot after sale"));
            const auto Saved=P;
            for(const auto& Pair:G.Items)if(Pair.Value.Price>0)P.Owned.AddUnique(Pair.Key);
            Do("market",NAME_None,1);
            if(M.Market||M.Selected.IsNone()||M.HasStock(G))return Bad(TEXT("sold out stays in owned inventory"));
            P=Saved;
        }
    }

    Do("tab","talents");
    if(RegiaInterface::IronPolishActive())
    {
        const auto Known=P.Talents;
        Do("reset");Do("action");
        FYardProfile Shown;
        if(M.Project(G,Shown)||Shown.Talents!=Known)return Bad(TEXT("no single talent forecast during reset"));
        if(M.Focus.Op!="cancel"||M.Confirm.Op!="reset"||P.Talents!=Known)
            return Bad(TEXT("quick actions cannot bypass a talent refund"));
        M.Activate(G,M.Focus);
        if(!M.Confirm.Op.IsNone()||P.Talents!=Known)return Bad(TEXT("repeat confirm must keep talents"));
        Do("reset");M.Navigate(G,0,-1);
        if(M.Focus.Op!="reset"||P.Talents!=Known)return Bad(TEXT("explicit reset focus"));
        Do("close");
        if(!M.Confirm.Op.IsNone()||P.Talents!=Known||G.Page!="menu")return Bad(TEXT("Back from refund"));
    }
    if(RegiaInterface::WardrobeActive())
    {
        const int32 Before=P.Talents.Num();
        Do("reset");Do("reset");
        if(!M.Confirm.Op.IsNone()||P.Talents.Num()!=Before)return Bad(TEXT("cancel repeat refund"));
        Do("reset");Do("action");
    }
    else {Do("reset");Do("reset");}
    if(P.Points!=5||P.Talents.Num()!=0)return Bad(TEXT("full refund"));
    Do("pick","fletch");Do("action");
    if(P.Points!=5)return Bad(TEXT("prerequisite"));
    if(RegiaInterface::WardrobeActive()&&M.Selected!="step")return Bad(TEXT("show previous talent"));
    Do("pick","step");Do("action");
    Do("pick","fletch");Do("action");
    Do("pick","step");Do("action");
    if(P.Points!=3||!P.Talents.Contains("step"))return Bad(TEXT("child protects parent"));
    Do("pick","fletch");Do("action");
    if(P.Points!=4||P.Talents.Contains("fletch"))return Bad(TEXT("single refund"));

    Do("tab","train",2);
    Do("pick","scout");
    if(G.Fighters[0].Weapon()!="bow"||P.Build=="scout")return Bad(TEXT("class preview"));
    if(RegiaInterface::IronPolishActive())
    {
        Do("compare","worn");
        if(!M.Restored||M.Selected!="scout"||G.Fighters[0].Weapon()!=P.Gear.FindRef("weapon"))
            return Bad(TEXT("compare class against equipped weapon"));
        Do("compare","preview");
        if(M.Restored||M.Selected!="scout"||G.Fighters[0].Weapon()!="bow"||P.Build=="scout")
            return Bad(TEXT("restore class preview without applying"));
    }
    Do("action");
    if(P.Build!="scout"||P.Gear.FindRef("weapon")!="bow"||P.Spells.Num()!=3)return Bad(TEXT("apply class"));
    Do("mode","duel");Do("trainer","sage");Do("difficulty","expert");Do("rounds",NAME_None,5);
    if(P.Trainer!="sage"||P.Difficulty!="expert"||P.Rounds!=5)return Bad(TEXT("opponent and rounds"));
    Do("tab","spells");
    const FName A=P.Spells[0],B=P.Spells[2];
    M.Navigate(G,-1,0);
    if(M.SpellSlot!=2||P.Spells[0]!=A||P.Spells[2]!=B)return Bad(TEXT("spell destination wrap"));
    M.Navigate(G,1,0);
    if(M.SpellSlot!=0)return Bad(TEXT("spell destination return"));
    Do("slot",NAME_None,2);Do("pick",A);Do("action");
    if(P.Spells[0]!=B||P.Spells[2]!=A)return Bad(TEXT("spell swap"));
    Do("tab","gear");
    for(const auto& Pair:G.Items)
    {
        if(Pair.Value.Price>=0)continue;
        const FName Id=Pair.Key;
        Do("market",NAME_None,1);
        if(M.Entries.Contains(Id)||M.Execute(G,{"buy",Id}))return Bad(TEXT("quest item for sale"));
        Do("market",NAME_None,0);
        if(M.Entries.Contains(Id))return Bad(TEXT("quest item before award"));
        const int32 Before=P.Coins;
        P.Owned.AddUnique(Id);
        Do(M.Fitting()?"socket":"filter","charm");
        if(!M.Entries.Contains(Id))return Bad(TEXT("earned seal not visible"));
        Do("pick",Id);Do("action");
        if(P.Gear.FindRef("charm")!=Id)return Bad(TEXT("earned seal equip"));
        Do("action");
        if(M.Execute(G,{"sell",Id})||P.Coins!=Before||!P.Owned.Contains(Id))return Bad(TEXT("earned seal sold"));
    }
    P.Locked=true;
    Do("tab","train",2);Do("pick","warden");Do("action");
    if(P.Build!="scout")return Bad(TEXT("locked class change"));
    Report+=TEXT("Yard menu: preview, slots, trade, talents, classes, training and spell keys passed.\n");
    return true;
}
