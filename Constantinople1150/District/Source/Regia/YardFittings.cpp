#include "YardMenu.h"
#include "InterfaceStyle.h"
#include "Yard.h"
#include "WardrobeGroups.h"

// Worn names always come from Profile. Selected is the one explicit trial
// on the actor. Moving the pointer never changes that trial or its command.
bool FYardMenu::Fitting()const
{
    return Tab=="gear"&&RegiaInterface::WardrobeActive();
}

TConstArrayView<FName> FYardMenu::Fittings()
{
    static const FName Parts[]={"weapon","shield","head","torso","hands","legs","feet","charm"};
    return MakeArrayView(Parts);
}

void FYardMenu::FitSlot(FYard& Game,FName Part,FName Prefer)
{
    const auto& P=Game.Profile;
    First=0;
    Filter=NAME_None;
    Socket=Market?NAME_None:Fittings().Contains(Part)?Part:FName("weapon");
    Entries.Reset();
    // Keep each item at a stable position on its shelf, even after buying
    // or equipping it. A price is only shown on an available merchant item.
    for(const auto& Pair:Game.Items)
    {
        const auto& D=Pair.Value;
        const bool Owned=P.Owned.Contains(D.Id);
        if(Market)
        {
            if(!Owned&&D.Price>0)Entries.Add(D.Id);
        }
        else if(D.Slot==Socket&&(Owned||D.Price>0)&&(ReturnShield.IsNone()||D.Hands==1))
            Entries.Add(D.Id);
    }
    if(Socket=="weapon"&&ReturnShield.IsNone())Entries.StableSort([&](FName A,FName B)
    {
        return Wardrobe::Family(Game.Items.FindChecked(A))<Wardrobe::Family(Game.Items.FindChecked(B));
    });
    PageRows=Entries.Num();
    if(!Entries.Contains(Prefer))Prefer=P.Gear.FindRef(Socket);
    Select(Game,Entries.Contains(Prefer)?Prefer:Entries.IsEmpty()?NAME_None:Entries[0]);
    if(Entries.IsEmpty())Focus={"market",NAME_None,0};
}

void FYardMenu::BrowseFittings(FYard& Game,int32 DX,int32 DY)
{
    Confirm={};
    if(!Market&&DY)
    {
        const auto Parts=Fittings();
        const int32 At=FMath::Max(0,Parts.IndexOfByKey(Socket));
        ReturnShield=NAME_None;
        FitSlot(Game,Parts[(At+DY+Parts.Num())%Parts.Num()]);
        return;
    }
    if(Entries.IsEmpty())return;
    const int32 N=Entries.Num(),At=FMath::Max(0,Entries.IndexOfByKey(Selected));
    Select(Game,Entries[(At+(DX?DX:DY)+N)%N]);
}

bool FYardMenu::FitAction(FYard& Game,FTarget T)
{
    const auto& P=Game.Profile;
    const auto* Item=Game.Items.Find(Selected);
    auto Current=[&](){return Item?Item->Slot:Socket;};
    auto Cancel=[&](){Confirm={};Focus={"pick",Selected};};
    if(T.Op=="prepare")
    {
        if(!Confirm.Op.IsNone()||!Item||P.Locked||Selected!=P.Gear.FindRef("weapon"))return true;
        if(Game.HasKept&&Game.FromMenu!="result")Switch(Game,"train");
        else Activate(Game,{"fight",NAME_None});
        return true;
    }
    if(T.Op=="cancel"){Cancel();return true;}
    if(T.Op=="close"&&!Confirm.Op.IsNone()){Cancel();return true;}
    if(T.Op=="close"&&Inspecting)return false;
    if(T.Op=="close"&&!ReturnShield.IsNone())
    {
        const auto Back=ReturnShield;
        ReturnShield=NAME_None;
        FitSlot(Game,"shield",Back);
        return true;
    }
    if(T.Op=="close"&&Market)T={"market",NAME_None,0};
    if(T.Op=="figures")
    {
        Cancel();
        ShowFigures=!ShowFigures;
        return true;
    }
    if(T.Op=="market")
    {
        ReturnShield=NAME_None;
        if(!Market)BeforeShop=Selected;
        Market=T.Index!=0;
        const auto* Previous=Game.Items.Find(BeforeShop);
        FitSlot(Game,Previous?Previous->Slot:FName("weapon"),Market?NAME_None:BeforeShop);
        return true;
    }
    if(T.Op=="socket")
    {
        Market=false;
        ReturnShield=NAME_None;
        FitSlot(Game,T.Id);
        return true;
    }
    if(T.Op=="family")
    {
        if(Socket!="weapon"||!ReturnShield.IsNone()||Entries.IsEmpty())return true;
        int32 Group=T.Index;
        if(Group<0)
        {
            if(!Item)return true;
            const int32 Direction=Group==-2?-1:1;
            Group=(Wardrobe::Family(*Item)+Wardrobe::FamilyCount+Direction)%Wardrobe::FamilyCount;
        }
        for(const auto Id:Entries)if(Wardrobe::Family(Game.Items.FindChecked(Id))==Group)
        {
            Select(Game,Id);
            break;
        }
        return true;
    }
    if(T.Op=="scroll"){BrowseFittings(Game,T.Index>0?1:-1,0);return true;}
    if(T.Op=="pick"&&!Entries.Contains(T.Id))return true;
    // Confirmation has its own target. A second click in the same place,
    // or a repeated sell shortcut, cannot accept. Enter or E accepts only
    // the explicitly labelled sale. Escape and changing selection cancel.
    const bool Selling=Confirm.Op=="sell"&&Confirm.Id==Selected;
    if(T.Op=="sell")
    {
        if(Selling){Cancel();return true;}
        FYardProfile Trial=P;
        if(Item&&T.Id==Selected&&Game.Trial(Trial,"sell",Selected))
        {
            Confirm=Focus=T;
            DoubleClick=0;
        }
        return true;
    }
    if(T.Op!="action"&&T.Op!="equip"&&T.Op!="remove"&&T.Op!="buy")return false;
    if(!Item||TradePause>0.f)return true;
    const auto Action=Selling?Confirm:Command(Game);
    if(Action.Op.IsNone())return true;
    if(T.Op!="action"&&!(Action==T))return true;
    if(Action.Op=="equip"&&Item->Slot=="shield"&&!P.Locked&&
        Game.Items.FindChecked(P.Gear.FindRef("weapon")).Hands==2)
    {
        ReturnShield=Selected;
        Market=false;
        FitSlot(Game,"weapon");
        return true;
    }
    const FName Slot=Current(),Choice=Selected;
    if(!Execute(Game,Action)){Cancel();return true;}
    Cancel();
    // A click on Buy must never carry through into Equip. Neither preview
    // nor purchase implicitly replaces a worn item.
    if(Action.Op=="buy"||Action.Op=="sell")
    {
        LastPurchase=Action.Op=="buy"?Choice:NAME_None;
        TradePause=.36f;
        LastClick=NAME_None;
        DoubleClick=0.f;
        Market=false;
        FitSlot(Game,Slot,Action.Op=="buy"?Choice:P.Gear.FindRef(Slot));
        return true;
    }
    if(!ReturnShield.IsNone()&&Action.Op=="equip")
    {
        const FName Back=ReturnShield;
        ReturnShield=NAME_None;
        FitSlot(Game,"shield",Back);
        return true;
    }
    if(LastPurchase==Choice)LastPurchase=NAME_None;
    FitSlot(Game,Slot,Choice);
    if(Action.Op=="remove")
    {
        Restored=true;
        Game.Preview(P);
    }
    return true;
}

bool FYardMenu::CheckFittings(FYard& Game,FString& Report)
{
    const auto& P=Game.Profile;
    auto Fail=[&](const TCHAR* Reason)
    {
        Report+=FString(TEXT("Wardrobe failed: "))+Reason+TEXT("\n");
        return false;
    };
    auto Act=[&](){Activate(Game,{"action",NAME_None});};
    auto Pick=[&](FName Id){Activate(Game,{"pick",Id});};
    if(Selected!="sword"||Socket!="weapon"||Entries.Num()!=11)return Fail(TEXT("initial weapon shelf"));
    for(const FName Expected:{"longsword","bow","emberblade","sword"})
    {
        Activate(Game,{"family",NAME_None,-1});
        if(Selected!=Expected||P.Gear.FindRef("weapon")!="sword")return Fail(TEXT("weapon type shortcuts"));
    }
    TSet<FName> Seen;
    for(int32 I=0;I<8;++I)
    {
        for(auto Id:Entries)
        {
            if(Game.Items.FindChecked(Id).Slot!=Socket||Seen.Contains(Id))return Fail(TEXT("wrong or repeated item"));
            Seen.Add(Id);
        }
        Navigate(Game,0,1);
    }
    if(Socket!="weapon"||Seen.Num()!=34||Seen.Contains("fare"))return Fail(TEXT("slot coverage or hidden reward"));
    Navigate(Game,1,0);
    if(Selected!="axe"||Game.Fighters[0].Weapon()!="axe"||P.Gear.FindRef("weapon")!="sword")
        return Fail(TEXT("separate preview"));
    Pick("spear");
    if(!Game.Fighters[0].Shield().IsNone()||P.Gear.FindRef("shield")!="kite")return Fail(TEXT("preview shield"));
    Act();
    Navigate(Game,0,1);Pick("roundshield");Act();
    if(ReturnShield!="roundshield"||Entries.Contains("spear")||P.Gear.FindRef("weapon")!="spear")
        return Fail(TEXT("one-handed repair"));
    Activate(Game,{"close",NAME_None});
    if(Selected!="roundshield"||!ReturnShield.IsNone()||Game.ReturnRequested)return Fail(TEXT("cancel repair"));
    Act();Pick("sword");Act();
    if(Selected!="roundshield"||P.Gear.FindRef("weapon")!="sword"||!P.Gear.FindRef("shield").IsNone())
        return Fail(TEXT("recover previous shield without equipping it"));
    Pick("kite");Act();
    if(P.Gear.FindRef("shield")!="kite")return Fail(TEXT("rearm"));
    Activate(Game,{"market",NAME_None,1});
    if(Entries.Num()!=5)return Fail(TEXT("merchant stock"));
    Navigate(Game,1,0);Act();Act();
    if(Selected!="lamellar"||P.Coins!=52||!P.Owned.Contains(Selected)||P.Gear.FindRef("torso")!="mail")
        return Fail(TEXT("buy without equip"));
    TradePause=0;
    Activate(Game,{"market",NAME_None,1});Act();
    if(Selected!="ridge"||P.Coins!=52||P.Owned.Contains("ridge"))return Fail(TEXT("insufficient coins"));
    Activate(Game,{"close",NAME_None});
    if(Selected!="lamellar"||Market)return Fail(TEXT("merchant return"));
    const FTarget Sell{"sell","lamellar"};
    Activate(Game,Sell);Activate(Game,Sell);
    if(!P.Owned.Contains("lamellar")||P.Coins!=52||!Confirm.Op.IsNone())return Fail(TEXT("double sale"));
    Act();
    if(P.Gear.FindRef("torso")!="lamellar")return Fail(TEXT("equip purchase"));
    Activate(Game,Sell);
    if(!Confirm.Op.IsNone())return Fail(TEXT("sale of worn item"));
    Act();
    if(!P.Gear.FindRef("torso").IsNone()||!Game.Fighters[0].Gear.FindRef("torso").IsNone())
        return Fail(TEXT("remove and display bare slot"));
    Activate(Game,Sell);Act();
    if(P.Owned.Contains("lamellar")||P.Coins!=116)return Fail(TEXT("sale accounting"));
    TradePause=0;
    Pick("mail");Act();
    if(P.Gear.FindRef("torso")!="mail")return Fail(TEXT("restore armour"));
    // The old empty arms filter has gone. The shop can still run out
    // of stock, including on old saves where every piece was purchased.
    const auto Original=P;
    Game.Profile.Coins=1000;
    for(const auto& Pair:Game.Items)
    {
        if(Pair.Value.Price>0&&!Game.Trial(Game.Profile,"buy",Pair.Key))
            return Fail(TEXT("buy remaining stock"));
    }
    Activate(Game,{"market",NAME_None,1});
    if(!Market||!Entries.IsEmpty()||!Selected.IsNone()||Focus.Op!="market")return Fail(TEXT("sold out return"));
    Act();
    Activate(Game,{"close",NAME_None});
    if(Market||Selected!="mail")return Fail(TEXT("return from sold out"));
    Game.Profile=Original;
    Game.Profile.Locked=true;
    FitSlot(Game,"shield","roundshield");Act();
    if(P.Gear.FindRef("shield")!="kite"||P.Coins!=116)return Fail(TEXT("locked fitting"));
    Game.Profile.Locked=false;
    FitSlot(Game,"weapon");
    Report+=TEXT("Wardrobe: eight slots, fitting, shield recovery, trade, repeated click, removal and sale passed.\n");
    return true;
}
