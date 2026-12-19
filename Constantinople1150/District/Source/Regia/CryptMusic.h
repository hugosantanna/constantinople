#pragma once

#include "CryptSound.h"
#include <cmath>

// "The thread below". An original score for the first chapter, not a
// reconstruction of a medieval performance. The D, E-flat, A figure
// returns from the skiff trailer. The underground reply reverses it. Seven
// pulses group as 3 + 2 + 2. Both live play and recording advance by
// samples, so irregular game ticks never retune or restart the players.
struct FCryptMusic
{
    void Update(const FCryptAudioState& Scene)
    {
        const int32 Next=FMath::Clamp(Scene.Step,0,8);
        if(Next!=Section)
        {
            Section=Next;
            Measure=Pulse=0;
            UntilPulse=Section==1?3600:7200;
            if(Section==0)Drain=3*Rate;
            Closing=false;
        }
        Speaking=Scene.Dialogue;
        Below=Scene.Underground;
        Uncovered=Scene.Revealed;
        const bool Close=Scene.Distance>0.f&&Scene.Distance<420.f;
        Pressure=Close&&(Scene.Action=="heavy"||Scene.Action=="bash")?1.f:Close?.42f:0.f;
        // Leave room for the in-world bell and the reader's answer. We
        // never double a gameplay sound or signal an enemy's next attack.
        if(Scene.Cue=="bell")Space=Rate*2;
        else if(Scene.Cue=="win"||Scene.Cue=="loss")Space=FMath::Max(Space,Rate);
        else if(Scene.Cue=="seal"||Scene.Cue=="resolve")Space=FMath::Max(Space,Rate/2);
        else if(Scene.Cue=="tag")Space=FMath::Max(Space,Rate/5);
    }

    // Additive 48 kHz stereo. No allocations, file access or game calls
    // from the render path. Only this instrument passes through Headroom.
    void Render(float& InOutLeft,float& InOutRight)
    {
        if(Section==0)
        {
            // Let the strings and reflections die while muted so that a
            // later visit does not recall part of the previous cadence.
            if(Drain<=0)return;
            --Drain;
        }
        else if((Space<=0||Measure>0||Pulse>0)&&UntilPulse--<=0)
        {
            // When a bell crosses into a new scene, leave its decay clear
            // before the first attack. Subsequent rests stay in time.
            PlayPulse();
        }
        if(Space>0)--Space;
        if(--UntilGesture<=0)
        {
            UntilGesture=240;
            BowGesture();
        }
        float Left=0.f,Right=0.f;
        for(FStringCourse& String:Courses)String.Add(Left,Right,Fingers);
        for(FSkin& Skin:Skins)Skin.Add(Left,Right,Fingers);
        const float First=Low.Next(Noise());
        const float Second=High.Next(Noise());
        Left+=1.10f*First+.70f*Second;
        Right+=.83f*First+1.22f*Second;
        const float RoomTarget=Below?.36f:.22f;
        Wet+=(RoomTarget-Wet)*.00015f;
        Room(Left,Right);
        // A short breath on the onset of a story cue. The voice bus
        // handles dialogue gain. Here the ensemble simply plays fewer notes.
        const float Aim=Section==0?0.f:Space>0?.39f:1.f;
        Gain+=(Aim-Gain)*(Aim<Gain?.0012f:.00018f);
        if(Aim==0.f&&Gain<.0000001f)Gain=0.f;
        InOutLeft+=Headroom(Left*Gain);
        InOutRight+=Headroom(Right*Gain);
    }

private:
    static constexpr int32 Rate=48000;
    static constexpr float Circle=6.28318530718f;
    static constexpr float D=146.832384f;
    int32 Section=0,Measure=0,Pulse=0,UntilPulse=0,UntilGesture=0,Space=0,Drain=0;
    bool Speaking=false,Below=false,Uncovered=false,Closing=false;
    float Pressure=0.f,Gain=0.f,Wet=.22f,Tempo=78.f,LowHz=D*.5f,HighHz=D*.75f;
    uint32 ScoreSeed=505051u,RosinSeed=11501219u,Fingers=46871u;

    static float Unit(uint32& State)
    {
        State^=State<<13;
        State^=State>>17;
        State^=State<<5;
        return float(State>>8)*(1.f/16777216.f);
    }
    float Noise(){return Unit(RosinSeed)*2.f-1.f;}
    float Human(float Lo,float Hi){return Lo+(Hi-Lo)*Unit(ScoreSeed);}
    static float Headroom(float X)
    {
        const float A=std::abs(X);
        if(A<=.115f)return X;
        const float Reduced=.115f+.058f*(A-.115f)/(.058f+A-.115f);
        return X<0.f?-Reduced:Reduced;
    }

    // A freely decaying mode. Complex rotation costs no trig calls in
    // the sample loop. Each course loses upper partials before the low ones.
    struct FMode
    {
        float X=0.f,Y=0.f,A=0.f,B=0.f;
        void Tune(float Hz,float Level,float Damping,float Phase)
        {
            const float Angle=Circle*Hz/Rate;
            const float Fall=std::exp(-Damping/Rate);
            A=Fall*std::cos(Angle);
            B=Fall*std::sin(Angle);
            X=Level*std::sin(Phase);
            Y=Level*std::cos(Phase);
        }
        float Next()
        {
            const float Old=X;
            X=A*Old+B*Y;
            Y=A*Y-B*Old;
            return Old;
        }
    };

    struct FStringCourse
    {
        FMode Partials[10];
        FMode Belly;
        int32 Life=0,Wait=0;
        float Pick=0.f,Left=0.f,Right=0.f,Stroke=0.f,Tip=0.f;
        void Add(float& L,float& R,uint32& Seed)
        {
            if(Life<=0)return;
            if(Wait>0){--Wait;return;}
            float Sum=0.f;
            for(FMode& Mode:Partials)Sum+=Mode.Next();
            // Brief scrape and a hollow soundboard response as the pick
            // leaves each string. Keep this noise out of the ringing tail.
            if(Life>Rate*2-3840)
            {
                Tip+=.50f*(Unit(Seed)*2.f-1.f-Tip);
                Sum+=Belly.Next()+Stroke*Tip;
                Stroke*=.9962f;
            }
            Pick+=.025f*(1.f-Pick);
            Sum*=Pick*(Life<1920?Life/1920.f:1.f);
            L+=Left*Sum;
            R+=Right*Sum;
            --Life;
        }
    };
    FStringCourse Courses[14];
    int32 Plucked=0;

    void Pluck(float Hz,float Strength,float Pan,int32 Offset=0)
    {
        // Two strings, one stroke. A different plectrum position changes
        // the nodal pattern. The return course follows the first by 5–10 ms.
        const float Position=Human(.13f,.23f);
        const float Tightness=Human(.82f,1.19f);
        for(int32 Side=0;Side<2;++Side)
        {
            FStringCourse& Course=Courses[Plucked];
            Plucked=(Plucked+1)%14;
            Course.Life=Rate*2;
            Course.Wait=Offset+int32(Human(0.f,120.f))+(Side?int32(Human(240.f,480.f)):0);
            Course.Pick=0.f;
            Course.Tip=0.f;
            Course.Stroke=Side?.21f:.34f;
            Course.Belly.Tune(Side?392.f:237.f,.19f,74.f,.16f);
            const float Level=Strength*(Side?.44f:.72f)*Human(.94f,1.06f);
            const float Place=Pan+(Side?.10f:-.10f);
            Course.Left=Level*std::sqrt(1.f-Place);
            Course.Right=Level*std::sqrt(1.f+Place);
            const float Fundamental=Hz*(Side?Human(.9979f,.9995f):Human(1.0002f,1.0012f));
            for(int32 N=1;N<=10;++N)
            {
                const float Harmonic=float(N);
                const float Frequency=Fundamental*Harmonic*(1.f+.000013f*Harmonic*Harmonic);
                const float Contact=std::sin(.5f*Circle*Position*Harmonic);
                const float Bridge=std::sin(1.38f*Harmonic+.19f);
                const float LevelN=Contact*Bridge*1.83f/(Harmonic*(1.f+.021f*Harmonic));
                const float Loss=2.5f+Tightness*Harmonic*(.21f+.093f*Harmonic);
                Course.Partials[N-1].Tune(Frequency,LevelN,Loss,Human(-.19f,.19f));
            }
        }
    }

    // The hair changes direction in a slow arc. Small independent shifts
    // in pitch, pressure and rasp keep a held fifth alive across bar lines.
    struct FBow
    {
        float Phase=0.f,Speed=0.f,Aim=0.f,Force=0.f,Sound=0.f;
        float Stroke=0.f,Vibrato=0.f,Drift=0.f,Grain=0.f;
        void Gesture(float Hz,float Level,float Pace,float Shake)
        {
            Stroke+=Pace;
            if(Stroke>=Circle)Stroke-=Circle;
            Vibrato+=.148f+.006f*Shake;
            if(Vibrato>=Circle)Vibrato-=Circle;
            Drift=.981f*Drift+.00028f*Shake;
            const float Motion=1.f+.0019f*std::sin(Vibrato)+Drift;
            Aim=Hz*Motion/Rate;
            if(Speed==0.f)Speed=Aim;
            Force=Level*(.53f+.47f*std::abs(std::sin(Stroke)));
        }
        static float Curve(float T)
        {
            const float S=8.f*T*(1.f-2.f*std::abs(T));
            return S+.225f*S*(std::abs(S)-1.f);
        }
        float Next(float Hair)
        {
            Speed+=(Aim-Speed)*.0015f;
            Phase+=Speed;
            if(Phase>=.5f)Phase-=1.f;
            const float Fundamental=Curve(Phase);
            const float TwiceCos=2.f*Curve(Phase<.25f?Phase+.25f:Phase-.75f);
            const float Two=Fundamental*TwiceCos;
            const float Three=Two*TwiceCos-Fundamental;
            const float Four=Three*TwiceCos-Two;
            const float Five=Four*TwiceCos-Three;
            const float Six=Five*TwiceCos-Four;
            Grain+=.112f*(Hair-Grain);
            Sound+=(Force-Sound)*.00022f;
            if(Force==0.f&&Sound<.0000001f)Sound=0.f;
            return Sound*(Fundamental+.42f*Two+.36f*Three+.185f*Four+
                          .165f*Five+.094f*Six+.19f*Grain*(.48f+Two));
        }
    };
    FBow Low,High;

    bool Fight() const{return Section==2||Section==4||Section==6;}
    void BowGesture()
    {
        float Body=Fight()?.022f:Below?.018f:.015f;
        if(Section==6)Body+=.003f+.0025f*Pressure;
        if(Section==1||Section==7)Body*=.76f;
        if(Section==0||(Section==8&&Measure>=3))Body=0.f;
        if(Speaking)Body*=.88f;
        Low.Gesture(LowHz,Body,.0062f,Noise());
        High.Gesture(HighHz*1.0009f,Body*(Speaking?.27f:.64f),.0047f,Noise());
    }

    struct FSkin
    {
        FMode Modes[7];
        FMode Slap;
        int32 Life=0,Delay=0;
        float Level=0.f,Contact=0.f,Friction=0.f,Fibre=0.f;
        void Add(float& L,float& R,uint32& Seed)
        {
            if(Life<=0)return;
            if(Delay>0){--Delay;return;}
            float Sum=0.f;
            for(FMode& Mode:Modes)Sum+=Mode.Next();
            if(Life>Rate-6000)
            {
                Fibre+=.39f*(Unit(Seed)*2.f-1.f-Fibre);
                Sum+=Slap.Next()+Friction*Fibre;
                Friction*=.99845f;
            }
            Contact+=.041f*(1.f-Contact);
            Sum*=Level*Contact*(Life<480?Life/480.f:1.f);
            L+=Sum*.94f;
            R+=Sum*1.045f;
            --Life;
        }
    };
    FSkin Skins[5];
    int32 Beaten=0;

    void Drum(bool Rim,float Level,int32 Offset=0)
    {
        // Membrane modes are inharmonic. The palm opens the centre,
        // a finger at the rim damps the bass and frees the higher modes.
        static constexpr float Modes[]={1.f,1.583f,2.13f,2.38f,2.72f,3.58f,5.06f};
        static constexpr float Weight[]={1.f,.61f,.36f,.24f,.21f,.136f,.15f};
        FSkin& Skin=Skins[Beaten];
        Beaten=(Beaten+1)%5;
        Skin.Life=Rate;
        Skin.Delay=Offset+int32(Human(0.f,280.f));
        Skin.Level=Level*Human(.89f,1.09f);
        Skin.Contact=0.f;
        Skin.Friction=Rim?.98f:.32f;
        Skin.Fibre=0.f;
        const float Root=Rim?Human(191.f,207.f):Human(74.f,77.f);
        Skin.Slap.Tune(Rim?1537.f:Root*1.23f,Rim?.41f:.59f,Rim?62.f:31.f,.13f);
        for(int32 Index=0;Index<7;++Index)
        {
            const float Loss=(Rim?14.f:6.8f)+(Rim?4.2f:1.6f)*Index;
            Skin.Modes[Index].Tune(Root*Modes[Index],Weight[Index],Loss,Human(-.25f,.32f));
        }
    }

    void PlayPulse()
    {
        const bool Battle=Fight();
        const bool Boss=Section==6;
        const int32 Bar=Measure%8;
        const int32 Cycle=(Measure/8)%4;
        const int32 Beat=Pulse;
        // A longer stay in a chamber passes through four statements:
        // theme, low strings, displaced answer, and a bar of breath.
        const bool Rest=Cycle==3&&(Bar==1||Bar==2||Bar==7);
        if(Beat==0)
        {
            static constexpr float Breath[]={0.f,-3.f,3.f,-1.f};
            const float TempoTarget=(Boss?103.f:Battle?90.f:Section==3?71.f:75.f)+Breath[Cycle];
            Tempo+=.49f*(TempoTarget-Tempo);
            // D pedal and open fifths. A shallow descent under the floor.
            static constexpr float Roots[]={1.f,1.f,.890899f,1.f,1.122462f,1.f,.890899f,1.f};
            const float Bass=Section==1||Section>=7?1.f:Roots[(Bar+2*Cycle)%8];
            LowHz=.5f*D*Bass;
            HighHz=Cycle==1&&Bar>=4?D*.5f:D*.75f*Bass;
        }
        UntilPulse=int32((30.f*Rate/Tempo)*Human(.987f,1.013f));
        const bool Clear=Space<=0&&!Speaking;
        if(Clear&&Section==8)
        {
            if(!Closing)
            {
                Closing=true;
                Pluck(D,.026f,-.1f);
                Pluck(D*1.5f,.020f,.18f,800);
                Pluck(D*2.f,.025f,-.26f,1950);
            }
        }
        else if(Clear&&!Rest)
        {
            const float Root=D*2.f,Near=Root*1.0594631f,Fifth=Root*1.5f;
            const bool Quiet=Section==1||Section==5||Section==7;
            const bool Reply=(Bar==2||Bar==6);
            const bool Play=Bar==0||Bar==4||(!Quiet&&Reply)||(Battle&&Bar==7);
            const int32 Pick=Beat-(Cycle==2?1:0);
            if(Play&&(Pick==0||Pick==2||Pick==3))
            {
                const bool Reverse=(Reply||(Below&&Bar==4))!=(Cycle==2);
                const float Pitch=Pick==2?Near:((Pick==0)!=Reverse?Root:Fifth);
                const float Strength=(Pick==2?.027f:.043f)*(Quiet?.62f:1.f);
                const float Register=Cycle==1?.5f:1.f;
                Pluck(Register*Pitch,Strength,Cycle==2?.33f:-.37f);
            }
            // A delayed octave answers the third statement, never under speech.
            if(Bar==6&&Beat==5)Pluck(Root,.021f,.33f,2450);
            if(!Quiet&&Bar==3&&Beat==2)Pluck(Fifth*.5f,.024f,-.14f);
            if(!Quiet&&Beat==0&&(!Play||Battle)&&!(Cycle==1&&Play))
                Pluck(LowHz*2.f,Battle?.035f:.025f,.29f);
            if((Battle||Uncovered)&&!Quiet&&(Beat==5||(Boss&&Beat==4&&Cycle!=2)))
                Pluck((Beat==4?LowHz:HighHz)*2.f,Beat==4?.022f:.029f,.26f);
            if(Battle)
            {
                const float Weight=(Boss?1.22f:1.f)*(1.f+.11f*Pressure);
                if(Beat==0)Drum(false,.037f*Weight);
                if(Beat==3&&(Boss||Bar!=3)&&Cycle!=1)Drum(true,.021f*Weight);
                if(Beat==5&&(Boss||Bar%2==0))Drum(false,.024f*Weight);
                if(Boss&&Beat==6&&Bar%2==1)
                {
                    Drum(true,.014f);
                    Drum(true,.010f,3990);
                }
            }
        }
        if(++Pulse==7)
        {
            Pulse=0;
            Measure=(Measure+1)%1048576;
            if(Section==8&&Measure>4)Measure=4;
        }
    }

    // Four short unequal returns. The orthogonal feedback matrix keeps
    // the left and right reflections distinct even on a single held note.
    template<int32 N>
    struct FReturn
    {
        float Data[N]={};
        float Damped=0.f;
        int32 Cursor=0;
        float Read()
        {
            Damped+=.37f*(Data[Cursor]-Damped);
            if(std::abs(Damped)<1.e-15f)Damped=0.f;
            return Damped;
        }
        void Write(float V)
        {
            Data[Cursor]=V;
            if(++Cursor==N)Cursor=0;
        }
    };
    FReturn<1291> West;
    FReturn<1559> East;
    FReturn<1861> North;
    FReturn<2137> South;
    void Room(float& L,float& R)
    {
        const float A=West.Read(),B=East.Read(),C=North.Read(),E=South.Read();
        const float Half=.5f*(A+B+C+E);
        const float Return=.66f+.47f*Wet;
        West.Write(.53f*L+Return*(Half-A));
        East.Write(.53f*R+Return*(Half-B));
        North.Write(-.36f*R+Return*(Half-C));
        South.Write(-.36f*L+Return*(Half-E));
        L+=Wet*(A-C+.34f*B);
        R+=Wet*(B-E+.34f*A);
    }
};
