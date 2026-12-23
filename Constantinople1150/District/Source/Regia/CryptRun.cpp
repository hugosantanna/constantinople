#include "CryptRun.h"
#include "CryptLayout.h"

bool FCryptRun::Commit(FCryptProfile& Change)
{
    if(!Write||!Write(Change))return false;
    Home=Change;
    return true;
}

bool FCryptRun::Depart(uint32 PalaceSeed,bool TreasureEntry)
{
    if(Away()||(TreasureEntry&&!PalaceSeed))return false;
    auto Copy=Home;
    FCryptSatchel Bag;
    if(!CryptLoot::Depart(Copy,Bag)||!Commit(Copy))return false;
    Bag.PalaceSeed=PalaceSeed;
    Bag.TreasureEntry=TreasureEntry;
    Ticket=Bag;
    return true;
}

bool FCryptRun::Secure(const FCryptSatchel& Pack)
{
    // Keep the last room visible until the player reads the result. A
    // failed write must leave the full bag available to retry at the stairs.
    if(!Away()||Secured()||Pack.Serial!=Ticket.Serial||Pack.PalaceSeed!=Ticket.PalaceSeed||
        Pack.TreasureEntry!=Ticket.TreasureEntry)return false;
    auto Copy=Home;
    auto Bag=Pack;
    if(!CryptLoot::Deposit(Copy,Bag)||!Commit(Copy))return false;
    // Leave the receipt with the street owner until it closes the visit.
    Ticket=Pack;
    return true;
}

bool FCryptRun::Change(int32 Weapon,bool Improve)
{
    if(Away())return false;
    auto Copy=Home;
    const bool Changed=Improve?CryptLoot::Improve(Copy,Weapon):CryptLoot::Equip(Copy,Weapon);
    return Changed&&Commit(Copy);
}

bool FCryptRun::Verify(FString& Report)
{
    FCryptProfile Disk;
    bool Writable=false;
    FCryptRun Run(Disk,[&](FCryptProfile& Proposed)
    {
        if(!Writable||Proposed.Revision!=Disk.Revision||!CryptLoot::Valid(Proposed))return false;
        ++Proposed.Revision;
        Disk=Proposed;
        return true;
    });
    bool OK=!Run.ArriveHome()&&!Run.Depart()&&!Run.Away()&&Run.Read()==Disk&&!Run.Change(1,false);
    Writable=true;
    FCryptProfile First;
    First.Revision=1;
    OK&=Run.ArriveHome()&&Run.ArriveHome()&&Disk==First&&Run.Read()==First;
    OK&=Run.Depart()&&Run.Away()&&!Run.ArriveHome()&&!Run.Depart()&&!Run.Change(1,false);
    auto Lost=Run.Start();
    OK&=CryptLoot::Collect(Lost,9,1,0,false);
    Run.Return();
    OK&=!Run.Secure(Lost)&&Run.Depart()&&Lost.Serial!=Run.Start().Serial&&!Run.Secure(Lost);
    auto Keep=Run.Start();
    OK&=CryptLoot::Collect(Keep,11,1,0,false)&&CryptLoot::Collect(Keep,12,1,1,true);
    const auto Before=Disk;
    Writable=false;
    OK&=!Run.Secure(Keep)&&!Run.Secured()&&Run.Read()==Before&&Disk==Before;
    Writable=true;
    OK&=Run.Secure(Keep)&&Run.Secured()&&Disk.Chest==Keep.Carried&&Disk.Receipt==Keep.Carried&&
        !Run.Secure(Keep)&&Run.Read()==Disk&&Disk.Returns==1;
    Run.Return();
    Writable=false;
    const auto Secured=Disk;
    OK&=!Run.Change(1,false)&&Run.Read()==Secured;
    Writable=true;
    OK&=Run.Change(1,false)&&Run.Read()==Disk&&Disk.Equipped==1&&Run.Depart()&&!Run.Secured();
    Run.Return();
    OK&=Disk.Chest==Secured.Chest&&Disk.Returns==1;
    OK&=!Run.Depart(0,true)&&Run.Depart(1150,true);
    auto Palace=Run.Start();
    const uint32 Replay=Run.Seed();
    const auto Room=CryptLayout::Make(Replay,1,0,1);
    OK&=Palace.PalaceSeed==1150&&Palace.TreasureEntry&&!Room.Boss&&Room.Treasure&&
        CryptLoot::Collect(Palace,Room.Seed,Room.Depth,Room.Index,Room.Boss,Room.Treasure)&&
        Palace.Carried.Iron==2&&Palace.Carried.Amber==1;
    Run.Return();
    OK&=Run.Depart(1150,true)&&Run.Seed()==Replay&&Run.Start().Serial!=Palace.Serial&&!Run.Secure(Palace);
    Palace.Serial=Run.Start().Serial;
    Palace.TreasureEntry=false;
    OK&=!Run.Secure(Palace);
    Palace.TreasureEntry=true;
    OK&=Run.Secure(Palace)&&!Run.Secure(Palace)&&Disk.Returns==2&&Disk.Receipt==Palace.Carried;
    Run.Return();
    OK&=Run.Depart(1150,false)&&Run.Seed()!=Replay;
    Run.Return();
    OK&=Run.Depart()&&Run.Seed()==uint32(Run.Start().Serial)&&!Run.Start().PalaceSeed;
    Run.Return();
    Report+=OK?TEXT("PASS crypt departure, loss, extraction retry and equipment\n"):
        TEXT("FAILED crypt departure, loss, extraction retry or equipment\n");
    return OK;
}
