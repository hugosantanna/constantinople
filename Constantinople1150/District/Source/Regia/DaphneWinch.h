#pragma once

// Optional expedition at the capstan in room 5. These are authored room IDs
// from Daphne1150.json. The city passages and both sanctuary releases stay open
// to their ordinary controls, regardless of the expedition choice.
namespace DaphneWinch
{
    enum : int { Watchers=3, Rack=6, Coffer=7 };

    struct FState
    {
        unsigned Seed;
        int Selected,Weight[3],Goal;
        int Choice; // -1 until committed, then the route index (0 or 1)

        FState():FState(1150u){}
        explicit FState(unsigned RunSeed){Reset(RunSeed);}

        void Reset(unsigned RunSeed)
        {
            Seed=RunSeed;
            Selected=0;
            Choice=-1;
            // The two smallest weights always outweigh the largest. Every
            // pair therefore makes a distinct goal unreachable by one lever.
            constexpr int Sets[][3]={
                {2,3,4},{2,4,5},{3,4,5},{3,4,6},{3,5,6},{4,5,7}
            };
            // Six sets, six permutations and three possible omitted levers.
            // A stride coprime to 108 visits each puzzle once. Offset alternate
            // cycles by one so each puzzle also occurs with both southern sites.
            const unsigned Roll=((Seed%108u)*61u+(Seed/108u)%2u)%108u;
            const int* Set=Sets[Roll%6u];
            const int Start=int(Roll/6u)%3;
            const int Step=1+int(Roll/18u)%2;
            const int Rest=int(Roll/36u);
            Goal=0;
            for(int I=0;I<3;++I)
            {
                Up[I]=false;
                Weight[I]=Set[(Start+Step*I)%3];
                if(I!=Rest)Goal+=Weight[I];
            }
        }

        bool Raised(int Index)const{return Index>=0&&Index<3&&Up[Index];}
        int Total()const
        {
            int Sum=0;
            for(int I=0;I<3;++I)if(Up[I])Sum+=Weight[I];
            return Sum;
        }
        bool Solved()const{return Total()==Goal;}

        // A wrong turn is reversible, even when the load exceeds the mark.
        // Reaching balance latches the drum and moves focus to the safe route.
        bool Toggle()
        {
            if(Choice!=-1||Solved()||Selected<0||Selected>=3)return false;
            Up[Selected]=!Up[Selected];
            if(Solved())Selected=0;
            return true;
        }

        bool Move(int Step)
        {
            const int Count=Solved()?2:3;
            if(Choice!=-1||Selected<0||Selected>=Count||Step%Count==0)return false;
            Selected=(Selected+Count+Step%Count)%Count;
            return true;
        }

        // The walk pilot reasons from the same visible numbers as the player.
        // Return a lever index, never an input that bypasses the controls.
        int NextLever()const
        {
            const int Rest=Weight[0]+Weight[1]+Weight[2]-Goal;
            for(int I=0;I<3;++I)
                if(Up[I]!=(Weight[I]!=Rest))return I;
            return -1;
        }

        // West goes directly to the Watchers. South reaches the Rack, then
        // the Coffer through the west passage. No new doorway is implied.
        int Route(int Index)const
        {
            if(Index==0)return Watchers;
            if(Index==1)return Seed%2u?Coffer:Rack;
            return -1;
        }

        // Two visible landmarks per site: coffin/statues, spears/bricks,
        // bands/lock. The panel supplies the corresponding translated text.
        int Cue(int Index)const
        {
            if(Index==0)return int((Seed^(Seed>>1))&1u);
            if(Index==1)return int((Seed^(Seed>>2)^1u)&1u);
            return -1;
        }

        bool Choose()
        {
            if(!Solved()||Choice!=-1||Route(Selected)<0)return false;
            Choice=Selected;
            return true;
        }

    private:
        bool Up[3];
    };
}
