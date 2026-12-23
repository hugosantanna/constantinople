#include "DelveHUD.h"
#include "DelveView.h"
#include "CryptLayout.h"
#include "CryptChoice.h"
#include "CryptLoot.h"
#include "CryptThreats.h"
#include "YardHunt.h"
#include "YardMenuArt.h"
#include "Folio.h"
#include "IronHUD.h"

// Screen furniture only. Projected bars, targets and impacts live in DelveMarks.
namespace DelveHUD
{
using namespace RegiaYardUI;

// Coordinates are logical pixels. Both the pointer and painter reconstruct
// these boxes from the current viewport, including the four clipped corners.
struct FRegion
{
    float X=0,Y=0,Wide=0,Tall=0,Corner=6;
    float CX()const{return X+Wide*.5f;}
    float CY()const{return Y+Tall*.5f;}
    bool Has(float U,float V)const
    {
        if(U<X||V<Y||U>=X+Wide||V>=Y+Tall)return false;
        if(Folio::Iron())return true;
        const float Bevel=FMath::Min(Corner*CornerScale,.5f*FMath::Min(Wide,Tall));
        return FMath::Min(U-X,X+Wide-U)+FMath::Min(V-Y,Y+Tall-V)>=Bevel;
    }
};

// Five actions in the centre. Only the three spells and the draught are
// clickable. The weapon is an indicator for world-space attacks, not a
// screen target. Keep the help key outside the two resource gauges.
struct FIronRail
{
    const float Mid,Step,Y,Tall,Radius,Reach,Room;
    FIronRail(float W,float H,bool Compact)
        :Mid(W*.5f),Step(FMath::Min(Compact?78.f:100.f,(W-426.f)*.2f)),
         Y(H-(Compact?86.f:121.f)),Tall(Compact?68.f:91.f),
         Radius(Compact?43.f:51.f),Reach(2.5f*Step+Radius+11.f),
         Room(FMath::Min(Mid-Reach-Radius-21.f,190.f)){}
    FRegion Slot(int32 I)const{return {Mid+(I-2.5f)*Step+2,Y,Step-4,Tall,0};}
    FRegion HelpAt()const
    {
        const float Wide=FMath::Min(Room-3,106.f);
        return {2*Mid-Wide-12,Y+Tall-29,Wide,31,0};
    }
};

struct FLayout
{
    enum { Previous,Next,Mode,Go,Help,Language,City,FirstSpell,SecondSpell,ThirdSpell,Flask,Count };
    FRegion Buttons[Count]{};
    const bool Narrow;
    const float K,W,H,PageW,PageX,SummaryY,LoadoutY,HelpW,HelpX,HelpY,First,Pitch,ActionX,ActionY;

    static FName Key(int32 I)
    {
        static const FName Ids[]={"previous","next","mode","go","help","lang","city","slot1","slot2","slot3","red"};
        static_assert(UE_ARRAY_COUNT(Ids)==Count);
        return Ids[I];
    }
    FRegion Cell(int32 I)const
    {
        const float X=ActionX+9+(Narrow?0:188*(I%2)),Y=ActionY+5+36*(Narrow?I:I/2);
        return {X,Y,Narrow?221.f:180.f,34};
    }
    FRegion Route(int32 Station)const
    {
        const float Span=FMath::Min(410.f,(W-60)/3),Tall=RouteHeight(Narrow);
        const int32 Lane=Station==1?-1:Station==2?1:0;
        return {(W-Span)*.5f+Lane*(Span+12),H-18-Tall,Span,Tall,12};
    }
    FLayout(const FDelveView& V,int32 Width,int32 Height):
        Narrow(Width<Height*1.28f),
        K(FMath::Min(Width/(Narrow?756.f:1160.f),Height/(Narrow?1000.f:760.f))),
        W(Width/K),H(Height/K),PageW(Narrow?FMath::Min(W-48,760.f):456.f),
        PageX(Narrow?(W-PageW)*.5f:32),SummaryY(Narrow?24:(H-646)*.5f),LoadoutY(Narrow?H-378:SummaryY+292),
        HelpW(FMath::Min(W-48,866.f)),HelpX((W-HelpW)*.5f),HelpY((H-700)*.5f),
        First(Narrow?150:196),Pitch(Narrow?110:122),ActionX(W-(Narrow?259:404)),ActionY(H-(Narrow?200:130))
    {
        if(V.Help)
        {
            Buttons[Help]={HelpX+HelpW-227,HelpY+22,206,44};
            return;
        }
        if(V.Phase==EDelvePhase::Offer)
        {
            // Only the station within reach owns a button. Elsewhere a
            // ground click must still walk the player up to the object.
            if(V.Expedition&&V.Near>=1&&V.Near<=3)
            {
                const auto Card=Route(V.Near);
                Buttons[Go]={Card.X+10,Card.Y+Card.Tall-42,Card.Wide-20,34};
            }
            return;
        }
        if(V.Phase==EDelvePhase::Fight)
        {
            if(Folio::Iron())
            {
                const FIronRail Rail(W,H,V.Compact);
                for(int32 I=0;I<3;++I)Buttons[FirstSpell+I]=Rail.Slot(1+I);
                Buttons[Flask]=Rail.Slot(4);
                Buttons[Help]=Rail.HelpAt();
                return;
            }
            if(V.Compact)
            {
                for(int32 I=0;I<3;++I)Buttons[FirstSpell+I]={122.f+84*I,H-88,78,70,9};
                Buttons[Flask]={374,H-88,72,70,9};
                Buttons[Help]={W-134,H-52,111,29};
                return;
            }
            for(int32 I=0;I<3;++I)Buttons[FirstSpell+I]={First+I*Pitch+2,H-116,Pitch-4,94};
            Buttons[Flask]=Cell(3);
            Buttons[Help]={ActionX+7,H-50,110,30};
            return;
        }
        Buttons[Go]={PageX+22,LoadoutY+236,PageW-44,58,9};
        if(V.Expedition)
        {
            const float Half=(PageW-52)*.5f;
            Buttons[Help]={PageX+22,LoadoutY+304,Half,40};
            Buttons[Language]={PageX+30+Half,LoadoutY+304,Half,40};
            return;
        }
        const float Right=PageX+PageW-22;
        Buttons[Mode]={Right-130,SummaryY+10,130,38};
        Buttons[Previous]={Right-198,LoadoutY+9,95,38};
        Buttons[Next]={Right-95,LoadoutY+9,95,38};
        const float Span=(PageW-60)/3;
        for(int32 I=0;I<3;++I)Buttons[Help+I]={PageX+22+I*(Span+8),LoadoutY+304,Span,40};
    }
};

FName Pick(const FDelveView& V,int32 Width,int32 Height,float X,float Y)
{
    if(Width<=0||Height<=0||!(X>=0&&X<Width&&Y>=0&&Y<Height))return NAME_None;
    const FLayout L(V,Width,Height);
    for(int32 I=0;I<FLayout::Count;++I)
        if(L.Buttons[I].Has(X/L.K,Y/L.K))return FLayout::Key(I);
    return NAME_None;
}

// Probe the actual pointer path with a fresh layout at every size. Include
// inside and outside edges so a player aiming next to a spell keeps aiming.
bool VerifyIronRail(const FDelveView& Fight,FString& Report)
{
    if(!Folio::Iron()||Fight.Phase!=EDelvePhase::Fight||Fight.Help)return false;
    bool Ok=true;
    int32 N=0;
    for(const auto& Size:{FIntPoint(960,1080),FIntPoint(1024,768),FIntPoint(1024,800),FIntPoint(1024,801),FIntPoint(1366,768),
        FIntPoint(1280,720),FIntPoint(1920,1080),FIntPoint(1600,900),FIntPoint(2560,1080),FIntPoint(3440,1440),FIntPoint(5120,1440)})
    {
        const FLayout Plan(Fight,Size.X,Size.Y);
        const FIronRail Rail(Plan.W,Plan.H,Fight.Compact);
        const auto Probe=[&](float X,float Y,FName Expected)
        {
            ++N;
            if(Pick(Fight,Size.X,Size.Y,X*Plan.K,Y*Plan.K)!=Expected)Ok=false;
        };
        for(int32 I:{FLayout::FirstSpell,FLayout::SecondSpell,FLayout::ThirdSpell,FLayout::Flask,FLayout::Help})
        {
            const auto B=Plan.Buttons[I];
            if(B.Wide<=0||B.Tall<=0||B.X<0||B.X+B.Wide>Plan.W||B.Y+B.Tall>Plan.H)Ok=false;
            for(float U:{B.X+.25f,B.CX(),B.X+B.Wide-.25f})
                for(float V:{B.Y+.25f,B.CY(),B.Y+B.Tall-.25f})Probe(U,V,FLayout::Key(I));
            Probe(B.X-.25f,B.CY(),NAME_None);Probe(B.X+B.Wide+.25f,B.CY(),NAME_None);
            Probe(B.CX(),B.Y-.25f,NAME_None);Probe(B.CX(),B.Y+B.Tall+.25f,NAME_None);
        }
        Probe(Rail.Slot(0).CX(),Rail.Slot(0).CY(),NAME_None);
        Probe(Rail.Mid-Rail.Reach,Rail.Slot(0).CY(),NAME_None);
        Probe(Rail.Mid+Rail.Reach,Rail.Slot(0).CY(),NAME_None);
        Probe(Rail.Mid,Rail.Y-12,NAME_None);
    }
    Report+=FString::Printf(TEXT("%s iron %s combat regions %d\n"),Ok?TEXT("PASS"):TEXT("FAILED"),
        Fight.Compact?TEXT("compact"):TEXT("detailed"),N);
    return Ok;
}

// The two pierced ears, flared skirt and split rim of the vault bell.
static void Bell(FPaint& P,float X,float Y,float Size)
{
    FMark M(P,X,Y,Size);
    M.Arc(43,18,9,120,386,Gold,4);
    M.Arc(57,18,9,154,420,Gold,4);
    M.Dot(50,84,8,Honey,Brass);
    M.Q(34,24,66,24,76,66,24,66,Gold,Brass);
    M.Q(24,65,76,65,88,78,12,78,Gold,Brass);
    M.L(14,80,86,80,Light,4);
    M.L(26,64,74,64,Ink,2);
    M.L(32,26,68,26,Light,4);
    M.L(69,79,60,65,Ink,4);
    M.L(60,65,66,60,Ink,4);
    M.L(66,60,58,47,Ink,4);
    M.Jewel(44,46,7,Ink);
    M.Jewel(44,46,3,Light);
}

void Door(AHUD& Hud,UCanvas& C,bool PT,bool Home,int32 Metres,bool Ready)
{
    if(C.SizeX<=0||C.SizeY<=0||!GEngine||!GEngine->GetMediumFont()||!GWhiteTexture)return;
    const float K=FMath::Min(C.SizeX/890.f,C.SizeY/870.f);
    const float X=C.SizeX/K*.5f-225,Y=C.SizeY/K-167;
    FPaint P(Hud,C,K,0,0);
    P.UseGuideType();
    if(Folio::On())
    {
        P.Gradient(X,Y,450,77,Folio::Indigo,Fade(Folio::Lapis,.93f),true);
        P.Rect(X,Y,5,77,Ready?Folio::Wax:Folio::Foil);
        P.Line(X+355,Y+10,X+355,Y+67,Brass);
    }
    else P.Plate(X,Y,450,77,Ready?Gold:Brass,Fade(Ink,.93f),12);
    Bell(P,X+41,Y+39,49);
    P.Label(PT?TEXT("A cripta do sino"):TEXT("The Bell Vault"),X+80,Y+24,24,Ivory,230);
    const TCHAR* Hint=Home?(PT?TEXT("Ala sul de São Jorge ou atalho"):TEXT("St George’s south wing or shortcut")):
        Ready?(PT?TEXT("Entrar para treinar"):TEXT("Enter for practice")):
        (PT?TEXT("Vá até a porta da cripta"):TEXT("Walk up to the crypt door"));
    P.Label(Hint,X+80,Y+53,18,Mist,273);
    P.Mid(Home?FString(TEXT("Y")):Ready?FString(TEXT("E / A")):FString::Printf(TEXT("%d m"),Metres),
        X+398,Y+39,22,Gold,78);
    P.Flush();
}

struct FDelvePanel final : FPaint
{
    const FLayout& L;
    const FDelveView& V;
    const FYardFighter& Hero;
    const FYardItem* Weapon;
    const bool PT,Pad,Narrow;
    const float W,H;
    const FTint Back=Fade(Ink,.93f);

    FDelvePanel(AHUD& Owner,UCanvas& Canvas,const FDelveView& View,const FLayout& Layout):
        FPaint(Owner,Canvas,Layout.K,0,0),L(Layout),V(View),Hero(View.Game->Fighters[0]),
        Weapon(View.Game->Items.Find(Hero.Weapon())),PT(View.PT),Pad(View.Pad),Narrow(L.Narrow),
        W(L.W),H(L.H)
    {
        UseGuideType();
        FineLines=true;
    }
    bool Hot(int32 I)const{return V.Hover==FLayout::Key(I);}
    // Keep spell art, costs and the flask visible while hovering. Text buttons
    // switch to dark ink on illuminated parchment.
    FTint Chip(int32 I,bool Art=false)
    {
        const auto& B=L.Buttons[I];
        const bool On=Hot(I);
        if(Folio::Iron())
        {
            if(!Art)return Folio::Button(*this,B.X,B.Y,B.Wide,B.Tall,On);
            Gradient(B.X,B.Y,B.Wide,B.Tall,On?Pigment(0x44201e):Fade(Slate,.92f),Fade(Ink,.95f));
            Folio::Border(*this,B.X,B.Y,B.Wide,B.Tall,On?Gold:Fade(Smoke,.47f),On?1.8f:1.f);
            if(On)Rect(B.X+2,B.Y+B.Tall-3,B.Wide-4,2,Folio::Wax);
            return On?Light:Ivory;
        }
        if(Folio::On()&&Art)
        {
            Plate(B.X,B.Y,B.Wide,B.Tall,On?Gold:Fade(Brass,.79f),On?Folio::Lapis:Fade(Folio::Indigo,.95f),
                B.Corner,On?2.f:1.f);
            if(On)Rect(B.X+10,B.Y+B.Tall-4,B.Wide-20,2,Folio::Foil);
            return Gold;
        }
        if(Folio::On())
        {
            Plate(B.X,B.Y,B.Wide,B.Tall,On?Gold:Brass,On?Folio::Paper:Folio::Lapis,B.Corner,On?2.f:1.f);
            return On?Folio::Script:Ivory;
        }
        if(On&&!Art)Cut(B.X,B.Y,B.Wide,B.Tall,Light,Honey,B.Corner);
        else Plate(B.X,B.Y,B.Wide,B.Tall,On?Gold:Edge,On?Mix(Slate,Brass,.22f):Slate,B.Corner,On?2.f:1.f);
        return On&&!Art?Ink:Gold;
    }
    void Button(int32 I,const TCHAR* Text,float Size=18)
    {
        const auto& B=L.Buttons[I];
        Mid(Text,B.CX(),B.CY(),Size,Chip(I),B.Wide-12);
    }
    const TCHAR* T(const TCHAR* EN,const TCHAR* BR)const{return PT?BR:EN;}
    float WeaponSpace()const{return V.Expedition&&V.Pack.FoundMask?WeaponRow:0.f;}
    FString Location()const;
    void CryptSummary(float X,float Y,float Span);
    void CryptStatus();
    void CryptOffer();
    const TCHAR* Mode()const
    {
        if(V.Mode==EDelveMode::Solo)return T(TEXT("Bell Keeper"),TEXT("Guardiã do Sino"));
        if(V.Mode==EDelveMode::Pack)return T(TEXT("The Crowd"),TEXT("A multidão"));
        if(V.Pack.PalaceSeed)return T(TEXT("Beneath Daphne"),TEXT("Sob Dafne"));
        return T(TEXT("The Bell Vault"),TEXT("A cripta do sino"));
    }
    const FString& Name(const FYardItem& Item)const{return PT?Item.PT:Item.EN;}
    bool FlareReady()const
    {
        return V.Enemies.ContainsByPredicate([&](const FDelveEnemy& E){return E.Id==V.Focus&&E.Lit;});
    }
    bool ShatterReady()const
    {
        return V.Enemies.ContainsByPredicate([&](const FDelveEnemy& E){return E.Id==V.Focus&&E.Primed;});
    }
    bool Ranged()const
    {
        const FName Id=Hero.Weapon();
        return Id=="bow"||Id=="longbow"||Id=="crossbow";
    }
    const TCHAR* Heavy()const
    {
        if(ShatterReady())
            return T(TEXT("Shatter"),TEXT("Quebrar"));
        if(FlareReady())return T(TEXT("Flare"),TEXT("Explodir"));
        const FName Id=Hero.Weapon();
        if(Id=="bow")return T(TEXT("Volley"),TEXT("Rajada"));
        if(Id=="longbow")return T(TEXT("Pierce"),TEXT("Perfurar"));
        if(Id=="crossbow")return T(TEXT("Breach"),TEXT("Romper"));
        if(Id=="spear")return T(TEXT("Thrust"),TEXT("Estocar"));
        if(Id=="mace")return T(TEXT("Crush"),TEXT("Esmagar"));
        if(Id=="axe")return T(TEXT("Split"),TEXT("Rachar"));
        if(Id=="longsword")return T(TEXT("Cleave"),TEXT("Fender"));
        if(Id=="staff"||Id=="froststaff")return T(TEXT("Sweep"),TEXT("Varrer"));
        return T(TEXT("Slash"),TEXT("Cortar"));
    }
    const TCHAR* Technique()const
    {
        const FName Id=Hero.Weapon();
        if(Id=="axe")return T(TEXT("Split a guard, then cut again."),TEXT("Rompa a guarda e corte de novo."));
        if(Id=="longsword")return T(TEXT("One light cut can hit four foes."),TEXT("O corte leve atinge até quatro."));
        if(Id=="mace")return T(TEXT("Stagger a single foe with light hits."),TEXT("Golpes leves desequilibram um alvo."));
        if(Id=="staff")return T(TEXT("A heavy sweep covers both flanks."),TEXT("O golpe forte cobre os dois lados."));
        if(Id=="spear")return T(TEXT("Keep your distance for more damage."),TEXT("Mantenha distância para ferir mais."));
        if(Id=="bow")return T(TEXT("Loose a fan of five arrows."),TEXT("Dispare cinco flechas em leque."));
        if(Id=="longbow")return T(TEXT("Pierce up to three foes in a line."),TEXT("Perfure até três alvos em linha."));
        if(Id=="crossbow")return T(TEXT("Breach a guard, then reload."),TEXT("Rompa a guarda e recarregue."));
        if(Id=="emberblade")return T(TEXT("Ignite for 8 mana. Strike heavy to flare."),TEXT("Ateie fogo por 8 de mana. Golpe forte para explodir."));
        if(Id=="froststaff")return T(TEXT("Two hits freeze. A heavy hit shatters."),TEXT("Dois golpes congelam. Um forte quebra."));
        return T(TEXT("Time a parry, then strike back."),TEXT("Apare o golpe e contra-ataque."));
    }
    FString Time()const
    {
        const int32 S=FMath::Max(0,FMath::FloorToInt(V.Elapsed));
        return FString::Printf(TEXT("%d:%02d"),S/60,S%60);
    }
    static float Ratio(float Value,float Maximum)
    {
        return Maximum>0?FMath::Clamp(Value/Maximum,0.f,1.f):0.f;
    }
    static FString Amount(float N){return FString::FromInt(FMath::Max(0,FMath::CeilToInt(N)));}

    // Vitals use a flat wash at the edges. An illuminated spine faces
    // the screen margin so the centre remains clear for attack telegraphs.
    void EdgeWash(float X,float Y,float Span,float Tall,FTint Tint,bool Right)
    {
        const FTint A=Fade(Folio::Indigo,.96f),B=Fade(Folio::Indigo,.76f);
        Gradient(X,Y,Span,Tall,Right?B:A,Right?A:B,true);
        if(Folio::Iron())
        {
            Rect(X,Y+Tall-1,Span,1,Fade(Tint,.36f));
            return;
        }
        const float Pin=Right?X+Span-3:X;
        Rect(Pin,Y,3,Tall,Tint);
        const float Seam=Right?X+Span-33:X+33;
        Line(Pin+1,Y+Tall,Seam,Y+Tall,Tint,1.3f);
        Diamond(Seam,Y+Tall,3,Tint);
    }
    void Caption(float X,float Y,float Span,float Tall,FTint Outline,FTint Base,float Radius)
    {
        if(!Folio::On()){Plate(X,Y,Span,Tall,Outline,Base,Radius);return;}
        Gradient(X,Y,Span,Tall,Fade(Folio::Indigo,.95f),Fade(Folio::Indigo,.8f));
        if(Folio::Iron()){Rect(X,Y+Tall-1,Span,1,Fade(Outline,.38f));return;}
        const float Axis=X+Span*.5f;
        Gradient(X,Y+Tall-2,Span*.5f,2,Fade(Brass,0),Gold,true);
        Gradient(Axis,Y+Tall-2,Span*.5f,2,Gold,Fade(Brass,0),true);
        Diamond(Axis,Y+Tall-1,4,Gold);
    }
    void IllustratedHead(float X,float Y,float Span)
    {
        if(Folio::Iron())
        {
            Folio::Stone(*this,X,Y,Span,278,.955f);
            const auto Tone=V.Phase==EDelvePhase::Fallen?Down:V.Phase==EDelvePhase::Won?Up:Gold;
            const float SymbolX=X+49.f;
            Bell(*this,SymbolX,Y+52,48);
            Rect(X+22,Y+99,Span-44,1,Folio::Ruling);
            Rect(X+22,Y+99,53,2,Tone);
            return;
        }
        Folio::Book(*this,X,Y,Span,278);
        const bool Home=V.Expedition&&V.Phase==EDelvePhase::Won;
        const auto Subject=Home?Folio::EPlate::Marmara:V.Expedition?Folio::EPlate::Catacomb:Folio::EPlate::Bell;
        Folio::Print(*this,Subject,X+7,Y+7,Span-14,99,.5f,Home?.38f:.46f);
        Gradient(X+7,Y+7,Span-14,99,Fade(Folio::Indigo,.97f),Fade(Folio::Indigo,.2f),true);
        Gradient(X+7,Y+7,Span-14,99,Fade(Folio::Indigo,.25f),Fade(Folio::Indigo,.66f));
        Folio::Leaf(*this,X+7,Y+105,Span-14,166,false);
        Folio::Bookmark(*this,X+29,Y+7,44,85,Folio::Wax);
        Bell(*this,X+51,Y+46,45);
    }
    void SkinBar(float X,float Y,float Span,float Tall,float Fraction,FTint Colour)
    {
        Rect(X,Y,Span,Tall,Fade(Ink,.92f));
        const float Width=Span*FMath::Clamp(Fraction,0.f,1.f);
        if(Width>0)
        {
            Gradient(X,Y,Width,Tall,Mix(Colour,Light,.07f),Mix(Colour,Ink,.26f));
            Rect(X,Y,Width,1,Fade(Ivory,.44f));
            Rect(X+Width-1,Y,1,Tall,Fade(Ivory,.83f));
        }
        for(int32 I=1;I<4;++I)Rect(X+Span*.25f*I,Y,1,Tall,Fade(Ink,.58f));
        Rect(X,Y+Tall,Span,1,Fade(Gold,.5f));
    }
    void FieldVitals()
    {
        const bool Small=V.Compact;
        const float Span=Small?243:325,Step=Small?21:25;
        const float A=Small?93:110,B=Small?209:275;
        EdgeWash(18,17,Span,Small?73:90,Hero.HP<Hero.Stats.HP*.23f?Rose:Folio::Foil,false);
        const auto Meter=[&](int32 N,const TCHAR* Key,float Value,float Cap,FTint Hue)
        {
            const float Y=(Small?33:38)+Step*N;
            const float Fraction=Ratio(Value,Cap),Height=(N?7:11)+(Small?-1:1);
            Label(Key,30,Y,Small?16.5f:19.f,Ivory,A-34);
            SkinBar(A,Y-.5f*Height,B-A,Height,Fraction,Hue);
            if(Fraction<.22f)Diamond(B+7,Y,Small?2.5f:3.5f,Light);
            End(Amount(Value),Span+8,Y,Small?18:21,Fraction<.22f?Light:Ivory,Span-B-2);
        };
        Meter(0,T(TEXT("Health"),TEXT("Vida")),Hero.HP,Hero.Stats.HP,Pigment(0xe95545));
        Meter(1,TEXT("Mana"),Hero.Mana,Hero.Stats.Mana,Pigment(0x499cef));
        Meter(2,T(TEXT("Stamina"),TEXT("Vigor")),Hero.Stamina,Hero.Stats.Stamina,Pigment(0x50c596));
    }
    void Bar(float X,float Y,float Span,float Tall,float Fraction,FTint Colour)
    {
        Rect(X,Y,Span,Tall,Fade(Mist,.16f));
        const float Fill=Span*Fraction;
        if(Fill<.1f)return;
        Gradient(X,Y,Fill,Tall,Mix(Colour,Light,.18f),Mix(Colour,Ink,.45f));
        Rect(X+Fill-1,Y,1,Tall,Fade(Ivory,.8f));
    }
    void Vitals()
    {
        if(Folio::On()){FieldVitals();return;}
        if(V.Compact)
        {
            Plate(18,17,243,73,Edge,Fade(Ink,.78f),10);
            auto Meter=[&](const TCHAR* Key,float Y,float Value,float Cap,FTint Hue,float Weight)
            {
                const float Fraction=Ratio(Value,Cap);
                Label(Key,29,Y,16,Ivory,59);
                Bar(91,Y-Weight*.5f,118,Weight,Fraction,Hue);
                if(Fraction<.22f)Diamond(216,Y,2.5f,Light);
                End(Amount(Value),251,Y,17,Fraction<.22f?Light:Ivory,33);
            };
            Meter(T(TEXT("Health"),TEXT("Vida")),33,Hero.HP,Hero.Stats.HP,Pigment(0xe25141),9);
            Meter(TEXT("Mana"),54,Hero.Mana,Hero.Stats.Mana,Pigment(0x4095ef),6);
            Meter(T(TEXT("Stamina"),TEXT("Vigor")),74,Hero.Stamina,Hero.Stats.Stamina,Pigment(0x4fca92),6);
            return;
        }
        Plate(18,18,325,90,Edge,Back,12);
        const auto Row=[&](const TCHAR* Key,float Y,float Value,float Cap,FTint Colour,float Tall)
        {
            const float Fraction=Ratio(Value,Cap);
            Label(Key,34,Y,18,Ivory,69);
            Bar(108,Y-Tall*.5f,167,Tall,Fraction,Colour);
            if(Fraction<.24f)Diamond(285,Y,3,Light,1.7f);
            End(Amount(Value),327,Y,20,Fraction<.24f?Light:Ivory,36);
        };
        // Keep the three combat hues consistent with the Yard across styles.
        Row(T(TEXT("Health"),TEXT("Vida")),39,Hero.HP,Hero.Stats.HP,Pigment(0xdf5141),11);
        Row(TEXT("Mana"),64,Hero.Mana,Hero.Stats.Mana,Pigment(0x4095ef),8);
        Row(T(TEXT("Stamina"),TEXT("Vigor")),88,Hero.Stamina,Hero.Stats.Stamina,Pigment(0x4fca92),8);
    }
    void Score()
    {
        if(V.Compact)
        {
            const float PanelX=W-252;
            if(Folio::On())EdgeWash(PanelX,17,234,73,Folio::Foil,true);
            else Plate(PanelX,17,234,73,Edge,Fade(Ink,.78f),10);
            Label(TEXT("Combo"),PanelX+12,37,17,Gold,58);
            End(FString::FromInt(V.Combo),PanelX+101,37,23,Light,40);
            const float Life=Ratio(V.ComboTime,2.4f);
            Bar(PanelX+12,50,89,3,Life,Life<.3f?Down:Honey);
            Label(T(TEXT("Damage"),TEXT("Dano")),PanelX+12,71,16,Mist,57);
            End(Amount(V.Damage),PanelX+101,71,17,Ivory,43);
            Line(PanelX+112,27,PanelX+112,80,Edge);
            Label(T(TEXT("Foes"),TEXT("Inimigos")),PanelX+124,37,17,Mist,64);
            End(FString::FromInt(V.Alive),W-31,37,19,Ivory,31);
            Label(T(TEXT("Iron"),TEXT("Ferro")),PanelX+124,70,17,Mist,64);
            End(FString::FromInt(V.Iron),W-31,70,19,Gold,31);
            return;
        }
        const float X=W-286;
        if(Folio::On())EdgeWash(X,18,268,90,V.Combo>1?Light:Brass,true);
        else Plate(X,18,268,90,V.Combo>1?Brass:Edge,Back,12);
        Label(TEXT("Combo"),X+15,41,19,Gold,78);
        End(FString::FromInt(V.Combo),X+146,41,27,V.Combo>0?Light:Mist,50);
        const float Fraction=Ratio(V.ComboTime,2.4f);
        Bar(X+16,57,129,4,Fraction,Fraction<.3f?Down:Honey);
        if(Fraction>0)Diamond(X+16+129*Fraction,59,3.5f,Light,1.5f);
        Label(T(TEXT("Damage"),TEXT("Dano")),X+15,83,19,Ivory,78);
        End(Amount(V.Damage),X+146,83,20,Ivory,65);
        Line(X+158,30,X+158,95,Edge);
        Mid(Time(),X+212,42,21,Ivory,85);
        Mid(T(TEXT("Iron"),TEXT("Ferro")),X+212,67,16,Mist,84);
        Mid(FString::FromInt(V.Iron),X+212,87,20,Gold,84);
    }
    void Encounter()
    {
        const float X=W*.5f,Y=HeadingTop(false,Narrow,WeaponSpace());
        const FYardFighter* Boss=nullptr;
        for(const auto& Enemy:V.Enemies)if(Enemy.Boss&&Enemy.Body){Boss=Enemy.Body;break;}
        const auto Title=[&](){return V.Expedition?CryptThreats::Title(V.Room,PT):
            FString(T(TEXT("Bell Keeper"),TEXT("Guardiã do Sino")));};
        if(Boss&&V.Phase==EDelvePhase::Fight&&V.Compact)
        {
            const float PanelY=HeadingTop(true,Narrow,WeaponSpace());
            Caption(X-157,PanelY,314,48,Brass,Fade(Ink,.82f),10);
            Bell(*this,X-137,PanelY+19,25);
            Label(Title(),X-112,PanelY+17,22,Ivory,188);
            End(Amount(Boss->HP),X+141,PanelY+18,20,Gold,62);
            Bar(X-142,PanelY+34,284,7,Ratio(Boss->HP,Boss->Stats.HP),Pigment(0xdf5141));
            for(int32 I=-1;I<=1;++I)Line(X+71*I,PanelY+33,X+71*I,PanelY+42,Fade(Ink,.75f),2);
        }
        else if(Boss&&V.Phase==EDelvePhase::Fight)
        {
            Caption(X-210,Y,420,78,Brass,Back,14);
            Bell(*this,X-177,Y+30,42);
            Label(Title(),X-144,Y+28,V.Expedition?30:32,Ivory,V.Expedition?268:250);
            End(Amount(Boss->HP),X+188,Y+29,22,Gold,V.Expedition?54:72);
            Bar(X-188,Y+55,376,10,Ratio(Boss->HP,Boss->Stats.HP),Pigment(0xdf5141));
            for(int32 I=-1;I<=1;++I)Line(X+94*I,Y+54,X+94*I,Y+66,Fade(Ink,.75f),2);
        }
        else if(V.Phase==EDelvePhase::Offer)
        {
            Caption(X-184,Y,368,63,Brass,Back,12);
            Mid(T(TEXT("Stairs or bell?"),TEXT("Escada ou sino?")),X,Y+31,32,Ivory,322);
        }
        else if(V.Expedition)
        {
            const float At=HeadingTop(V.Compact,Narrow,WeaponSpace());
            const float Height=V.Compact?48.f:78.f;
            Caption(X-196,At,392,Height,V.Room.Treasure?Gold:Edge,Back,11);
            Bell(*this,X-168,At+Height*.5f,V.Compact?31:43);
            if(V.Compact)
            {
                Label(Title(),X-139,At+24,22,Ivory,213);
                Line(X+83,At+9,X+83,At+39,Edge);
            }
            else
            {
                Label(Title(),X-139,At+24,30,Ivory,320);
                Label(T(TEXT("Defeat every foe"),TEXT("Vença todos os inimigos")),X-139,At+57,19,Mist,213);
            }
            Mid(FString::Printf(TEXT("%s  %d"),T(TEXT("Foes"),TEXT("Inimigos")),V.Alive),
                X+139,At+(V.Compact?24:57),19,Gold,96);
        }
        else if(!V.Compact)
        {
            Caption(X-200,Y,400,63,Edge,Back,12);
            Bell(*this,X-168,Y+32,38);
            Label(Mode(),X-137,Y+31,29,Ivory,232);
            Line(X+107,Y+12,X+107,Y+51,Edge);
            Mid(T(TEXT("Foes"),TEXT("Inimigos")),X+151,Y+18,17,Mist,75);
            Mid(FString::FromInt(V.Alive),X+151,Y+41,22,Gold,75);
        }
        bool Echo=false;
        for(const auto& Enemy:V.Enemies)if(Enemy.Threat=="echo"){Echo=true;break;}
        if(Echo||!V.Notice.IsEmpty())
        {
            const float At=NoticeTop(V.Compact,Narrow,WeaponSpace());
            Cut(X-305,At,610,38,Fade(Ink,.82f),Fade(Ink,.72f));
            Mid(Echo?T(TEXT("Second toll  ·  Inside the blue ring or outside the red"),
                TEXT("Segundo toque  ·  Dentro do azul ou fora do vermelho")):V.Notice,X,At+19,21,Light,578);
            if(V.Expedition&&Echo&&!V.Notice.IsEmpty())
            {
                Cut(X-305,At+NoticeStep,610,38,Fade(Ink,.89f),Fade(Ink,.85f));
                Mid(V.Notice,X,At+NoticeStep+19,21,Gold,578);
            }
        }
    }

    void Spell(int32 Slot,float X,float Y,float Span,bool Preview,bool Small=false)
    {
        const FName Id=Hero.Spells.IsValidIndex(Slot)?Hero.Spells[Slot]:NAME_None;
        const auto* Art=V.Game->Spells.Find(Id);
        const float Remaining=Preview?0.f:Hero.Cooldowns.FindRef(Id);
        const bool Waiting=Art&&Remaining>0.f,Short=Art&&!Preview&&Hero.Mana<Art->Cost;
        const float CX=X+.5f*Span;
        if(Pad)DPad(*this,Slot,X+17,Y+16,Gold,26);
        else Mid(FString::FromInt(Slot+1),X+15,Y+15,20,Gold,20);
        if(Art)
        {
            End(Amount(Art->Cost),X+Span-7,Y+17,17,Short?Down:Azure,26);
            const float Icon=Y+(Small?43:35);
            FMark(*this,CX,Icon,Small?39:44).Spell(Id);
            if(Waiting)
            {
                Disk(CX,Icon,23,Ink,Fade(Ink,.85f));
                Arc(CX,Icon,21,-90,270,Edge,2);
                Arc(CX,Icon,21,-90,270-360*Ratio(Remaining,Art->Cooldown),Azure,3);
                Mid(Amount(Remaining),CX,Icon,23,Ivory,34);
            }
            else if(Short)
            {
                Disk(CX,Icon,23,Fade(Ink,.58f),Fade(Ink,.53f));
                Line(CX-14,Icon+15,CX+14,Icon-15,Down,2);
            }
            if(!Small)Mid(Name(*Art),CX,Y+75,18,Waiting||Short?Mist:Ivory,Span-8);
            else if(Hot(FLayout::FirstSpell+Slot))
            {
                const float PeekY=Y-(Folio::Iron()?51.f:38.f);
                Plate(CX-82,PeekY,164,34,Brass,Back,6);
                Mid(Name(*Art),CX,PeekY+17,18,Ivory,151);
            }
        }
        else Diamond(CX,Y+35,5,Smoke);
    }
    void Sequence(float X,float Y,float Span,bool Compact)
    {
        const int32 Steps=FDelveSequence::Steps(Hero);
        const bool Finish=Steps==2;
        const FTint Flash=Pigment(0xffcb55);
        // Two lights, then a powered third. The small diamonds count
        // actions, including a single cut that reached four targets.
        for(int32 I=0;I<2;++I)
        {
            const float At=Y+(I==0?7.f:-7.f);
            Diamond(X,At,5.6f,Steps>I?Flash:Mist,1.18f);
            Diamond(X,At,4.5f,Steps>I?Finish?Flash:Gold:Ink,1.18f);
        }
        const float Cost=Weapon?FDelveSequence::EnchantCost(*Weapon):0.f;
        if(Cost>0.f)End(Amount(Cost),X+Span,Y,17,Hero.Mana>=Cost?Azure:Rose,19);
        if(Steps&&Hero.CounterTime<=0)
            Bar(X,Y+(Compact?19.f:46.f),Span,3,Ratio(Hero.Combo,Ranged()?FDelveSequence::Shot:FDelveSequence::Melee),
                Finish?Flash:Gold);
    }
    void Armament()
    {
        const float Riposte=Ratio(Hero.CounterTime,FDelveParry::Counter);
        const FTint ReturnColor=Pigment(0x88f4ba);
        const bool Finish=FDelveSequence::Steps(Hero)==2;
        const TCHAR* Tap=Pad?TEXT("RT"):T(TEXT("LMB"),TEXT("Esq."));
        const FString Cue=Finish?FString::Printf(TEXT("%s  %s"),Tap,T(TEXT("Finish"),TEXT("Final"))):FString(Tap);
        const FTint Highlight=Riposte>0?ReturnColor:Finish?Light:Gold;
        if(V.Compact)
        {
            const float LineY=H-88;
            if(Folio::On())EdgeWash(18,LineY,98,70,Riposte>0||Finish?Highlight:Brass,false);
            else Plate(18,LineY,98,70,Riposte>0||Finish?Highlight:Edge,Fade(Ink,.8f),9);
            Mid(Cue,67,LineY+14,17,Highlight,88);
            if(Weapon)FMark(*this,67,LineY+43,45).Item(Weapon->Id);
            Sequence(31,LineY+43,72,true);
            if(Riposte>0)Bar(28,LineY+62,78,3,Riposte,ReturnColor);
            for(int32 I=0;I<3;++I)
            {
                const auto& Slot=L.Buttons[FLayout::FirstSpell+I];
                Chip(FLayout::FirstSpell+I,true);
                Spell(I,Slot.X,Slot.Y,Slot.Wide,false,true);
            }
            const auto& Bottle=L.Buttons[FLayout::Flask];
            Chip(FLayout::Flask,true);
            Label(Pad?TEXT("X"):TEXT("R"),Bottle.X+9,LineY+15,19,Gold,20);
            End(FString::FromInt(V.Flasks),Bottle.X+62,LineY+15,19,V.Flasks?Ivory:Down,27);
            FMark(*this,Bottle.CX(),LineY+41,38).Flask("red");
            if(V.Flask>0&&V.Flasks)Bar(Bottle.X+7,LineY+62,58,3,1.f-Ratio(V.Flask,V.FlaskMax),Rose);
            if(!V.Flasks)Line(Bottle.CX()-16,LineY+55,Bottle.CX()+16,LineY+27,Down,2);
            return;
        }
        const float Y=H-120,First=L.First;
        if(Folio::On())EdgeWash(18,Y,First-18+3*L.Pitch,102,Highlight,false);
        else Plate(18,Y,First-18+3*L.Pitch,102,Edge,Back,12);
        Label(Tap,30,Y+21,18,Highlight,44);
        if(Riposte>0)Bar(31,Y+90,First-45,3,Riposte,ReturnColor);
        if(Weapon)
        {
            FMark(*this,18+(First-18)*.59f,Y+36,57).Item(Weapon->Id);
            if(Narrow&&Weapon->Id=="sword")
                Mid(T(TEXT("Sword"),TEXT("Espada")),(First+18)*.5f,Y+78,18,Ivory,First-32);
            else Mid(Name(*Weapon),(First+18)*.5f,Y+78,18,Ivory,First-32);
        }
        Sequence(34,Y+44,First-49,false);
        for(int32 I=0;I<3;++I)
        {
            const auto& Slot=L.Buttons[FLayout::FirstSpell+I];
            Chip(FLayout::FirstSpell+I,true);
            Spell(I,Slot.X,Slot.Y,Slot.Wide,false);
        }
    }
    #include "IronDelve.inl"
    void Actions()
    {
        const bool Aiming=!V.Sights.IsEmpty();
        const bool Loose=Aiming&&Hero.Draw>=1.f;
        const auto Reply=V.Parry.Reply(Hero);
        const bool Flare=FlareReady();
        const bool CanAnswer=Reply==FDelveParry::EReply::Strike&&!Ranged()&&!ShatterReady()&&!Flare&&
            Hero.Stamina>=Hero.Stats.Cost*1.2f;
        const bool Primed=Loose||ShatterReady()||CanAnswer||Flare;
        const bool Lower=Reply==FDelveParry::EReply::Lower;
        const bool Parry=Lower||(V.Parry.Open()&&!V.Parry.Raised);
        const TCHAR* GuardName=Lower?T(TEXT("Release"),TEXT("Soltar")):
            Parry?T(TEXT("Parry"),TEXT("Aparar")):T(TEXT("Guard"),TEXT("Guarda"));
        const FTint ParryColor=Pigment(0x88f4ba);
        const FTint PrimeColor=CanAnswer?ParryColor:Flare?Pigment(0xffab61):Pigment(0x8eeeff);
        const bool Loading=Hero.Reload&&Hero.Action.Kind=="reload";
        const float LoadFraction=Loading?Hero.Action.Progress:0;
        const TCHAR* TechniqueName=Hero.Reload?T(TEXT("Reload"),TEXT("Recarga")):
            CanAnswer?T(TEXT("Counter"),TEXT("Revidar")):
            Loose?T(TEXT("Release"),TEXT("Soltar")):Aiming?T(TEXT("Aim"),TEXT("Mirar")):Heavy();
        const TCHAR* RollName=V.CanRecover?T(TEXT("Recover"),TEXT("Reagir")):T(TEXT("Roll"),TEXT("Rolar"));
        if(Folio::Iron())
        {
            TechniqueStrip(TechniqueName,GuardName,RollName,Primed,PrimeColor,Parry,ParryColor,Aiming,LoadFraction);
            return;
        }
        if(V.Compact)
        {
            const float PanelX=W-292,PanelY=H-88;
            if(Folio::On())EdgeWash(PanelX,PanelY,274,70,Parry?ParryColor:Brass,true);
            else Plate(PanelX,PanelY,274,70,Edge,Fade(Ink,.8f),10);
            Label(Pad?TEXT("RB"):T(TEXT("RMB"),TEXT("Dir.")),PanelX+12,PanelY+18,17,Primed?PrimeColor:Gold,53);
            Label(TechniqueName,PanelX+68,PanelY+18,17,Primed?PrimeColor:Hero.Reload?Mist:Ivory,76);
            if(Hero.Reload)Bar(PanelX+12,PanelY+29,124,3,LoadFraction,Up);
            if(Aiming)Bar(PanelX+12,PanelY+29,124,3,Hero.Draw,PrimeColor);
            Label(Pad?TEXT("A"):T(TEXT("Space"),TEXT("Espaço")),PanelX+12,PanelY+50,17,Gold,53);
            Label(RollName,PanelX+68,PanelY+50,17,V.CanRecover?Gold:V.Evade>0?Mist:Ivory,76);
            if(V.Evade>0)Bar(PanelX+12,PanelY+61,124,3,1.f-Ratio(V.Evade,V.EvadeMax),Up);
            Line(PanelX+149,PanelY+10,PanelX+149,PanelY+60,Edge);
            Label(Pad?TEXT("LT"):TEXT("Q"),PanelX+172,PanelY+18,17,Parry?ParryColor:Gold,28);
            Label(GuardName,PanelX+198,PanelY+18,17,Parry?ParryColor:Ivory,69);
            Button(FLayout::Help,HelpKey(),17);
            return;
        }
        const float X=L.ActionX,Y=L.ActionY,Span=W-X-18;
        if(Folio::On())EdgeWash(X,Y,Span,H-Y-18,Parry?ParryColor:Brass,true);
        else Plate(X,Y,Span,H-Y-18,Edge,Back,12);
        const auto Cell=[&](int32 I,const TCHAR* Binding,const TCHAR* Action,float Delay,float Total)
        {
            const auto Box=I==3?L.Buttons[FLayout::Flask]:L.Cell(I);
            if(I==3)Chip(FLayout::Flask,true);
            const float A=Box.X+5,B=Box.CY(),Width=Box.Wide-10;
            const bool Empty=I==3&&V.Flasks<=0;
            Label(Binding,A,B,18,I==0&&Primed?PrimeColor:I==1&&Parry?ParryColor:Gold,57);
            Label(Action,A+62,B,19,I==0&&Primed?PrimeColor:I==1&&Parry?ParryColor:
                Empty||Delay>0?Mist:Ivory,Width-(I==3?105:62));
            if(I==3)
            {
                FMark(*this,A+Width-30,B,22).Flask("red");
                End(FString::FromInt(V.Flasks),A+Width,B,19,Empty?Down:Ivory,18);
            }
            if(Delay>0&&!Empty)Bar(A+4,B+11,Width-8,3,1.f-Ratio(Delay,Total),I==3?Rose:Up);
            if(I==0&&Aiming)Bar(A+4,B+11,Width-8,3,Hero.Draw,PrimeColor);
        };
        Cell(0,Pad?TEXT("RB"):T(TEXT("RMB"),TEXT("Dir.")),TechniqueName,Hero.Reload?1-LoadFraction:0.f,1.f);
        Cell(1,Pad?TEXT("LT"):TEXT("Q"),GuardName,0,0);
        Cell(2,Pad?TEXT("A"):T(TEXT("Space"),TEXT("Espaço")),RollName,V.Evade,V.EvadeMax);
        Cell(3,Pad?TEXT("X"):TEXT("R"),T(TEXT("Heal"),TEXT("Cura")),V.Flask,V.FlaskMax);
        Rule(X+12,H-51,Span-24);
        Button(FLayout::Help,HelpKey());
        End(Pad?T(TEXT("Menu  Pause"),TEXT("Menu  Pausa")):T(TEXT("Esc  Pause"),TEXT("Esc  Pausa")),W-33,H-35,18,Mist,105);
    }
    void Offer()
    {
        const float Span=FMath::Min(418.f,.5f*W-30),Y=H-119;
        for(int32 I=1;I<=2;++I)
        {
            const bool Exit=I==1,Near=I==V.Near;
            const float X=Exit?18:W-18-Span;
            if(Folio::On())EdgeWash(X,Y,Span,101,Near?Gold:Brass,!Exit);
            else Plate(X,Y,Span,101,Near?Gold:Edge,Back,12,Near?2.f:1.f);
            if(Exit)
            {
                for(int32 N=0;N<3;++N)
                    Rect(X+24+N*8,Y+33+N*8,12,6,Gold);
            }
            else Bell(*this,X+39,Y+42,44);
            const TCHAR* Title=Exit?T(TEXT("Stairs on the left"),TEXT("Escada à esquerda")):
                                    T(TEXT("Bell on the right"),TEXT("Sino à direita"));
            Label(Title,X+74,Y+25,26,Near?Light:Ivory,Span-153);
            if(Near)
            {
                Diamond(X+Span-32,Y+27,18,Gold);
                Mid(Pad?TEXT("Y"):TEXT("F"),X+Span-32,Y+27,21,Ink);
            }
            Label(Exit?T(TEXT("Leave with your iron"),TEXT("Saia com o ferro")):
                       T(TEXT("Risk it against the Bell Keeper"),TEXT("Arrisque o ferro contra a Guardiã")),
                  X+74,Y+52,19,Mist,Span-88);
            const TCHAR* Use=Exit?T(TEXT("Climb the stairs"),TEXT("Suba a escada")):
                                  T(TEXT("Ring the bell"),TEXT("Toque o sino"));
            Label(Near?Use:T(TEXT("Move closer"),TEXT("Aproxime-se")),X+74,Y+78,18,Near?Gold:Mist,Span-88);
        }
    }

    void Summary(float X,float Y,float Span)
    {
        const bool Ready=V.Phase==EDelvePhase::Ready,Won=V.Phase==EDelvePhase::Won;
        if(Folio::On())IllustratedHead(X,Y,Span);
        else Plate(X,Y,Span,278,Brass,Back,15,1.6f);
        if(!Folio::On())Bell(*this,X+52,Y+54,68);
        const TCHAR* State=Ready?T(TEXT("PRACTICE"),TEXT("TREINO")):
            Won?T(TEXT("VICTORY"),TEXT("VITÓRIA")):T(TEXT("DEFEAT"),TEXT("DERROTA"));
        Label(State,X+99,Y+31,19,Ready?Gold:Won?Up:Down,145);
        const auto& Switch=L.Buttons[FLayout::Mode];
        const FTint Tint=Chip(FLayout::Mode);
        if(Pad)DPad(*this,3,Switch.X+29,Switch.CY(),Tint,23);
        else Mid(TEXT("Tab"),Switch.X+29,Switch.CY(),19,Tint,45);
        Line(Switch.X+55,Switch.Y+8,Switch.X+55,Switch.Y+30,Fade(Tint,.53f));
        Mid(T(TEXT("Mode"),TEXT("Modo")),Switch.X+91,Switch.CY(),19,Tint,60);
        Label(Mode(),X+97,Y+72,38,Ivory,Span-120);
        if(!Folio::On())FlowerRule(X+21,Y+104,Span-42);
        if(Ready)
        {
            const TCHAR* Brief=V.Mode==EDelveMode::Pack&&Hero.Weapon()=="emberblade"?
                T(TEXT("Light a foe with one cut. Use Flare on the same foe to spend the fire and hit up to two more beyond your blade."),
                  TEXT("Incendeie com um corte. Use Explodir no mesmo alvo para consumir o fogo e atingir até mais dois além da lâmina.")):
                V.Mode==EDelveMode::Passage&&Hero.Weapon()=="froststaff"?
                T(TEXT("Freeze a foe with Hoarfrost or two icy staff hits. Land a heavy strike before the blue bar runs out to shatter the ice."),
                  TEXT("Congele com Geada ou dois golpes de gelo do bastão. Use um golpe forte antes que a barra azul acabe para quebrar o gelo.")):
                V.Mode==EDelveMode::Passage?
                T(TEXT("Defeat the crowd. Take your iron up the stairs or ring the bell and risk it against the Bell Keeper."),
                  TEXT("Vença a multidão. Suba a escada com o ferro ou toque o sino e arrisque tudo contra a Guardiã do Sino.")):
                V.Mode==EDelveMode::Solo?
                T(TEXT("Face the Bell Keeper alone. Watch the ground for warning signs and evade before the blow lands."),
                  TEXT("Enfrente a Guardiã do Sino a sós. Observe os avisos no chão e esquive-se antes do golpe.")):
                Hero.Spells.Contains("storm")?
                T(TEXT("Lure the pack into a channel. Cast Thunderhead on the water to catch enemies as they cross."),
                  TEXT("Atraia o bando para um canal. Lance Trovoada na água para atingir quem atravessar.")):
                Hero.Spells.Contains("spark")?
                T(TEXT("Strike a foe standing in water with Spark. The current runs down the same channel."),
                  TEXT("Use Faísca num inimigo dentro da água. A corrente percorre o mesmo canal.")):
                T(TEXT("Defeat the crowd. Keep moving and land another hit before your combo runs out."),
                  TEXT("Vença a multidão. Continue em movimento e acerte outro golpe antes de perder o combo."));
            if(Folio::On())Folio::TextBlock(*this,Brief,X+24,Y+113,Span-48,115,22,Folio::Script);
            else Paragraph(Brief,X+28,Y+137,Span-56,23,Ivory,4);
        }
        else
        {
            const auto Stat=[&](int32 Slot,const TCHAR* Key,const FString& Value)
            {
                const float Cell=(Span-32)/3,A=X+16+(Slot%3+.5f)*Cell,B=Y+129+60*(Slot/3);
                Mid(Key,A,B,17,Folio::On()?Folio::Sepia:Mist,Cell-8);
                Mid(Value,A,B+25,25,Folio::On()?Folio::Script:Ivory,Cell-8);
            };
            Stat(0,T(TEXT("Time"),TEXT("Tempo")),Time());
            Stat(1,T(TEXT("Kills"),TEXT("Abates")),FString::FromInt(V.Kills));
            Stat(2,T(TEXT("Iron"),TEXT("Ferro")),FString::FromInt(V.Iron));
            Stat(3,T(TEXT("Damage"),TEXT("Dano")),Amount(V.Damage));
            Stat(4,T(TEXT("Best hit"),TEXT("Maior golpe")),Amount(V.BestHit));
            Stat(5,T(TEXT("Best combo"),TEXT("Melhor combo")),FString::FromInt(V.BestCombo));
        }
        Mid(T(TEXT("Practice only. Iron is not saved."),TEXT("Treino. O ferro não fica salvo.")),
            X+Span*.5f,Y+252,18,Folio::On()?Folio::Rubric:Mist,Span-42);
    }
    const TCHAR* HelpKey()const
    {
        return Pad?T(TEXT("View  Help"),TEXT("View  Ajuda")):T(TEXT("F1  Help"),TEXT("F1  Ajuda"));
    }
    void Arrow(bool Previous)
    {
        const int32 I=Previous?FLayout::Previous:FLayout::Next;
        const auto& B=L.Buttons[I];
        const FTint Tint=Chip(I);
        const float Dir=Previous?-1.f:1.f,A=B.CX()+30*Dir;
        Line(A-4*Dir,B.CY()-7,A+3*Dir,B.CY(),Tint,2.5f);
        Line(A-4*Dir,B.CY()+7,A+3*Dir,B.CY(),Tint,2.5f);
        const TCHAR* Key=Previous?(Pad?TEXT("LB"):T(TEXT("Left"),TEXT("Esq."))):
                                  (Pad?TEXT("RB"):T(TEXT("Right"),TEXT("Dir.")));
        Mid(Key,B.CX()-9*Dir,B.CY(),19,Tint,52);
    }
    void Loadout(float X,float Y,float Span)
    {
        if(Folio::On())Folio::Book(*this,X,Y,Span,354);
        else Plate(X,Y,Span,354,Brass,Back,15,1.6f);
        if(V.Expedition)
        {
            Label(T(TEXT("EQUIPPED"),TEXT("EQUIPAMENTO")),X+25,Y+28,18,Mist,174);
            End(FString::Printf(TEXT("%s  %d"),T(TEXT("Flasks"),TEXT("Frascos")),V.Flasks),
                X+Span-26,Y+28,19,Gold,150);
        }
        else
        {
            Label(V.Phase==EDelvePhase::Ready?T(TEXT("WEAPON"),TEXT("ARMA")):T(TEXT("NEXT WEAPON"),TEXT("PRÓXIMA ARMA")),
                  X+25,Y+28,18,Mist,194);
            Arrow(true);
            Arrow(false);
        }
        if(Weapon)
        {
            FMark(*this,X+60,Y+81,76).Item(Weapon->Id);
            Label(Name(*Weapon),X+116,Y+69,26,Ivory,Span-141);
            Label(Technique(),X+116,Y+101,17.5f,Mist,Span-137);
        }
        Rule(X+18,Y+124,Span-36);
        if(V.Expedition&&V.Phase!=EDelvePhase::Ready)
        {
            const float Half=Span*.5f;
            Line(X+Half,Y+144,X+Half,Y+210,Edge);
            Mid(T(TEXT("Best hit"),TEXT("Maior golpe")),X+.5f*Half,Y+158,19,Mist,Half-24);
            Mid(Amount(V.BestHit),X+.5f*Half,Y+194,27,Ivory,Half-24);
            Mid(T(TEXT("Best combo"),TEXT("Melhor combo")),X+1.5f*Half,Y+158,19,Mist,Half-24);
            Mid(FString::FromInt(V.BestCombo),X+1.5f*Half,Y+194,27,Ivory,Half-24);
        }
        else
        {
            const float Cell=(Span-46)/3;
            for(int32 I=0;I<3;++I)Spell(I,X+23+I*Cell,Y+131,Cell,true);
        }
        const auto& Start=L.Buttons[FLayout::Go];
        const bool On=Hot(FLayout::Go);
        const FTint ActionInk=Folio::On()?Ivory:Ink;
        if(Folio::On())
        {
            if(Folio::Iron())Folio::Button(*this,Start.X,Start.Y,Start.Wide,Start.Tall,On,true,true);
            else Plate(Start.X,Start.Y,Start.Wide,Start.Tall,On?Light:Gold,On?Folio::Wax:Folio::Rubric,Start.Corner,On?2.5f:1.4f);
        }
        else Cut(Start.X,Start.Y,Start.Wide,Start.Tall,On?Ivory:Light,On?Gold:Honey,Start.Corner);
        if(On)
        {
            Diamond(Start.X+17,Start.CY(),4,ActionInk,1.7f);
            Diamond(Start.X+Start.Wide-17,Start.CY(),4,ActionInk,1.7f);
        }
        const TCHAR* Begin=V.Phase==EDelvePhase::Ready?T(TEXT("Begin"),TEXT("Começar")):
            V.Pack.PalaceSeed?T(TEXT("To workshop"),TEXT("À oficina")):
            V.Expedition?T(TEXT("Return home"),TEXT("Voltar para casa")):T(TEXT("Try again"),TEXT("Tentar de novo"));
        Mid(Pad?TEXT("Y"):TEXT("F  /  Enter"),Start.X+Start.Wide*.25f,Start.CY(),22,ActionInk,Start.Wide*.32f);
        const float Split=Start.X+Start.Wide*.45f;
        Line(Split,Start.Y+11,Split,Start.Y+47,Fade(ActionInk,.45f));
        Mid(Begin,Start.X+Start.Wide*.71f,Start.CY(),24,ActionInk,Start.Wide*.4f);
        Button(FLayout::Help,HelpKey());
        Button(FLayout::Language,PT?TEXT("P  English"):TEXT("P  Português"));
        if(!V.Expedition)Button(FLayout::City,Pad?T(TEXT("City via menu"),TEXT("Cidade no menu")):T(TEXT("B  City"),TEXT("B  Cidade")));
    }
    const TCHAR* WoundName(const FDelveWound& Injury)const
    {
        const FName Stroke=Injury.Stroke;
        if(Stroke=="echo")return T(TEXT("Second toll"),TEXT("Segundo toque"));
        if(Stroke=="storm")return T(TEXT("Storm"),TEXT("Tormenta"));
        if(Stroke=="arrow")return T(TEXT("Arrow"),TEXT("Flecha"));
        if(Stroke=="slam")return T(TEXT("Slam"),TEXT("Pancada"));
        if(Injury.Creature=="hound")return T(TEXT("Bite"),TEXT("Mordida"));
        if(Injury.Creature=="ferryman")return T(TEXT("Hook"),TEXT("Gancho"));
        if(Stroke=="lunge")return T(TEXT("Lunge"),TEXT("Investida"));
        return T(TEXT("Strike"),TEXT("Ataque"));
    }

    const TCHAR* Advice(const FDelveWound& Final)const
    {
        using EOpening=FDelveWound::EOpening;
        switch(Final.Opening)
        {
        case EOpening::Echo:
            return T(TEXT("The second toll passes through a guard. Stand inside the blue centre or behind a column."),
                TEXT("O segundo toque atravessa a guarda. Fique no centro azul ou atrás de uma coluna."));
        case EOpening::Storm:
            return T(TEXT("A shield cannot stop the storm. Step outside the circle before the lines meet."),
                TEXT("O escudo não detém a tormenta. Saia do círculo antes que as linhas se encontrem."));
        case EOpening::Flank:
            return T(TEXT("The blow came around your guard. Turn to face the attack or dodge sideways."),
                TEXT("O golpe veio por fora da guarda. Vire-se para a ameaça ou esquive-se de lado."));
        case EOpening::Drained:
            return T(TEXT("You ran out of stamina to block. Back away and lower your guard between attacks."),
                TEXT("Faltou vigor para bloquear. Recue e baixe a guarda entre ataques."));
        case EOpening::Chip:
            return T(TEXT("You blocked, but some damage got through. At low health, dodge or time a parry."),
                TEXT("O bloqueio só reduziu o dano. Com pouca vida, esquive-se ou apare no último instante."));
        case EOpening::Windup:
            return T(TEXT("You were winding up. Guard first, then take the opening after the enemy strikes."),
                TEXT("Você preparava um ataque. Defenda primeiro e aproveite a abertura após o golpe."));
        case EOpening::Flask:
            return T(TEXT("You were drinking. Put a column between you and the threat before using a flask."),
                TEXT("Você bebia uma poção. Abrigue-se atrás de uma coluna antes de usar o frasco."));
        case EOpening::Stagger:
            return T(TEXT("You were off balance. Leave the group before the next blow can stagger you."),
                TEXT("Você perdeu o equilíbrio. Afaste-se do grupo antes que outro golpe o desequilibre."));
        case EOpening::Escape:
            return Pad?T(TEXT("You were off balance. Aim the left stick and tap A while staggered to dodge clear."),
                TEXT("Você perdeu o equilíbrio. Aponte o analógico esquerdo e aperte A para se esquivar.")):
                T(TEXT("You were off balance. Hold a direction and tap Space while staggered to dodge clear."),
                    TEXT("Você perdeu o equilíbrio. Segure uma direção e aperte Espaço para se esquivar."));
        default:
            if(Final.Stroke=="arrow")return T(TEXT("Watch for a line across the floor. Sidestep or get behind a column."),
                TEXT("Observe a linha no chão. Dê um passo de lado ou fique atrás de uma coluna."));
            return T(TEXT("Step out of the marked arc or raise your guard when the shield turns green."),
                TEXT("Saia do arco marcado ou levante a guarda quando o escudo ficar verde."));
        }
    }

    void LastBlows()
    {
        // Replace the control key only after a defeat. The short layout
        // between panels also leaves every retry and help button live.
        const float Width=Narrow?L.PageW:420.f,X=Narrow?L.PageX:W-Width-32;
        const float Y=Narrow?L.SummaryY+292.f:H-310.f;
        const auto& Final=V.Wounds.Last();
        const int32 Count=V.Wounds.Num();
        if(Folio::On())Folio::Book(*this,X,Y,Width,272);
        else Plate(X,Y,Width,272,Edge,Back,12);
        const float InsetX=X+22,OuterX=X+Width-22;
        Label(T(TEXT("Last blows"),TEXT("Últimos golpes")),InsetX,Y+28,27,Ivory,Width-161);
        End(T(TEXT("Health lost"),TEXT("Vida perdida")),OuterX,Y+28,18,Mist,120);
        Rule(InsetX,Y+52,Width-44);
        for(int32 I=0;I<Count;++I)
        {
            const auto& Injury=V.Wounds[I];
            const auto* Source=YardHunt::Find(Injury.Creature);
            const bool Lethal=I==Count-1;
            const float Row=Y+99+(I-.5f*(Count-1))*31;
            if(Lethal)
            {
                Gradient(X+12,Row-15,Width-24,30,Pigment(0x6c2229),Pigment(0x4a1820),true);
                Rect(X+12,Row-15,3,30,Rose);
            }
            const float Title=(Width-94)*.6f;
            Label(Source?Source->Name(PT):FString(TEXT("?")),InsetX,Row,19,Lethal?Ivory:Mist,Title-6);
            Label(WoundName(Injury),InsetX+Title,Row,18,Lethal?Gold:Mist,Width-Title-98);
            End(Injury.Loss<.5f?TEXT("<1"):FString::FromInt(FMath::RoundToInt(Injury.Loss)),
                OuterX,Row,Lethal?23:21,Ivory,47);
        }
        Rule(InsetX,Y+151,Width-44);
        Label(T(TEXT("NEXT ATTEMPT"),TEXT("PRÓXIMA TENTATIVA")),InsetX,Y+172,16,Gold,Width-44);
        Paragraph(Advice(Final),InsetX,Y+199,Width-44,19,Ivory,3);
    }

    void Briefing()
    {
        // Wide screens keep a single folio on the left. Stack the two leaves
        // above and below the preview on a narrow screen, clear of the hero.
        if(V.Expedition)CryptSummary(L.PageX,L.SummaryY,L.PageW);
        else Summary(L.PageX,L.SummaryY,L.PageW);
        Loadout(L.PageX,L.LoadoutY,L.PageW);
        if(V.Phase==EDelvePhase::Fallen&&!V.Wounds.IsEmpty()){LastBlows();return;}
        if(Narrow||(V.Expedition&&V.Phase!=EDelvePhase::Ready))return;
        const float A=W-362,B=H-292;
        if(Folio::On())Folio::Book(*this,A,B,330,254);
        else Plate(A,B,330,254,Edge,Back,12);
        const auto Hint=[&](int32 Row,const TCHAR* Action,const TCHAR* Key)
        {
            const float At=B+26+33*Row;
            if(Folio::On()&&Row)Rect(A+20,At-16,290,1,Fade(Brass,.38f));
            Label(Action,A+20,At,19,Ivory,138);
            End(Key,A+310,At,19,Gold,145);
        };
        Hint(0,T(TEXT("Move"),TEXT("Mover")),Pad?T(TEXT("Left stick"),TEXT("Analógico esq.")):T(TEXT("WASD or click"),TEXT("WASD ou clique")));
        Hint(1,T(TEXT("Aim"),TEXT("Mirar")),Pad?T(TEXT("Right stick"),TEXT("Analógico dir.")):TEXT("Mouse"));
        Hint(2,T(TEXT("Strike"),TEXT("Atacar")),Pad?TEXT("RT"):T(TEXT("Left mouse"),TEXT("Botão esq.")));
        Hint(3,Ranged()?T(TEXT("Hold to aim"),TEXT("Segure e mire")):Heavy(),Pad?TEXT("RB"):T(TEXT("Right mouse"),TEXT("Botão dir.")));
        Hint(4,T(TEXT("Guard"),TEXT("Guarda")),Pad?TEXT("LT"):TEXT("Q"));
        Hint(5,T(TEXT("Roll"),TEXT("Rolar")),Pad?TEXT("A"):T(TEXT("Space"),TEXT("Espaço")));
        Hint(6,T(TEXT("Heal"),TEXT("Cura")),Pad?TEXT("X"):TEXT("R"));
    }

    void Help()
    {
        const float Span=L.HelpW,X=L.HelpX,Y=L.HelpY;
        Rect(0,0,W,H,Fade(Ink,.54f));
        if(Folio::On())Folio::Book(*this,X,Y,Span,700);
        else Plate(X,Y,Span,700,Brass,Back,17,1.8f);
        Bell(*this,X+49,Y+45,55);
        Label(T(TEXT("Controls"),TEXT("Comandos")),X+94,Y+44,37,Ivory,Span-315);
        Button(FLayout::Help,T(TEXT("F1  /  View   Close"),TEXT("F1  /  View   Fechar")),20);
        FlowerRule(X+24,Y+84,Span-48);
        const auto Row=[&](int32 I,const TCHAR* Action,const TCHAR* Keys,const TCHAR* Controller)
        {
            const float At=Y+105+I*29+(I>=10?10:0)+(I>=14?10:0);
            if(Folio::On()&&I>0)Folio::Row(*this,X+22,At-14,Span-44,29,false,false);
            if(I==10||I==14)Rule(X+23,At-21,Span-46);
            Label(Action,X+30,At,20,I?Ivory:Mist,Span*.44f-42);
            Mid(Keys,X+Span*.59f,At,19,Pad?Mist:Gold,Span*.27f);
            if(I==8)
                for(int32 J=0;J<3;++J)DPad(*this,J,X+Span*.85f+(J-1)*39,At,Pad?Gold:Mist,28);
            else Mid(Controller,X+Span*.85f,At,19,Pad?Gold:Mist,Span*.235f);
        };
        Row(0,T(TEXT("ACTION"),TEXT("AÇÃO")),T(TEXT("KEYBOARD / MOUSE"),TEXT("TECLADO / MOUSE")),T(TEXT("GAMEPAD"),TEXT("CONTROLE")));
        Row(1,T(TEXT("Move"),TEXT("Mover")),T(TEXT("WASD / click ground"),TEXT("WASD / clique no chão")),T(TEXT("Left stick"),TEXT("Analógico esq.")));
        Row(2,T(TEXT("Aim"),TEXT("Mirar")),TEXT("Mouse"),T(TEXT("Right stick"),TEXT("Analógico dir.")));
        Row(3,T(TEXT("Strike · hold to repeat"),TEXT("Atacar · segure para repetir")),T(TEXT("Left mouse"),TEXT("Botão esq.")),TEXT("RT"));
        Row(4,T(TEXT("Plant feet"),TEXT("Firmar os pés")),TEXT("Shift"),V.Expedition?TEXT("LB"):TEXT("—"));
        Row(5,Ranged()?T(TEXT("Hold to aim · release to fire"),TEXT("Segure para mirar e solte")):
            T(TEXT("Heavy strike / weapon skill"),TEXT("Golpe forte / técnica")),T(TEXT("Right mouse"),TEXT("Botão dir.")),TEXT("RB"));
        Row(6,T(TEXT("Guard · parry on green"),TEXT("Guarda · apare no verde")),TEXT("Q"),TEXT("LT"));
        Row(7,T(TEXT("Roll or recover"),TEXT("Rolar ou reagir")),T(TEXT("Space"),TEXT("Espaço")),TEXT("A"));
        Row(8,T(TEXT("Cast a spell"),TEXT("Lançar feitiço")),TEXT("1   2   3"),TEXT(""));
        Row(9,T(TEXT("Healing draught"),TEXT("Poção de cura")),TEXT("R"),TEXT("X"));
        if(V.Expedition)
        {
            const TCHAR* Go=TEXT("F  /  Enter");
            Row(10,T(TEXT("Map · preview both routes"),TEXT("Mapa · comparar rotas")),TEXT("Tab"),T(TEXT("D-pad down"),TEXT("Direcional baixo")));
            Row(11,T(TEXT("Begin / use stairs / return"),TEXT("Começar / usar escada / voltar")),Go,TEXT("Y"));
            Row(12,T(TEXT("Coffer · harder fight, extra loot"),TEXT("Cofre · luta difícil, mais tesouro")),Go,TEXT("Y"));
            Row(13,T(TEXT("Bell · fight on with healing"),TEXT("Sino · curar e continuar")),Go,TEXT("Y"));
        }
        else
        {
            Row(10,T(TEXT("Weapon before a fight"),TEXT("Arma antes da luta")),T(TEXT("Left / Right arrows"),TEXT("Setas esq. / dir.")),TEXT("LB  /  RB"));
            Row(11,T(TEXT("Mode before a fight"),TEXT("Modo antes da luta")),TEXT("Tab"),T(TEXT("D-pad down"),TEXT("Direcional baixo")));
            Row(12,T(TEXT("Begin / try again"),TEXT("Começar / tentar de novo")),TEXT("F  /  Enter"),TEXT("Y"));
            Row(13,T(TEXT("Use stairs / ring bell"),TEXT("Subir escada / tocar sino")),TEXT("F"),TEXT("Y"));
        }
        Row(14,T(TEXT("Camera / zoom"),TEXT("Câmera / zoom")),T(TEXT("C / wheel"),TEXT("C / roda do mouse")),TEXT("R3  /  —"));
        Row(15,T(TEXT("Language"),TEXT("Idioma")),TEXT("P"),TEXT("—"));
        Row(16,T(TEXT("Sound"),TEXT("Som")),TEXT("M"),TEXT("—"));
        Row(17,T(TEXT("Tuning"),TEXT("Ajustes")),TEXT("F2"),TEXT("L3"));
        Row(18,T(TEXT("Pause"),TEXT("Pausar")),TEXT("Esc"),TEXT("Menu"));
        const bool Abandon=V.Expedition&&(V.Phase==EDelvePhase::Fight||V.Phase==EDelvePhase::Offer);
        const TCHAR* Leave=Abandon?T(TEXT("Leave · lose all finds"),TEXT("Sair · perder os achados")):
            V.Pack.PalaceSeed?T(TEXT("To workshop"),TEXT("À oficina")):
            V.Expedition?T(TEXT("Return home"),TEXT("Voltar para casa")):
                T(TEXT("Return to the city"),TEXT("Voltar à cidade"));
        Row(19,Leave,Abandon?T(TEXT("B twice"),TEXT("B duas vezes")):TEXT("B"),
            T(TEXT("Pause menu"),TEXT("Menu de pausa")));
    }
    void Paint()
    {
        if(V.Help)Help();
        else if(V.Phase==EDelvePhase::Fight||V.Phase==EDelvePhase::Offer)
        {
            if(!Folio::Iron()||V.Phase==EDelvePhase::Offer)Vitals();
            if(V.Expedition)CryptStatus();
            else Score();
            if(V.Expedition&&V.Phase==EDelvePhase::Offer)CryptOffer();
            else
            {
                Encounter();
                if(V.Phase==EDelvePhase::Offer)Offer();
                else
                {
                    if(Folio::Iron())ExpeditionBar();
                    else Armament();
                    Actions();
                }
            }
        }
        else Briefing();
        Flush();
    }
};

#include "CryptHUD.inl"

void Draw(AHUD& Hud,UCanvas& C,const FDelveView& V)
{
    if(!V.Game||C.SizeX<=0||C.SizeY<=0||!GEngine||!GEngine->GetMediumFont()||!GWhiteTexture)return;
    const FLayout Layout(V,C.SizeX,C.SizeY);
    FDelvePanel(Hud,C,V,Layout).Paint();
}
}
