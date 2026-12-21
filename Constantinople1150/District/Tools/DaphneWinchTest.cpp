// Standalone CPU test. From District, compile Tools/DaphneWinchTest.cpp as
// C++11 or newer. No map, engine, local profile or generated seed table.
#include "../Source/Regia/DaphneWinch.h"
#include <array>
#include <climits>
#include <cstdlib>
#include <iostream>
#include <set>

using DaphneWinch::FState;

static void Require(bool OK,unsigned Seed,const char* Check)
{
    if(OK)return;
    std::cerr<<"FAIL Daphne winch seed "<<Seed<<" at "<<Check<<"\n";
    std::exit(EXIT_FAILURE);
}

static int Mask(const FState& S)
{
    return int(S.Raised(0))+2*int(S.Raised(1))+4*int(S.Raised(2));
}

static int Load(const FState& S,int Bits)
{
    int Sum=0;
    for(int I=0;I<3;++I)if(Bits&(1<<I))Sum+=S.Weight[I];
    return Sum;
}

static void Balance(FState& S)
{
    for(int Count=0;!S.Solved()&&Count<3;++Count)
    {
        const int Lever=S.NextLever();
        Require(Lever>=0&&Lever<3,S.Seed,"pilot lever");
        if(S.Selected!=Lever)S.Move(Lever==(S.Selected+1)%3?1:-1);
        Require(S.Selected==Lever&&S.Toggle(),S.Seed,"pilot input");
    }
    Require(S.Solved()&&S.NextLever()==-1&&S.Selected==0&&S.Choice==-1,S.Seed,"recover to safe choice");
}

static void Exercise(unsigned Seed)
{
    using namespace DaphneWinch;
    FState Start(Seed);
    Require(Start.Seed==Seed&&Start.Selected==0&&Start.Total()==0&&!Start.Solved()&&
        Start.Choice==-1&&!Start.Choose()&&!Start.Move(0),Seed,"fresh puzzle");
    Require(!Start.Raised(-1)&&!Start.Raised(3)&&Start.Route(-1)==-1&&Start.Route(2)==-1&&
        Start.Cue(INT_MIN)==-1&&Start.Cue(INT_MAX)==-1,Seed,"invalid queries");
    Require(Start.Move(-1)&&Start.Selected==2&&Start.Move(1)&&Start.Selected==0,Seed,"wrap levers");
    Require(Start.Route(0)==Watchers&&Start.Route(1)==(Seed%2u?Coffer:Rack),Seed,"authored destinations");
    for(int I=0;I<2;++I)Require(Start.Cue(I)==0||Start.Cue(I)==1,Seed,"landmark");
    for(int W:Start.Weight)Require(W>=2&&W<=7,Seed,"lever label range");
    Require(Start.Goal>=5&&Start.Goal<=12&&Load(Start,7)<=16,Seed,"panel limits");

    // Find the answer independently of the generator and walk pilot.
    int Answer=-1;
    for(int Bits=0;Bits<8;++Bits)if(Load(Start,Bits)==Start.Goal)
    {
        Require(Answer==-1,Seed,"only one solution");
        Answer=Bits;
    }
    Require(Answer==3||Answer==5||Answer==6,Seed,"solution takes two levers");

    // Explore all reachable loads using only the ordinary inputs, including
    // the overloaded state reached by pulling the wrong lever first.
    FState Queue[8];
    bool Seen[8]={true};
    Queue[0]=Start;
    int Count=1;
    for(int Head=0;Head<Count;++Head)
    {
        const auto Here=Queue[Head];
        const int Bits=Mask(Here);
        Require(Here.Total()==Load(Here,Bits)&&Here.Solved()==(Bits==Answer),Seed,"visible total and latch");
        auto Pilot=Here;
        Balance(Pilot);
        Require(Mask(Pilot)==Answer,Seed,"pilot solves from every load");
        if(Here.Solved())continue;
        for(int Lever=0;Lever<3;++Lever)
        {
            auto Next=Here;
            Next.Move(Lever-Next.Selected);
            Require(Next.Selected==Lever&&!Next.Choose()&&Next.Toggle(),Seed,"toggle before choosing");
            const int After=Mask(Next);
            Require(After==(Bits^(1<<Lever)),Seed,"only the selected lever changes");
            if(!Seen[After])
            {
                Seen[After]=true;
                Queue[Count++]=Next;
            }
            if(!Next.Solved())Require(Next.Toggle()&&Mask(Next)==Bits,Seed,"reverse a mistake");
        }
    }
    Require(Count==8,Seed,"all eight loads reachable");

    for(int Index=0;Index<2;++Index)
    {
        auto S=Start;
        Balance(S);
        Require(!S.Toggle()&&S.Move(-1)&&S.Selected==1&&S.Move(1)&&S.Selected==0,Seed,"latch and wrap routes");
        if(Index==1)S.Move(1);
        Require(S.Choose()&&S.Choice==Index&&S.Route(S.Choice)==Start.Route(Index),Seed,"commit chosen route");
        Require(!S.Move(-1)&&!S.Toggle()&&!S.Choose()&&S.Choice==Index&&S.Solved(),Seed,"commit only once");
        S.Reset(Seed);
        Require(S.Seed==Seed&&!Mask(S)&&S.Choice==-1&&S.Selected==0&&S.Goal==Start.Goal,Seed,"replay after choice");
        for(int I=0;I<3;++I)Require(S.Weight[I]==Start.Weight[I],Seed,"same seed, same weights");
    }
}

int main()
{
    using namespace DaphneWinch;
    std::set<std::array<int,5>> Runs;
    for(unsigned Seed=0;Seed<216;++Seed)
    {
        Exercise(Seed);
        const FState S(Seed);
        Runs.insert({{S.Weight[0],S.Weight[1],S.Weight[2],S.Goal,S.Route(1)}});
    }
    Require(Runs.size()==216,0,"108 puzzles available with each southern route");
    for(unsigned Seed:{1150u,1151u,UINT_MAX-1,UINT_MAX})Exercise(Seed);
    FState A;
    Require(A.Seed==1150&&A.Weight[0]==3&&A.Weight[1]==6&&A.Weight[2]==5&&A.Goal==8&&
        A.Route(1)==Rack&&A.Cue(0)==1&&A.Cue(1)==0,1150,"plate and landmarks");
    A.Move(INT_MIN);A.Move(INT_MAX);
    Balance(A);
    A.Reset(1151);
    Require(!Mask(A)&&A.Weight[0]==5&&A.Weight[1]==7&&A.Weight[2]==4&&A.Goal==11&&
        A.Route(1)==Coffer&&A.Cue(0)==0&&A.Cue(1)==1,1151,"different replay");
    std::cout<<"PASS 108 winch puzzles x two southern routes, eight loads each, "
        "both commitments, seeds 1150 and 1151, unsigned limits\n";
}
