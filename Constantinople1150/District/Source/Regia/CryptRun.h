#pragma once
#include "CryptLoot.h"

// A single writer shared by the loft and the current vault. The vault keeps
// the live satchel. Nothing in a practice FYard has access to this object.
struct FCryptRun
{
    using FWrite=TFunction<bool(FCryptProfile&)>;
    FCryptRun(const FCryptProfile& Profile,FWrite Save)
        : Home(Profile),Write(MoveTemp(Save)) {}

    // Initialise the existing resident slots exactly once, without starting
    // an expedition, spending a serial or awarding anything for travel.
    bool ArriveHome()
    {
        if(Away())return false;
        if(Home.Revision!=0)return true;
        auto First=Home;
        return Commit(First);
    }
    const FCryptProfile& Read()const{return Home;}
    bool Depart(uint32 PalaceSeed=0,bool TreasureEntry=false);
    bool Secure(const FCryptSatchel& Pack);
    bool Change(int32 Weapon,bool Improve);
    bool Away()const{return Ticket.Serial!=0;}
    bool Secured()const{return Away()&&Home.LastDeposit==Ticket.Serial;}
    void Return(){Ticket={};}
    const FCryptSatchel& Start()const{return Ticket;}
    uint32 Seed()const{return Ticket.LayoutSeed();}
    static bool Verify(FString& Report);

private:
    FCryptProfile Home;
    FCryptSatchel Ticket;
    FWrite Write;
    bool Commit(FCryptProfile& Change);
};
