#include "YardHUD.h"
#include "Yard.h"
#include "YardEffort.h"
#include "YardHunt.h"
#include "YardMenuPaint.h"
#include "YardMenuArt.h"
#include "YardMenu.h"
#include "IronHUD.h"

// The in-world display borrows the arsenal's bronze edges, enamel and
// legible book hand. The life, mana and stamina tracks read left to right.
// All event feedback uses the simulation clock, including a paused frame.
namespace RegiaYardDisplay
{
using namespace RegiaYardUI;

static const FTint Blood=Pigment(0xdf5141),Water=Pigment(0x4095ef),Leaf=Pigment(0x4fca92);
static const FTint Violet=Pigment(0xd0b8ff),Ice=Pigment(0x94e5ea);
static FTint Element(FName Id)
{
    if(Id=="mend")return Up;
    if(Id=="ward")return Azure;
    if(Id=="frost")return Ice;
    if(Id=="flame"||Id=="burn")return Rose;
    if(Id=="storm")return Violet;
    return Gold;
}

struct FPanel : FPaint
{
    const FTint Night=Fade(PanelTint(0x040c10,Ink),.91f);
    const FYard& Game;
    const FYardFighter& You;
    const FYardFighter& Foe;
    const float W,H,MidX;
    const bool PT;

    FPanel(AHUD& Owner,UCanvas& Canvas,const FYard& Yard,float K)
        :FPaint(Owner,Canvas,K,0,0),Game(Yard),You(Yard.Fighters[0]),Foe(Yard.Fighters[1]),
         W(Canvas.SizeX/K),H(Canvas.SizeY/K),MidX(.5f*W),PT(Yard.Portuguese){}

    FString T(const TCHAR* EN,const TCHAR* BR)const{return PT?BR:EN;}
    FString Title()const
    {
        if(Game.ChapterCombat)return T(TEXT("The Bell Below"),TEXT("O sino sob a igreja"));
        return T(TEXT("The Bronze Yard"),TEXT("Pátio de Bronze"));
    }
    FString Weapon(const FYardFighter& F)const
    {
        const auto* Item=Game.Items.Find(F.Weapon());
        return Item?Item->Name(PT):FString();
    }
    FString Trainer()const
    {
        if(Game.ChapterCombat)return Foe.ChapterSkin.IsNone()?T(TEXT("The bell keeper"),TEXT("O sineiro")):
            T(TEXT("Risen attendant"),TEXT("Servo redivivo"));
        if(const auto* Q=YardHunt::Find(Foe.Creature))return Q->Name(PT);
        if(Game.Profile.Mode=="dummy")return T(TEXT("Practice target"),TEXT("Alvo de treino"));
        const auto* Build=Game.Builds.Find(Foe.Build);
        const FString Name=T(TEXT("Leon"),TEXT("Leão"));
        return Build?Name+TEXT("   /   ")+Build->Name(PT):Name;
    }
    FString RangeText()const
    {
        FString S=FString::Printf(TEXT("%.1f m"),Game.Range*.01f);
        if(PT)S.ReplaceInline(TEXT("."),TEXT(","));
        return S;
    }
    static float Ratio(float Current,float Cap)
    {
        return FMath::Clamp(Current/FMath::Max(1.f,Cap),0.f,1.f);
    }
    static FString Amount(float N)
    {
        return FString::FromInt(FMath::Max(0,FMath::CeilToInt(N)));
    }

    void Halo(const FString& S,float X,float Y,float Size,FTint C,float Limit=0)
    {
        auto Shade=Night;Shade.A=C.A*.97f;
        Mid(S,X+1.f,Y+1.6f,Size,Shade,Limit);
        Mid(S,X-1.f,Y-.7f,Size,Shade,Limit);
        Mid(S,X,Y,Size,C,Limit);
    }

    void Gauge(float X,float Y,float Length,float Tall,FTint Color,float U,float Loss=0)
    {
        const float Covered=Length*FMath::Clamp(U,0.f,1.f);
        Plate(X-3,Y-3,Length+6,Tall+6,Edge,Night,3.f,1.f);
        if(Loss>0.f)Rect(X+Covered,Y,FMath::Min(Length-Covered,Loss*Length),Tall,Fade(Gold,.79f));
        if(Covered>.4f)
        {
            Gradient(X,Y,Covered,Tall,Mix(Color,Light,.16f),Mix(Color,Ink,.49f));
            Rect(X,Y,Covered,Tall*.24f,Fade(Ivory,.145f));
            Rect(X+Covered-1.f,Y,1.f,Tall,Fade(Ivory,.72f));
        }
        for(int32 I=1;I<4;++I)
            Line(X+.25f*I*Length,Y-1,X+.25f*I*Length,Y+Tall+1,Fade(Ink,.55f),1.2f);
    }

    float RecentLoss(int32 Side)const
    {
        float Lost=0;
        for(const auto& Event:Game.Events)
        {
            if(Event.Target!=Side||Event.Damage<=0)continue;
            if(Event.Kind!="impact"&&Event.Kind!="block"&&Event.Kind!="break")continue;
            const float Elapsed=Game.Clock-Event.Clock;
            if(Elapsed>=0&&Elapsed<.55f)
                Lost+=Event.Damage*(1.f-FMath::SmoothStep(.12f,.55f,Elapsed));
        }
        return Ratio(Lost,Game.Fighters[Side].Stats.HP);
    }

    void Effects(const FYardFighter& F,float X,float Y,bool Center)
    {
        struct FState {FName Id;const TCHAR* EN;const TCHAR* BR;FTint Hue;};
        static const FState Known[]={
            {"ward",TEXT("Ward"),TEXT("Égide"),Azure},{"burn",TEXT("Burn"),TEXT("Chamas"),Down},
            {"chill",TEXT("Chill"),TEXT("Frio"),Ice},{"shock",TEXT("Shock"),TEXT("Choque"),Violet},
            {"sunder",TEXT("Split"),TEXT("Fenda"),Rose},{"hush",TEXT("Mute"),TEXT("Mudo"),Violet},
            {"rime",TEXT("Rime"),TEXT("Gelo"),Ice}
        };
        if(Center)
            for(const auto& Row:Known)if(F.Effects.FindRef(Row.Id)>.001f)X-=47;
        for(const auto& Row:Known)
        {
            const float Time=F.Effects.FindRef(Row.Id);
            if(Time<=.001f)continue;
            Cut(X,Y-11,89,23,Night,Fade(Slate,.81f),4);
            Diamond(X+9,Y,3.2f,Row.Hue);
            Label(T(Row.EN,Row.BR),X+17,Y,15,Row.Hue,48);
            End(Amount(Time),X+82,Y,15,Ivory,15);
            X+=94;
        }
    }

    void Vitals()
    {
        const float X=32,Y=H-141;
        Gradient(0,H-193,479,193,Fade(Ink,0),Fade(Ink,.49f));
        Cut(X-13,Y-17,374,137,Fade(Ink,.8f),Fade(Night,.95f),8);
        Diamond(X,Y,6,Honey,1.55f);
        Diamond(X,Y,3,Ink,1.45f);
        Label(Weapon(You),X+16,Y,19,Ivory,229);
        End(RangeText(),X+347,Y,18,Gold,90);
        Rule(X,Y+16,346);
        const auto DrawRow=[&](const FString& Name,float At,float Value,float Cap,FTint Hue,bool Life)
        {
            const float U=Ratio(Value,Cap);
            const bool Low=U<(Life?.29f:.17f);
            Label(Name,X+1,At,17,Low?Light:Mist,68);
            const float Tall=Life?12.f:9.f;
            Gauge(X+74,At-Tall*.5f,206,Tall,Hue,U,Life?RecentLoss(0):0.f);
            if(Low)
            {
                Diamond(X+292,At,4.3f,Light,1.45f);
                Diamond(X+292,At,2.f,Hue,1.36f);
            }
            End(Amount(Value),X+345,At,Life?21.f:19.f,Low?Light:Ivory,45);
        };
        DrawRow(T(TEXT("Health"),TEXT("Vida")),Y+37,You.HP,You.Stats.HP,Blood,true);
        DrawRow(TEXT("Mana"),Y+65,You.Mana,You.Stats.Mana,Water,false);
        DrawRow(T(TEXT("Stamina"),TEXT("Vigor")),Y+92,You.Stamina,You.Stats.Stamina,Leaf,false);
        Effects(You,X-11,Y-37,false);
    }


    void Spells()
    {
        const float TopRow=H-138;
        for(int32 I=0;I<3;++I)
        {
            const float X=MidX+(I-1)*131;
            const FName Id=You.Spells.IsValidIndex(I)?You.Spells[I]:NAME_None;
            const auto* S=Game.Spells.Find(Id);
            const float Remaining=You.Cooldowns.FindRef(Id);
            const bool Active=S&&You.Action.Spell==Id&&!You.Action.Fired;
            const bool Empty=!S||You.Mana<S->Cost||Remaining>.001f;
            const auto Color=Empty?Smoke:Element(Id);
            Plate(X-60,TopRow,120,79,Active?Light:Edge,Fade(Ink,.87f),8,Active?2.f:1.f);
            if(Active)Gradient(X-55,TopRow+2,110,70,Fade(Color,.27f),Fade(Color,0));
            const float Y=TopRow+25;
            if(Game.UsingPad)DPad(*this,I,X-40,Y,Gold);
            else Mid(FString::FromInt(I+1),X-40,Y,21,Gold);
            Arc(X,Y,18,-90.f,270.f,Fade(Color,.46f),1.1f);
            if(Remaining>0.f&&S)
            {
                Arc(X,Y,18,-90,-90+360*(1-Ratio(Remaining,S->Cooldown)),Azure,2.15f);
                Mid(Amount(Remaining),X,Y,20,Ivory);
            }
            else if(S)
            {
                FMark(*this,X,Y,32.f).Spell(Id);
                if(Empty)Disk(X,Y,16.f,Fade(Ink,.48f),Fade(Ink,.49f));
            }
            else Diamond(X,Y,4,Smoke);
            if(S)End(Amount(S->Cost),X+52,Y,15,You.Mana<S->Cost?Down:Azure,26);
            Mid(S?S->Name(PT):T(TEXT("Empty"),TEXT("Livre")),X,TopRow+59,17,Empty?Mist:Ivory,108);
        }
        Cut(MidX-281,H-48,562,29,Fade(Ink,.71f),Fade(Ink,.92f),5);
        const bool Bow=You.Weapon()=="bow"||You.Weapon()=="longbow";
        if(Game.UsingPad)
        {
            const FString Attack=Bow?T(TEXT("Hold RT   Draw"),TEXT("Segure RT   Puxar")):
                T(TEXT("RT   Strike"),TEXT("RT   Golpe"));
            Mid(Attack+T(TEXT("     RB   Heavy     LT   Guard     LB   Bash     A   Dodge"),
                         TEXT("     RB   Forte     LT   Guarda     LB   Empurrar     A   Esquiva")),
                MidX,H-33,16,Ivory,540);
            return;
        }
        const FString Fast=Bow?T(TEXT("Hold Z   Draw"),TEXT("Segure Z   Puxar")):
            T(TEXT("Z   Strike"),TEXT("Z   Golpe"));
        Mid(Fast+T(TEXT("      C   Heavy      X   Guard      E   Bash      Space   Dodge"),
                   TEXT("      C   Forte      X   Guarda      E   Empurrar      Espaço   Esquiva")),
            MidX,H-33,16,Ivory,540);
    }

    void Potions()
    {
        const float X=W-304,Y=H-137;
        const float Remaining=You.Cooldowns.FindRef("flask");
        Cut(X-12,Y-5,297,123,Fade(Ink,.77f),Fade(Night,.91f),8);
        const FName Keys[]={"red","blue","green"};
        const TCHAR* Names[]={PT?TEXT("Vida"):TEXT("Health"),TEXT("Mana"),PT?TEXT("Vigor"):TEXT("Stamina")};
        for(int32 I=0;I<3;++I)
        {
            const int32 Count=You.Stock.FindRef(Keys[I]);
            const float U=X+43+I*93,V=Y+36;
            if(I>0)Line(U-46,Y+9,U-46,Y+71,Edge);
            if(!Game.UsingPad)Mid(FString::FromInt(4+I),U-27,V,19,Gold);
            else if(I==0)DPad(*this,3,U-30,V,Gold,21.f);
            else Mid(I==1?TEXT("X"):TEXT("B"),U-28,V,19,Gold);
            FMark(*this,U,V,43.f).Flask(Keys[I]);
            if(!Count||Remaining>0.f)Disk(U,V,20,Fade(Ink,.6f),Fade(Ink,.53f));
            Mid(FString::FromInt(Count),U+26,V,18,Count>0?Ivory:Smoke);
            Mid(Names[I],U,Y+67,15,Mist,86);
        }
        Rule(X,Y+85,272);
        // One timer gates all three flasks, even during a long spell.
        if(Remaining>0.f)
        {
            Cut(X+34,Y-44,205,32,Night,Fade(Slate,.81f),5);
            const FString Hold=T(TEXT("Next draught in "),TEXT("Próxima poção em "));
            Mid(Hold+Amount(Remaining)+TEXT(" s"),X+136,Y-28,16,Gold,190);
        }
        if(Game.ChapterCombat)Mid(Game.UsingPad?T(TEXT("Menu   Pause"),TEXT("Menu   Pausar")):
            T(TEXT("Esc   Pause"),TEXT("Esc   Pausar")),X+136,Y+101,15,Ivory,269);
        else Mid(Game.UsingPad?T(TEXT("View   Gear      Menu   Pause"),TEXT("View   Itens      Menu   Pausa")):
            T(TEXT("I   Gear      K   Talents      Esc   Pause"),TEXT("I   Itens      K   Talentos      Esc   Pausa")),
            X+136,Y+101,15,Ivory,269);
    }

    void TopLine()
    {
        Gradient(0,0,W,138,Fade(Night,.83f),Fade(Night,0));
        Label(Title(),31,31,24,Gold,278);
        const FString Mode=Game.Crossing()?T(TEXT("Crossing"),TEXT("Travessia")):
            Game.Hunting()?T(TEXT("Hunt"),TEXT("Caçada")):
            Game.Profile.Mode=="dummy"?T(TEXT("Target"),TEXT("Alvo")):
            Game.Profile.Mode=="drill"?T(TEXT("Drill"),TEXT("Exercício")):T(TEXT("Duel"),TEXT("Duelo"));
        const FString Round=T(TEXT("Round "),TEXT("Rodada "))+FString::Printf(TEXT("%d / %d"),
            Game.Round,FMath::Max(1,Game.ContestLength()));
        Label(Game.ChapterCombat?T(TEXT("Saint Thekla’s"),TEXT("Santa Tecla")):Mode+TEXT("    ·    ")+Round,31,58,17,Ivory,275);
        if(Game.Profile.Mode=="drill")
        {
            Cut(21,76,317,34,Night,Fade(Ink,.84f),5);
            Label(T(TEXT("Parry or dodge 5 strikes"),TEXT("Apare ou esquive de 5 golpes")),31,93,17,Ivory,241);
            End(FString::Printf(TEXT("%d / 5"),Game.Passes),326,93,18,Gold,48);
        }
        End(Game.Sound?T(TEXT("M   Sound on"),TEXT("M   Som ligado")):
            T(TEXT("M   Sound off"),TEXT("M   Som desligado")),W-31,31,17,Game.Sound?Ivory:Gold,220);
        if(Game.ChapterCombat)End(Game.UsingPad?T(TEXT("R3   Swap shoulder"),TEXT("R3   Trocar lado")):
            T(TEXT("P   PT       Q   Camera"),TEXT("P   EN       Q   Câmera")),W-31,57,16,Mist,308);
        else End(Game.UsingPad?T(TEXT("R3   Swap shoulder     L3   Exit"),TEXT("R3   Trocar lado     L3   Sair")):
            T(TEXT("P   PT     T   Light     Q   Camera     B   Exit"),TEXT("P   EN     T   Luz     Q   Câmera     B   Sair")),
            W-31,57,16,Mist,308);
        const float X=MidX-230;
        Halo(Trainer(),MidX,30,23,Ivory,355);
        Gauge(X,52,460,10,Blood,Ratio(Foe.HP,Foe.Stats.HP),RecentLoss(1));
        if(YardHunt::Guardian(Foe.Creature))
        {
            const bool Awoken=Foe.AwakenedAt>=0.f;
            const FTint Sigil=Foe.Creature=="lion"?Ice:Gold;
            const float Flare=Awoken?1.f-FMath::Clamp((Game.Clock-Foe.AwakenedAt)/.85f,0.f,1.f):0.f;
            Diamond(MidX,57,8+Flare*4,Ink);
            Diamond(MidX,57,6+Flare*4,Sigil);
            if(!Awoken)Diamond(MidX,57,4,Ink);
        }
        Gauge(X+49,72,362,4,Leaf,Ratio(Foe.Stamina,Foe.Stats.Stamina));
        Halo(Amount(Foe.HP),MidX+259,57,19,Ivory,42);
        const auto Seal=[&](float U,int32 Side)
        {
            Diamond(U,30,15,Fade(Brass,.8f));
            Diamond(U,30,13,Slate);
            Mid(FString::FromInt(Game.Score[Side]),U,30,16,Side?Rose:Gold,19);
        };
        if(!Game.ChapterCombat){Seal(X+9,0);Seal(X+451,1);}
        Effects(Foe,MidX,97,true);
    }

    static float Progress(const FYardAction& Action)
    {
        if(Action.Kind=="draw")return FMath::Clamp(Action.Progress,0.f,1.f);
        const float End=Action.Contact>0.f?Action.Contact:Action.Duration;
        return FMath::Clamp(Action.Elapsed/FMath::Max(.001f,End),0.f,1.f);
    }

    bool GuardBroke(const FYardFighter& F)const
    {
        for(int32 I=Game.Events.Num()-1;I>=0;--I)
        {
            const auto& Event=Game.Events[I];
            if(Game.Clock-Event.Clock>F.Action.Elapsed+.015f)break;
            if(Event.Target==F.Side&&Event.Kind=="break")return true;
        }
        return false;
    }

    FString Stagger(const FYardFighter& F)const
    {
        if(GuardBroke(F))return T(TEXT("Guard broken"),TEXT("Guarda rompida"));
        return T(TEXT("Off balance"),TEXT("Em desequilíbrio"));
    }

    void Tell()
    {
        const auto& A=Foe.Action;
        const auto K=A.Kind;
        const auto* Art=Game.Spells.Find(A.Spell);
        const bool Incoming=!A.Fired&&(K=="heavy"||K=="light"||K=="bash"||K=="attack"||
            K=="draw"||K=="shoot"||K=="charge"||K=="cast"||K=="fire");
        const bool Open=You.CounterTime>0;
        if(WardrobeBout()&&!Incoming&&WardrobeResponse(!Foe.Effects.IsEmpty()))return;
        FString S;
        FTint Color=Gold;
        if(Incoming)
        {
            if(Art)S=Art->Name(PT);
            else if(K=="heavy")S=T(TEXT("Heavy strike"),TEXT("Golpe forte"));
            else if(K=="bash")S=T(TEXT("Bash"),TEXT("Empurrão"));
            else if(Foe.Weapon()=="bow"||Foe.Weapon()=="crossbow"||Foe.Weapon()=="longbow")
                S=T(TEXT("Taking aim"),TEXT("Mirando"));
            else S=T(TEXT("Strike"),TEXT("Golpe"));
            Color=Art?Element(A.Spell):K=="heavy"?Down:Gold;
        }
        else if(Open){S=T(TEXT("Counter now"),TEXT("Contra-ataque"));Color=Up;}
        else if(K=="stagger"||K=="break"){S=Stagger(Foe);Color=Up;}
        else if(Foe.Guarding){S=T(TEXT("Guard up"),TEXT("Em guarda"));Color=Azure;}
        else if(K=="reload"){S=T(TEXT("Reloading"),TEXT("Rearmando"));Color=Up;}
        else return;

        // Keep an incoming tell in a single place even when Leon circles.
        // The two illuminated ends meet at the estimated contact instant.
        const bool Status=Foe.Effects.FindRef("ward")>0||Foe.Effects.FindRef("burn")>0||
            Foe.Effects.FindRef("chill")>0||Foe.Effects.FindRef("shock")>0||Foe.Effects.FindRef("sunder")>0;
        if(WardrobeBout()){WardrobeTell(S,Color,Incoming,Status||!Foe.Effects.IsEmpty());return;}
        const float Y=Status?131.f:104.f;
        const float Width=FMath::Max(124.f,Measure(S,18)+35.f);
        Cut(MidX-Width*.5f,Y-13,Width,27,Fade(Ink,.94f),Night,5);
        Mid(S,MidX,Y,18,Color,Width-20);
        if(!Incoming)return;
        const float U=Progress(A);
        for(int32 I:{-1,1})
        {
            const float D=153.f*I;
            Line(MidX,Y+18,MidX+D,Y+18,Fade(Ink,.92f),4.8f);
            Line(MidX+D,Y+18,MidX+D*(1-U),Y+18,Color,2.3f);
            Diamond(MidX+D*(1-U),Y+18,4.2f,Color);
        }
    }

    void Focus()
    {
        const auto& A=You.Action;
        const bool Bow=You.Weapon()=="bow"||You.Weapon()=="longbow"||You.Weapon()=="crossbow";
        const bool Draw=Bow&&(A.Kind=="draw"||A.Kind=="charge");
        const bool Waiting=A.Kind=="reload";
        const bool Cast=A.Kind=="cast"&&!A.Spell.IsNone()&&!A.Fired;
        const float Y=H-181.f;
        if(Draw||Cast||Waiting)
        {
            const float U=Progress(A);
            const auto* S=Game.Spells.Find(A.Spell);
            const auto Hue=Waiting?Mist:S?Element(A.Spell):Gold;
            const FString Name=Waiting?T(TEXT("Reload"),TEXT("Rearmando")):
                S?S->Name(PT):U>.98f?T(TEXT("Release"),TEXT("Soltar")):T(TEXT("Drawing"),TEXT("Puxando"));
            Cut(MidX-117,Y-16,234,47,Fade(Ink,.56f),Fade(Ink,.86f),6);
            Mid(Name,MidX,Y,18,Hue,210);
            Gauge(MidX-104,Y+16,208,5,Hue,U);
        }
        else if(!WardrobeBout()&&(You.Guarding||YardEffort::Recovering(You)))
        {
            const bool Open=!You.Guarding;
            const FString Text=Open?Stagger(You):
                You.GuardWindow>0.f?T(TEXT("Parry"),TEXT("Aparar")):T(TEXT("Guard"),TEXT("Guarda"));
            Cut(MidX-89,Y-15,178,31,Night,Fade(Slate,.81f),5);
            Mid(Text,MidX,Y,18,Open?Down:Azure,160);
            if(Folio::Polished()&&!Game.ChapterCombat&&Open&&A.Duration>0.f)
                Gauge(MidX-85,Y+14,170,3,Down,Ratio(A.Elapsed,A.Duration));
        }
        if(!Bow||Foe.HP<=0)return;
        // The bow is target locked. Place the mark on the opponent's
        // breastbone even with a shoulder offset or a wide aspect ratio.
        const auto At=Hud.Project(Foe.Feet+FVector(0.,0.,119.));
        if(At.Z<=0.)return;
        const float U=float(At.X)/Scale,V=float(At.Y)/Scale;
        if(U<36.f||U>W-36.f||V<165||V>H-165)return;
        const float R=Draw?32.f-15.f*Progress(A):21.f;
        const FTint Hue=Draw?Gold:Ivory;
        for(int32 I=0;I<4;++I)
        {
            const float Angle=90.f*I;
            Arc(U,V,R,Angle-18,Angle+18,Fade(Ink,.86f),4.f,7);
            Arc(U,V,R,Angle-18,Angle+18,Hue,1.7f,7);
        }
        Diamond(U,V,2.2f,Hue);
    }

    void Hits()
    {
        int32 Count[2]={0,0};
        bool Caption=false,EdgeShown=false;
        for(int32 I=Game.Events.Num()-1;I>=0;--I)
        {
            const auto& E=Game.Events[I];
            const float Age=Game.Clock-E.Clock;
            if(Age<0.f||Age>.94f)continue;
            const int32 Side=E.Kind=="heal"||E.Kind=="drink"?E.Actor:E.Target;
            if(Side<0||Side>1)continue;
            const float Opacity=1.f-FMath::SmoothStep(.49f,.92f,Age);
            const bool Impact=E.Kind=="impact"||E.Kind=="break"||(E.Kind=="block"&&E.Damage>0.f);
            if(Impact&&Side==0&&Age<.28f&&!EdgeShown)
            {
                EdgeShown=true;
                const float K=.31f*(1.f-Age/.28f);
                const bool LeftSide=E.Pan<0.f;
                Gradient(0,0,W*.132f,H,Fade(Blood,K*(LeftSide?1.f:.42f)),Fade(Blood,0),true);
                Gradient(W*.868f,0,W*.132f,H,Fade(Blood,0),Fade(Blood,K*(LeftSide?.42f:1.f)),true);
            }
            if(Impact||E.Kind=="heal")
            {
                if(E.Damage==0.f||Count[Side]>=3)continue;
                const auto Point=Hud.Project(Game.Fighters[Side].Feet+FVector(0.,0.,165.));
                const float Fall=Age/.94f;
                const bool Valid=Point.Z>0&&Point.X>0&&Point.X<Surface.SizeX;
                const float X=Valid?float(Point.X)/Scale:MidX;
                const float Y=Valid?float(Point.Y)/Scale:H*.56f;
                const float U=FMath::Clamp(X+(Side?1.f:-1.f)*(49.f+Fall*32.f),57.f,W-57.f);
                const float V=FMath::Clamp(Y-57.f*Fall-Count[Side]*30.f,153.f,H-223.f);
                const auto Hue=E.Kind=="heal"?Up:!Side?Down:E.Critical?Gold:Ivory;
                const float Magnitude=FMath::Abs(E.Damage);
                const FString Rounded=Magnitude<.5f?FString(TEXT("<1")):
                    FString::FromInt(FMath::Max(1,FMath::RoundToInt(Magnitude)));
                const FString Number=(E.Kind=="heal"?FString(TEXT("+")):FString(TEXT("-")))+Rounded;
                const float Size=(E.Critical?36.f:27.f)*(1.f+.25f*(1.f-FMath::SmoothStep(0.f,.19f,Age)));
                Halo(Number,U,V,Size,Fade(Hue,Opacity),108);
                if(E.Critical)Halo(T(TEXT("Critical"),TEXT("Crítico")),U,V-26,17,Fade(Hue,Opacity),112);
                ++Count[Side];
            }
            if(Caption||Game.Feedback>0.f||Age>.75f)continue;
            // The fighter's state is already printed on the correct side.
            // Preserve damage, edge flashes and distinct combat events.
            if(WardrobeBout()&&(E.Kind=="break"||(E.Kind=="parry"&&E.Target==0)))continue;
            FString LineText;
            FTint Tone=Ivory;
            if(E.Kind=="block")LineText=T(TEXT("Blocked"),TEXT("Bloqueio"));
            else if(E.Kind=="parry")
            {
                LineText=E.Target?(Game.Hunting()?T(TEXT("Deflected"),TEXT("Desviado")):T(TEXT("Leon parried"),TEXT("Leão aparou"))):T(TEXT("Parry"),TEXT("Aparou"));
                Tone=E.Target?Down:Up;
            }
            else if(E.Kind=="break")
            {
                // Impact and damage have already been drawn. Keep a single
                // warning while the live action owns the recovery prompt.
                if(Folio::Polished()&&!Game.ChapterCombat)
                {
                    const auto& F=Game.Fighters[Side];
                    const bool Showing=Side==0?!You.Guarding:You.CounterTime<=0.f;
                    if(Showing&&(F.Action.Kind=="stagger"||F.Action.Kind=="break")&&
                        Age<=F.Action.Elapsed+.015f)continue;
                }
                LineText=T(TEXT("Guard broken"),TEXT("Guarda rompida"));Tone=E.Target?Gold:Down;
            }
            else if(E.Kind=="miss"&&E.Actor==0)LineText=T(TEXT("Miss"),TEXT("Errou"));
            else if(E.Kind=="out"&&E.Actor==0)
            {
                LineText=E.Resource=="mana"?T(TEXT("Low mana"),TEXT("Pouca mana")):
                    E.Resource=="stamina"?T(TEXT("Low stamina"),TEXT("Pouco vigor")):
                    E.Resource=="cooldown"?T(TEXT("Spell recovering"),TEXT("Feitiço em recarga")):
                    E.Resource=="health"?T(TEXT("Full health"),TEXT("Vida cheia")):
                    T(TEXT("Unavailable"),TEXT("Indisponível"));
                if(You.Stock.Contains(E.Resource))
                {
                    const bool Full=E.Resource=="red"?You.HP>=You.Stats.HP:
                        E.Resource=="blue"?You.Mana>=You.Stats.Mana:You.Stamina>=You.Stats.Stamina;
                    if(!You.Stock.FindRef(E.Resource))LineText=T(TEXT("No potions left"),TEXT("Poção esgotada"));
                    else if(Full)LineText=E.Resource=="red"?T(TEXT("Full health"),TEXT("Vida cheia")):
                        E.Resource=="blue"?T(TEXT("Full mana"),TEXT("Mana cheia")):
                        T(TEXT("Full stamina"),TEXT("Vigor cheio"));
                    else LineText=T(TEXT("Wait before drinking"),TEXT("Aguarde para beber"));
                }
                Tone=Down;
            }
            if(LineText.IsEmpty())continue;
            Caption=true;
            Halo(LineText,MidX,H-230,22,Fade(Tone,Opacity),325);
        }
        if(Game.Feedback>0.f&&!Game.Notice.IsEmpty())
            Halo(Game.Notice,MidX,H-230,21,Ivory,542);
    }

    void ChapterReady()
    {
        // Each encounter resets Clock. Use its own interval for both the
        // first rise and the shorter handoff to the next attendant.
        const float Remaining=FMath::Max(0.f,Game.Countdown);
        const float Fraction=Remaining/FMath::Max(.001f,Remaining+Game.Clock);
        FString Time=FString::Printf(TEXT("%.1f s"),FMath::Max(.1f,Remaining));
        if(PT)Time.ReplaceInline(TEXT("."),TEXT(","));

        // The enemy tell takes over this lane as soon as combat starts.
        // The label stays still while the right-aligned time changes.
        const float Y=Foe.Effects.Num()>0?132.f:104.f;
        Plate(MidX-100,Y-18,200,42,Brass,Night,7);
        Label(T(TEXT("Fight in"),TEXT("Combate em")),MidX-84,Y,19,Ivory,111);
        End(Time,MidX+84,Y,22,Gold,52);
        const float Tip=MidX-84+168.f*Fraction;
        Rect(MidX-84,Y+14,168,2.5f,Fade(Brass,.49f));
        Rect(MidX-84,Y+14,168.f*Fraction,2.5f,Gold);
        Diamond(Tip,Y+15.25f,3.4f,Light);
    }

    void RoundBanner()
    {
        const bool Ready=Game.Phase=="ready";
        if(WardrobeBout()&&(Game.Profile.Mode=="dummy"||Game.Profile.Mode=="drill"))
        {
            const auto Activity=Game.Profile.Mode=="dummy"?T(TEXT("Free practice"),TEXT("Prática livre")):
                T(TEXT("Defence drill"),TEXT("Treino de defesa"));
            Halo(Ready?Activity:T(TEXT("Drill complete"),TEXT("Exercício concluído")),MidX,.31f*H,28,Ivory,410);
            if(Ready)Halo(Amount(Game.Countdown),MidX,.31f*H+46,37,Gold);
            return;
        }
        const bool Practice=Folio::Polished()&&(Game.Profile.Mode=="drill"||Game.Profile.Mode=="dummy");
        const FString Heading=Practice?(Game.Profile.Mode=="dummy"?T(TEXT("Free practice"),TEXT("Prática livre")):
            T(TEXT("Parry or dodge"),TEXT("Apare ou esquive"))):Ready&&Game.Crossing()?Trainer():
            Game.Crossing()&&Game.Round==1&&Game.Winner==0?T(TEXT("One remains"),TEXT("Falta um")):Ready?
            T(TEXT("Round "),TEXT("Rodada "))+FString::FromInt(Game.Round):
            Game.Winner==0?T(TEXT("Round won"),TEXT("Rodada vencida")):
            Game.Winner==1?T(TEXT("Round lost"),TEXT("Rodada perdida")):T(TEXT("Draw"),TEXT("Empate"));
        const FString Mark=Ready?Amount(Game.Countdown):Practice?
            (Game.Profile.Mode=="drill"?FString::Printf(TEXT("%d / 5"),Game.Passes):FString()):
            FString::Printf(TEXT("%d     /     %d"),Game.Score[0],Game.Score[1]);
        const float Y=.34f*H;
        Gradient(MidX-269,Y-35,269,110,Fade(Ink,0),Fade(Ink,.89f),true);
        Gradient(MidX,Y-35,269,110,Fade(Ink,.89f),Fade(Ink,0),true);
        Mid(Heading,MidX,Y-9,23,Gold,295);
        Mid(Mark,MidX,Y+29,39,Ivory);
        FlowerRule(MidX-154,Y+63,308);
    }

    FString Coaching()const
    {
        if(const auto* Q=YardHunt::Find(Foe.Creature))
        {
            if(Game.Winner!=0)return Q->Hint(PT);
            if(Game.Crossing())return T(TEXT("The second ticket is hers. The Keeper goes home too."),
                TEXT("O outro bilhete é dela. A Guardiã também volta para casa."));
            if(Game.Profile.Owned.Contains("fare")&&!You.Owned.Contains("fare"))
                return T(TEXT("The clasp opens. A child sails home. Equip the Fare seal."),
                    TEXT("A coroa se encaixa. A menina volta para casa. Equipe o selo da passagem."));
            return Q->Clue(PT);
        }
        if(Game.LeonCue()==FYard::ELeonCue::Admission)
        {
            if(Game.Profile.Mode=="drill")
                return T(TEXT("Leon   “Five clean. I took the last sack to the well.”"),
                    TEXT("Leão   “Cinco defesas. Levei o último saco até o poço.”"));
            return T(TEXT("Leon   “I yield. I took the twelfth sack. The families had no bread.”"),
                TEXT("Leão   “Eu me rendo. Peguei o 12º saco. Faltava pão às famílias.”"));
        }
        const auto& R=Game.Record[0];
        if(Game.Profile.Mode=="drill"&&Game.Passes>=5)
            return T(TEXT("Five clean defences. Try the same timing in a duel."),
                TEXT("Cinco defesas. Repita o mesmo ritmo num duelo."));
        if(R.Broken)
            return T(TEXT("Your guard broke. Lower it between blows to recover stamina."),
                TEXT("Sua guarda cedeu. Baixe a guarda entre os golpes para recuperar o vigor."));
        if(R.Deflected>=2&&Game.Items.FindChecked(You.Weapon()).Family!="bow")
            return T(TEXT("Leon is reading your rhythm. Delay the next swing or use a bash."),
                TEXT("Leão já pegou seu ritmo. Atrase o golpe ou dê um empurrão."));
        if(R.Exhausted)
            return T(TEXT("You ran short of stamina. Leave enough for a last dodge."),
                TEXT("Faltou vigor. Guarde uma reserva para a última esquiva."));
        if(R.Missed>R.Landed&&Game.Items.FindChecked(You.Weapon()).Family=="bow")
            return T(TEXT("Most shots missed. Release as Leon finishes his sidestep."),
                TEXT("Vários tiros erraram. Dispare quando Leão terminar o passo lateral."));
        if(R.Missed>R.Landed)
            return T(TEXT("Most attacks missed. Let Leon close the gap before you strike."),
                TEXT("Vários golpes erraram. Deixe Leão chegar mais perto antes de atacar."));
        if(R.Parried&&You.Has("riposte"))
            return T(TEXT("You found the parry. Counter within two seconds for extra damage."),
                TEXT("Você aparou o golpe. Contra-ataque em dois segundos para causar mais dano."));
        if(R.Blocked>=2&&!R.Parried)
            return T(TEXT("Try guarding later. Catch the blade just before contact."),
                TEXT("Tente erguer a guarda mais tarde, pouco antes do impacto."));
        if(Game.Record[1].Damage>0&&Game.Items.FindChecked(Foe.Weapon()).Family=="bow")
            return T(TEXT("Step across the line of fire as Leon releases the string."),
                TEXT("Dê um passo de lado quando Leão soltar a corda."));
        if(Game.Record[1].Damage==0&&R.Landed)
            return T(TEXT("Untouched. Try that opening against a different build."),
                TEXT("Sem sofrer dano. Experimente a mesma abertura contra outra classe."));
        return T(TEXT("Watch the weapon hand. Raise your guard at the last moment."),
            TEXT("Observe a mão da arma. Levante a guarda no último instante."));
    }

    void ReviewLine(float Y)
    {
        const auto& R=Game.Record[0];
        const int32 Attempts=R.Landed+R.Missed+R.Deflected;
        auto Column=[&](int32 Index,const FString& Name,const FString& Value,FTint Color)
        {
            const float X=MidX+float(Index-2)*126;
            if(Index>0)Line(X-63,Y-23,X-63,Y+20,Fade(Brass,.37f));
            Mid(Name,X,Y-16,16,Mist,120);
            Mid(Value,X,Y+10,25,Color,120);
        };
        Column(0,T(TEXT("Fight time"),TEXT("Tempo em luta")),
            FString::Printf(TEXT("%d:%02d"),int32(Game.FightSeconds)/60,int32(Game.FightSeconds)%60),Ivory);
        Column(1,T(TEXT("Hits"),TEXT("Acertos")),FString::Printf(TEXT("%d / %d"),R.Landed,Attempts),Gold);
        Column(2,T(TEXT("Dealt"),TEXT("Dano causado")),FString::FromInt(FMath::RoundToInt(R.Damage)),Up);
        Column(3,T(TEXT("Taken"),TEXT("Dano sofrido")),FString::FromInt(FMath::RoundToInt(Game.Record[1].Damage)),Rose);
        Column(4,T(TEXT("Parries"),TEXT("Aparadas")),FString::FromInt(R.Parried),Ivory);
    }

#include "FolioBout.inl"
    void Curtain()
    {
        // Match the journal and equipment sheets without adding font measurement to combat.
        UseGuideType(WardrobeBout()||(Folio::Polished()&&!Game.ChapterCombat));
        const bool Pause=Game.Page=="pause";
        const bool Won=Game.Winner==0;
        const bool WrongMode=Pause&&(Game.Profile.Mode=="dummy"||Game.Hunting())&&
            !(Game.HasNext&&(Game.NextBuild.Mode=="duel"||Game.NextBuild.Mode=="drill"))&&
            Game.LeonCue()==FYard::ELeonCue::Trial;
        if(WardrobeBout()){WardrobePage(Pause,WrongMode);return;}
        if(Folio::On()){BoutPage(Pause,WrongMode);return;}
        const bool Review=!Pause||Game.FightSeconds>0||WrongMode;
        const float Extra=Review?(Pause&&!WrongMode?85.f:123.f):0.f;
        const float X=MidX-331,Y=(H-370-Extra)*.5f;
        const auto Tint=Pause?Gold:Won?Up:Down;
        Rect(0,0,W,H,Fade(Ink,.45f));
        Plate(X,Y,662,370+Extra,Brass,Fade(Ink,.93f),19,1.45f);
        FlowerRule(X+61,Y+29,540);
        Mid(Title(),MidX,Y+60,20,Gold);
        const FString Heading=Pause?T(TEXT("Paused"),TEXT("Em pausa")):
            Game.Winner<0?T(TEXT("Draw"),TEXT("Empate")):Won?T(TEXT("Victory"),TEXT("Vitória")):
            T(TEXT("Defeat"),TEXT("Derrota"));
        Mid(Heading,MidX,Y+102,44,Ivory);
        const FString Score=FString::Printf(TEXT("%d    /    %d"),Game.Score[0],Game.Score[1]);
        Mid(Score,MidX,Y+153,28,Tint);
        End(Weapon(You),MidX-80,Y+153,19,Ivory,216);
        Label(Trainer(),MidX+80,Y+153,19,Ivory,216);
        FString Note;
        if(Pause)Note=Game.UsingPad?T(TEXT("Menu   Resume the bout"),TEXT("Menu   Retomar o combate")):
            T(TEXT("Esc   Resume the bout"),TEXT("Esc   Retomar o combate"));
        else if(Won&&Game.WonCoins>0)
            Note=T(TEXT("Purse   +"),TEXT("Recompensa   +"))+FString::FromInt(Game.WonCoins)+
                T(TEXT(" coins"),TEXT(" moedas"));
        else if(Game.Profile.Mode=="drill")Note=T(TEXT("Drill complete"),TEXT("Treino concluído"));
        else Note=Game.Difficulties.FindChecked(Game.Profile.Difficulty).Name(PT);
        if(!Pause&&Won&&Game.Hunting())Note+=T(TEXT("    /    Seals   "),TEXT("    /    Selos   "))+
            FString::FromInt(Game.Seals.Num())+TEXT(" / ")+FString::FromInt(YardHunt::All().Num());
        Mid(Note,MidX,Y+204,21,Pause?Gold:Mist,598);
        Rule(X+35,Y+235,592);
        if(Review)
        {
            ReviewLine(Y+278);
            if(!Pause)Mid(Coaching(),MidX,Y+328,18.5f,Ivory,606);
            else if(WrongMode)
                Mid(Game.UsingPad?T(TEXT("Blue Knot   ·   View then LB for Training. Pick Duel or Drill."),
                    TEXT("Nó azul   ·   View e LB para Treino. Escolha Duelo ou Exercício.")):
                    T(TEXT("Blue Knot   ·   I then 4 for Training. Pick Duel or Drill."),
                    TEXT("Nó azul   ·   I e 4 para Treino. Escolha Duelo ou Exercício.")),MidX,Y+328,18.5f,Gold,606);
            Rule(X+35,Y+235+Extra,592);
        }
        const float Footer=Y+Extra;
        Mid(Game.UsingPad?T(TEXT("A   New bout"),TEXT("A   Novo combate")):
            T(TEXT("Enter   New bout"),TEXT("Enter   Novo combate")),MidX,Footer+264,24,Light);
        Mid(Game.UsingPad?T(TEXT("View   Equipment      Click left stick   Return to the city"),
            TEXT("View   Equipamento      Aperte o analógico esquerdo para voltar à cidade")):
            T(TEXT("I   Equipment      K   Talents      B   Return to the city"),
              TEXT("I   Equipamento      K   Talentos      B   Voltar à cidade")),MidX,Footer+305,19,Ivory,612);
        Mid(PT?TEXT("P   English"):TEXT("P   Português"),MidX,Footer+340,16,Mist);
    }

#include "IronArena.inl"
#include "WardrobeArena.inl"
    void Paint()
    {
        if(Game.Page=="pause"||Game.Page=="result"){Curtain();Flush();return;}
        if(Game.Page!="arena")return;
        if(WardrobeBout())WardrobeFight();
        else if(Folio::Iron())IronArena();
        else
        {
            TopLine();
            Vitals();
            Spells();
            Potions();
        }
        if(Game.Phase=="fight"){Tell();Focus();Hits();}
        else if(Game.ChapterCombat&&Game.Phase=="ready")ChapterReady();
        else if(!Game.ChapterCombat&&(Game.Phase=="ready"||Game.Phase=="finish"))RoundBanner();
        Flush();
    }
};
}

void FYardHUD::Draw(AHUD& HUD,UCanvas& Canvas,const FYard& Game)
{
    if(!GEngine||Canvas.SizeX<2||Canvas.SizeY<2||!GEngine->GetMediumFont())return;
    const bool Folio=RegiaInterface::FolioActive();
    const bool Book=Folio&&(Game.Page=="pause"||Game.Page=="result");
    const float K=Book?FolioBout::FLayout(Canvas.SizeX,Canvas.SizeY).Unit:
        FMath::Min(Canvas.SizeX/(RegiaInterface::IronActive()?1160.f:1410.f),Canvas.SizeY/855.f);
    RegiaYardDisplay::FPanel(HUD,Canvas,Game,K).Paint();
}
