#include "CryptChest.h"
#include "Folio.h"
#include "CryptLoot.h"
#include "YardMenuArt.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"

namespace RegiaChestUI
{
using namespace RegiaYardUI;

struct FRegion
{
    float X,Y,W,H,Corner=6;
    float CY()const{return Y+H*.5f;}
    bool Contains(float U,float V)const
    {
        if(U<X||U>=X+W||V<Y||V>=Y+H)return false;
        const float Cut=FMath::Min(Corner*CornerScale,.5f*FMath::Min(W,H));
        return FMath::Min(U-X,X+W-U)+FMath::Min(V-Y,Y+H-V)>=Cut;
    }
};

// Keep the weapon order and all eleven choices visible even in a tall window.
// A row is a preview. Only the two distinct actions can change the profile.
struct FLayout
{
    enum { Equip=FCryptProfile::WeaponCount, Improve, Back, Count };
    static constexpr float Margin=45,Height=790;
    static constexpr int32 Rows=4;
    static int32 Across(int32 I,int32 Step)
    {
        constexpr int32 Slots=FCryptProfile::WeaponCount;
        const int32 Columns=(Slots+Rows-1)/Rows;
        const int32 To=((I/Rows+Step+Columns)%Columns)*Rows+I%Rows;
        return FMath::Min(Slots-1,To);
    }
    const bool Narrow;
    const float Width,K,Left,Top,ListW,PageX,PageW;
    FRegion Boxes[Count]{};

    FLayout(int32 SX,int32 SY):
        Narrow(SX<1.21f*SY),Width(Folio::On()?(Narrow?862.f:SX>=1.48f*SY?1320.f:1120.f):(Narrow?834.f:1148.f)),
        K(FMath::Min(SX/Width,SY/Height)),Left((SX-Width*K)*.5f),Top((SY-Height*K)*.5f),
        ListW(Folio::Iron()?(Narrow?336.f:Width==1320.f?568.f:470.f):Folio::On()?(Narrow?278.f:346.f):(Narrow?285.f:405.f)),
        PageX((Width==1320.f&&!Folio::Iron()?250.f:Margin)+ListW+(Folio::On()?52.f:36.f)),PageW(Width-PageX-Margin)
    {
        const float Step=(ListW+8.f)/3.f;
        for(int32 I=0;I<FCryptProfile::WeaponCount;++I)
        {
            if(Folio::Iron())Boxes[I]={Margin+(I/Rows)*Step,166.f+(I%Rows)*122.f,Step-8,115};
            else Boxes[I]={Width==1320.f?250.f:Margin,176.f+43*I,ListW,39};
        }
        const float Half=(PageW-12)*.5f;
        Boxes[Equip]={PageX,590,Half,55,9};
        Boxes[Improve]={PageX+Half+12,590,Half,55,9};
        Boxes[Back]={Width-Margin-151,693,151,52,9};
        if(Folio::On())for(auto& B:Boxes)B.Corner=0;
    }

    int32 Hit(float X,float Y)const
    {
        for(int32 I=0;I<Count;++I)
            if(Boxes[I].Contains((X-Left)/K,(Y-Top)/K))return I;
        return INDEX_NONE;
    }
};

static bool CanEquip(const FCryptProfile& Home,int32 I)
{
    return I!=Home.Equipped&&Home.Ranks[I]>0&&CryptLoot::Valid(Home);
}

struct FPanel final : FPaint
{
    const FLayout& L;
    const FCryptProfile& Home;
    const int32 Focus,Hover;
    const bool PT,Pad;

    FPanel(AHUD& Owner,UCanvas& Canvas,const FLayout& Layout,const FCryptProfile& Profile,
        int32 Index,int32 Hot,bool Portuguese,bool Controller):
        FPaint(Owner,Canvas,Layout.K,Layout.Left,Layout.Top),L(Layout),Home(Profile),
        Focus(Index),Hover(Hot),PT(Portuguese),Pad(Controller)
    {
        UseGuideType();
        FineLines=true;
    }

    const TCHAR* T(const TCHAR* EN,const TCHAR* BR)const{return PT?BR:EN;}

    #include "IronChest.inl"

    // A rack, an illuminated margin and a single costing sheet. Only the
    // existing profile commands below may equip or spend. The two samples
    // used to describe a fitting never leave this draw call.
    void Workshop(uint32 NewWeapons,const FString& Notice)
    {
        const float W=L.Width,X=L.PageX,R=L.PageW,Start=L.Boxes[0].X,Span=L.ListW;
        const int32 Rank=Home.Ranks[Focus];
        const bool Held=Home.Equipped==Focus,Full=Rank==FCryptProfile::MaxRank;
        const bool Ready=CryptLoot::CanImprove(Home,Focus),NeedBell=CryptLoot::NeedsBell(Home,Focus);
        const FName Id=CryptLoot::Weapon(Focus);
        const FCryptLoot Price=CryptLoot::Cost(Home,Focus);
        const bool Proof=!Rank&&(Id=="emberblade"||Id=="froststaff");
        const auto Num=[](int32 N){return FString::FromInt(N);};

        Folio::Shade(*this,.51f);
        Folio::Book(*this,15,14,W-30,L.Height-28);
        if(Start>120)
        {
            Folio::Print(*this,Folio::EPlate::Catacomb,25,24,Start-50,630,.50f,.57f);
            Folio::Border(*this,27,26,Start-54,626,Fade(Gold,.8f),1.3f);
            Gradient(25,24,Start-50,128,Fade(Ink,.7f),Fade(Ink,0));
            Folio::Seal(*this,Start*.5f,82,31);
        }
        Folio::Leaf(*this,X-23,24,W-X-1,630);
        if(Folio::Iron())IronRack(NewWeapons);
        else
        {
            Label(T(TEXT("MANGANA   /   ARMS"),TEXT("MANGANA   /   ARMAS")),Start,55,18,Gold,Span-38);
            Label(T(TEXT("Home chest"),TEXT("Baú de casa")),Start-2,94,48,Ivory,Span-34);
            Folio::Bookmark(*this,Start+Span-25,18,22,65,Folio::Wax);
            Diamond(Start+Span-14,48,5,Light,1.45f);
            Rect(Start,125,Span,1,Brass);
            const float EdgeX=Start+Span;
            Label(T(TEXT("Weapons"),TEXT("Armas")),Start,150,22,Gold,Span*.45f);
            if(Pad)
            {
                DPad(*this,1,EdgeX-44,150,Gold);
                DPad(*this,3,EdgeX-13,150,Gold);
            }
            else End(T(TEXT("W / S   ·   Wheel"),TEXT("W / S   ·   Roda")),EdgeX,150,18,Mist,Span*.52f);
            for(int32 I=0;I<FCryptProfile::WeaponCount;++I)
            {
                const auto& B=L.Boxes[I];
                const bool Selected=I==Focus,InHand=I==Home.Equipped;
                const int32 Level=Home.Ranks[I];
                const float CY=B.CY();
                const FTint TextColor=Folio::Row(*this,B.X,B.Y,B.W,B.H,Selected,Hover==I);
                const FName Rack=CryptLoot::Weapon(I);
                if(Rack!="sword"||!Folio::Roundel(*this,"swordkite",B.X+26,CY,34))
                    FMark(*this,B.X+26,CY,34).Item(Rack);
                const bool Fresh=Level==1&&(NewWeapons&(1u<<I));
                const float Tag=InHand?(PT?59.f:77.f):Fresh?52.f:Level?58.f:33.f;
                Label(CryptLoot::Label(I,PT),B.X+49,CY,22,!Selected&&!Level?Mist:TextColor,B.W-51-Tag);
                if(InHand)End(T(TEXT("In hand"),TEXT("Em uso")),EdgeX-7,CY,18,Up,Tag-8);
                else if(!Level)Lock(EdgeX-17,CY,Selected?Light:Smoke);
                else if(Fresh)End(T(TEXT("New"),TEXT("Nova")),EdgeX-6,CY,18,Light,Tag-7);
                else for(int32 N=0;N<FCryptProfile::MaxRank;++N)
                {
                    const float U=EdgeX-11-12*(FCryptProfile::MaxRank-1-N);
                    Diamond(U,CY,4.5f,Gold,1.3f);
                    if(N>=Level)Diamond(U,CY,3,Folio::Indigo,1.3f);
                }
            }
        }

        const float Radius=L.Narrow?50.f:61.f,NameX=X+2*Radius+18,Space=X+R-NameX;
        if(Folio::Iron())Disk(X+Radius,109,Radius+12,Fade(Mist,.15f),Fade(Mist,0),32);
        else
        {
            Disk(X+Radius,109,Radius+3,Folio::Script,Folio::Indigo,52);
            Arc(X+Radius,109,Radius-2,0,360,Gold,1.65f,54);
            Arc(X+Radius,109,Radius-7,0,360,Edge,1,54);
        }
        if(!Folio::Roundel(*this,Id=="sword"?FName("swordkite"):Id,X+Radius,109,1.81f*Radius))
        {
            FMark(*this,X+Radius,109,1.63f*Radius).Item(Id);
            if(Id=="sword")
            {
                FMark ShieldIcon(*this,X+Radius*1.42f,124,Radius);
                if(Folio::Iron())ShieldIcon.Item("kite");else ShieldIcon.Shield("kite");
            }
        }
        const FString Badge=Held?T(TEXT("EQUIPPED"),TEXT("EM USO")):
            Rank?T(TEXT("PREVIEW"),TEXT("PRÉVIA")):T(TEXT("LOCKED"),TEXT("BLOQUEADA"));
        Label(Badge,NameX,56,19,Folio::Rubric,Space*.50f);
        if(Rank)End(FString::Printf(TEXT("%s %d / %d"),T(TEXT("Rank"),TEXT("Nível")),Rank,FCryptProfile::MaxRank),
            X+R,56,19,Folio::Sepia,.47f*Space);
        Label(CryptLoot::Label(Focus,PT),NameX-1,94,39,Folio::Script,Space);
        Folio::TextBlock(*this,CryptLoot::Style(Focus,PT),NameX,123,Space,52,22,Folio::Sepia,0,false);
        Rect(X,185,R,1,Folio::Ruling);

        const auto Equipped=T(TEXT("In hand"),TEXT("Em uso"));
        Label(Equipped,X,208,19,Folio::Sepia,.28f*R);
        End(CryptLoot::Label(Home.Equipped,PT),X+R,208,22,Folio::Script,.69f*R);
        Rect(X,231,R,1,Folio::Ruling);
        if(Rank)
        {
            // Isolate the selected weapon. A rank multiplier says nothing
            // about the base damage or cadence of the equipped alternative.
            FCryptProfile Now=Home;
            Now.Equipped=Focus;
            FCryptProfile Next=Now;
            if(!Full)++Next.Ranks[Focus];
            const float A=X+.735f*R;
            Label(T(TEXT("RANK EFFECT"),TEXT("EFEITO DO NÍVEL")),X,254,18,Folio::Rubric,.53f*R);
            End(T(TEXT("Now"),TEXT("Atual")),A,254,18,Folio::Sepia,.175f*R);
            End(Full?T(TEXT("Max"),TEXT("Máximo")):T(TEXT("Next"),TEXT("Próximo")),X+R,254,18,Folio::Sepia,.22f*R);
            const auto Effect=[&](float Y,const TCHAR* Name,float From,float To)
            {
                Label(Name,X,Y,21,Folio::Script,.56f*R);
                End(FString::Printf(TEXT("%+d%%"),FMath::RoundToInt((From-1)*100)),A,Y,22,Folio::Script,.165f*R);
                End(Full?FString(TEXT("—")):FString::Printf(TEXT("%+d%%"),FMath::RoundToInt((To-1)*100)),
                    X+R,Y,22,Folio::Verdigris,.22f*R);
            };
            Effect(284,T(TEXT("Damage bonus"),TEXT("Bônus de dano")),CryptLoot::Power(Now),CryptLoot::Power(Next));
            if(Id=="sword")Effect(315,T(TEXT("Guard stamina cost"),TEXT("Vigor gasto na guarda")),
                CryptLoot::GuardCost(Now),CryptLoot::GuardCost(Next));
            else if(Id=="longsword")Effect(315,T(TEXT("Heavy miss recovery"),TEXT("Recuperação após errar")),
                CryptLoot::Recovery(Now),CryptLoot::Recovery(Next));
            else Label(T(TEXT("Relative to this weapon at rank 1."),TEXT("Em relação a esta arma no nível 1.")),
                X,315,18,Folio::Sepia,R);
        }
        else
        {
            Label(T(TEXT("UNLOCK THE KIT"),TEXT("DESBLOQUEAR O CONJUNTO")),X,257,19,Folio::Rubric,R);
            Folio::TextBlock(*this,NeedBell?
                T(TEXT("Bring home a guardian’s bell as proof. It stays in the chest."),
                  TEXT("Traga o sino de um guardião como prova. Ele fica no baú.")):
                Proof?T(TEXT("Your bell proves the victory. Only materials are spent."),
                    TEXT("Seu sino comprova a vitória. Só os materiais serão gastos.")):
                T(TEXT("Use the stored materials below. Equip the weapon separately."),
                    TEXT("Use os materiais do baú. Depois, equipe a arma.")),X,275,R,59,21,Folio::Script);
        }

        const float A=X+.48f*R,B=X+.68f*R;
        Rect(X-4,349,R+8,34,Fade(Folio::Sepia,.125f));
        Label(TEXT("Material"),X+5,366,18,Folio::Sepia,.22f*R);
        End(T(TEXT("Stored"),TEXT("Guardado")),A,366,18,Folio::Sepia,.22f*R);
        End(T(TEXT("Cost"),TEXT("Custo")),B,366,18,Folio::Sepia,.16f*R);
        End(T(TEXT("After"),TEXT("Saldo")),X+R-5,366,18,Folio::Sepia,.275f*R);
        const auto Stock=[&](FName Icon,float Y,const TCHAR* What,int32 Have,int32 Spend)
        {
            const float Added=R>=422&&Folio::Roundel(*this,Icon,X+17,Y,29)?32.f:0.f;
            Label(What,X+5+Added,Y,22,Folio::Script,.22f*R-Added);
            End(Num(Have),A,Y,22,Folio::Script,.22f*R);
            End(Full?FString(TEXT("—")):Num(Spend),B,Y,22,Spend?Folio::Rubric:Folio::Sepia,.16f*R);
            const int32 Rest=Have-Spend;
            const auto Prefix=T(TEXT("Need"),Rest==-1?TEXT("Falta"):TEXT("Faltam"));
            End(Rest<0?FString::Printf(TEXT("%s %d"),Prefix,-Rest):Num(Rest),X+R-5,Y,22,
                Rest<0?(Folio::Iron()?Down:Folio::Rubric):Spend?Folio::Verdigris:Folio::Sepia,.275f*R);
            Rect(X,Y+18,R,1,Folio::Ruling);
        };
        Stock("ingot",402,T(TEXT("Iron"),TEXT("Ferro")),Home.Chest.Iron,Price.Iron);
        Stock("silver",442,T(TEXT("Silver"),TEXT("Prata")),Home.Chest.Silver,Price.Silver);
        Stock("amber",482,T(TEXT("Amber"),TEXT("Âmbar")),Home.Chest.Amber,Price.Amber);

        const auto Metric=[&](int32 I,const TCHAR* Title,int32 N)
        {
            const float U=X+(I+.5f)*R/3;
            if(I)Rect(X+I*R/3,516,1,48,Folio::Ruling);
            Mid(Title,U,525,18,Folio::Sepia,R/3-14);
            const bool BellMark=I==2&&Folio::Roundel(*this,"trophy",U-17,552,25);
            Mid(Num(N),U+(BellMark?13:0),553,24,Folio::Script,R/3-(BellMark?56:14));
        };
        Metric(0,T(TEXT("Deepest floor"),TEXT("Andar mais fundo")),Home.BestFloor);
        Metric(1,T(TEXT("Safe returns"),TEXT("Retornos")),Home.Returns);
        Metric(2,T(TEXT("Bells kept"),TEXT("Sinos no baú")),Home.Chest.Trophies);

        const auto Action=[&](int32 Index,const TCHAR* Key,const TCHAR* Value,bool Enabled,bool Primary)
        {
            const auto& D=L.Boxes[Index];
            const auto C=Folio::Button(*this,D.X,D.Y,D.W,D.H,Hover==Index,Enabled,Primary,Index!=FLayout::Back);
            const float BadgeW=!Enabled?0.f:Pad?33.f:48.f;
            if(Enabled)
            {
                Folio::Border(*this,D.X+10,D.CY()-14,BadgeW-4,28,Fade(C,.7f));
                Mid(Key,D.X+8+BadgeW*.5f,D.CY(),17.5f,C,BadgeW-9);
            }
            Mid(Value,D.X+(D.W+BadgeW)*.5f,D.CY(),22,C,D.W-BadgeW-22);
        };
        const auto Equip=!Rank?T(TEXT("Locked"),TEXT("Bloqueada")):Held?
            T(TEXT("Equipped"),TEXT("Em uso")):T(TEXT("Equip"),TEXT("Equipar"));
        const auto Improve=Full?T(TEXT("Maximum rank"),TEXT("Nível máximo")):
            NeedBell?T(TEXT("Need a bell"),TEXT("Falta um sino")):
            !Ready?T(TEXT("Need materials"),TEXT("Faltam materiais")):
            !Rank?T(TEXT("Unlock"),TEXT("Desbloquear")):T(TEXT("Improve"),TEXT("Melhorar"));
        Action(FLayout::Equip,Pad?TEXT("A"):TEXT("Enter"),Equip,CanEquip(Home,Focus),!Held);
        Action(FLayout::Improve,Pad?TEXT("Y"):TEXT("F"),Improve,Ready,Held||!Rank);
        Action(FLayout::Back,Pad?TEXT("B"):TEXT("Esc"),T(TEXT("Close"),TEXT("Fechar")),true,false);

        Folio::Band(*this,37,672,W-74,Fade(Brass,.7f),.81f);
        const float Room=L.Boxes[FLayout::Back].X-68;
        Label(T(TEXT("Last deposit"),TEXT("Último depósito")),45,706,19,Gold,143);
        const auto Goods=Home.Receipt.Empty()?FString(T(TEXT("None yet"),TEXT("Nenhum"))):
            CryptLoot::Summary(Home.Receipt,PT);
        Label(Goods,202,706,21,Ivory,Room-157);
        if(!Notice.IsEmpty())Label(Notice,45,740,21,Light,Room);
        else Label(T(TEXT("The chest is safe. Bring the satchel home alive to keep its contents."),
                     TEXT("O baú é seguro. Volte com vida para guardar o que está na bolsa.")),45,740,20,Mist,Room);
    }

    void Heading()
    {
        Rect(-Left/Scale,-Top/Scale,Surface.SizeX/Scale,Surface.SizeY/Scale,Fade(Ink,.55f));
        Plate(16,14,L.Width-32,L.Height-28,Brass,Fade(Ink,.95f),15,1.6f);

        // Iron-bound lid, two straps and a brass escutcheon.
        FMark M(*this,81,66,78);
        M.Q(9,47,91,47,88,82,12,82,Brass,Slate);
        M.Q(9,43,18,21,82,21,91,43,Honey,Brass);
        for(float X:{25.f,75.f})
        {
            M.L(X,22,X,81,Ink,9);
            M.L(X,22,X,81,Gold,5);
            M.Dot(X,34,2,Ink,Slate);
            M.Dot(X,69,2,Ink,Slate);
        }
        M.L(10,81,90,81,Brass,4);
        M.L(9,44,91,44,Ink,5);
        M.Jewel(50,48,14,Light);
        M.Jewel(50,48,10,Honey);
        M.Dot(50,46,3.5f,Ink,Ink);
        M.L(50,47,50,54,Ink,4);
        Label(TEXT("MANGANA"),136,45,18,Gold,171);
        Label(T(TEXT("Home chest"),TEXT("Baú de casa")),134,80,44,Ivory,L.Narrow?224:305);

        const float Span=L.Narrow?137.f:185.f;
        const auto Stat=[&](int32 I,const TCHAR* Caption,int32 Number)
        {
            const float X=L.Width-L.Margin-(2.5f-I)*Span;
            if(I)Diamond(X-Span*.5f,66,3,Brass,2);
            Mid(Caption,X,46,19,Mist,Span-15);
            Mid(FString::FromInt(Number),X,81,32,Gold,Span-14);
        };
        Stat(0,T(TEXT("Deepest floor"),TEXT("Andar mais fundo")),Home.BestFloor);
        Stat(1,T(TEXT("Safe returns"),TEXT("Retornos")),Home.Returns);
        Stat(2,T(TEXT("Bells"),TEXT("Sinos")),Home.Chest.Trophies);
        FlowerRule(L.Margin,119,L.Width-2*L.Margin);
    }

    void Lock(float X,float Y,FTint Colour)
    {
        Arc(X,Y-2,5,180,360,Colour,2,10);
        Cut(X-8,Y-2,16,11,Colour,Colour,2);
        Diamond(X,Y+3,1.7f,Ink,1.5f);
    }

    void Weapons(uint32 NewWeapons)
    {
        const float Right=L.Margin+L.ListW;
        Label(T(TEXT("Weapons"),TEXT("Armas")),L.Margin,148,31,Ivory,128);
        if(Pad)
        {
            DPad(*this,1,Right-46,149,Gold);
            DPad(*this,3,Right-14,149,Gold);
        }
        else End(T(TEXT("W / S   ·   Wheel"),TEXT("W / S   ·   Roda")),Right-4,149,19,Mist,L.ListW-142);
        Line(Right+18,140,Right+18,644,Edge);
        for(int32 I=0;I<FCryptProfile::WeaponCount;++I)
        {
            const auto& B=L.Boxes[I];
            const bool On=I==Focus,Held=Home.Equipped==I;
            const int32 Rank=Home.Ranks[I];
            if(On)Cut(B.X,B.Y,B.W,B.H,Light,Honey,B.Corner);
            else if(I==Hover)Plate(B.X,B.Y,B.W,B.H,Gold,Slate,B.Corner);
            else Cut(B.X,B.Y,B.W,B.H,Slate,Fade(Slate,.58f),B.Corner);
            if(On)Disk(B.X+24,B.CY(),17,Slate,Ink);
            FMark(*this,B.X+24,B.CY(),30).Item(CryptLoot::Weapon(I));
            Label(CryptLoot::Label(I,PT),B.X+49,B.CY(),22,On?Ink:Rank?Ivory:Mist,B.W-135);
            if(Held)End(T(TEXT("Equipped"),TEXT("Em uso")),Right-11,B.CY(),18,On?Ink:Up,68);
            else if(!Rank)Lock(Right-24,B.CY(),On?Ink:Mist);
            else if(Rank==1&&(NewWeapons&(1u<<I)))
                End(T(TEXT("New"),TEXT("Nova")),Right-11,B.CY(),18,On?Ink:Light,68);
            else for(int32 N=0;N<FCryptProfile::MaxRank;++N)
            {
                const float X=Right-17-14*(FCryptProfile::MaxRank-1-N);
                Diamond(X,B.CY(),5,On?Ink:Gold,1.3f);
                if(N>=Rank)Diamond(X,B.CY(),3.6f,On?Honey:Slate,1.3f);
            }
        }
    }

    void Preview()
    {
        const int32 Rank=Home.Ranks[Focus];
        const float X=L.PageX,W=L.PageW,R=L.Narrow?46.f:58.f;
        const float NameX=X+2*R+15,Space=X+W-NameX;
        Disk(X+R,198,R,Slate,Ink,48);
        Arc(X+R,198,R-1,0,360,Brass,1.6f,48);
        FMark(*this,X+R,198,1.52f*R).Item(CryptLoot::Weapon(Focus));
        if(CryptLoot::Weapon(Focus)=="sword")FMark(*this,X+1.42f*R,213,R).Shield("kite");
        if(Rank)
            Label(PT?FString::Printf(TEXT("Nível %d de %d"),Rank,FCryptProfile::MaxRank):
                FString::Printf(TEXT("Rank %d of %d"),Rank,FCryptProfile::MaxRank),NameX,152,20,Gold,Space);
        else Label(T(TEXT("Locked"),TEXT("Bloqueada")),NameX,152,20,Gold,Space);
        Label(CryptLoot::Label(Focus,PT),NameX,190,37,Ivory,Space);
        Paragraph(CryptLoot::Style(Focus,PT),NameX,231,Space,21,Mist,2);

        const auto Caption=CryptLoot::NeedsBell(Home,Focus)?T(TEXT("Trophy required · you keep it"),TEXT("Troféu necessário · fica no baú")):
            !Rank?T(TEXT("Unlock"),TEXT("Desbloquear")):
            Rank==FCryptProfile::MaxRank?T(TEXT("Maximum rank"),TEXT("Nível máximo")):
                T(TEXT("Next rank"),TEXT("Próximo nível"));
        Plate(X,278,W,79,Edge,Slate,8);
        const FString Benefit=CryptLoot::Benefit(Home,Focus,PT);
        FString Damage,Fitting;
        if(Measure(Benefit,23)>W-32&&Benefit.Split(TEXT(" · "),&Damage,&Fitting))
        {
            Label(Caption,X+16,300,19,Gold,W*.39f);
            End(Damage,X+W-16,300,21,Ivory,W*.53f);
            Label(Fitting,X+16,331,21,Ivory,W-32);
        }
        else
        {
            Label(Caption,X+16,300,19,Gold,W-32);
            Label(Benefit,X+16,331,23,Ivory,W-32);
        }
    }

    void Materials()
    {
        const FCryptLoot Cost=CryptLoot::Cost(Home,Focus);
        const float X=L.PageX,W=L.PageW;
        const float Stock=X+.49f*W,Price=X+.69f*W,After=X+W-9;
        Label(TEXT("Material"),X+9,389,19,Gold,.23f*W);
        End(T(TEXT("Stored"),TEXT("Guardado")),Stock,389,19,Gold,.23f*W);
        End(T(TEXT("Cost"),TEXT("Custo")),Price,389,19,Gold,.17f*W);
        End(T(TEXT("After"),TEXT("Saldo")),After,389,19,Gold,.25f*W);
        const auto Row=[&](int32 I,const TCHAR* Name,int32 Have,int32 Spend)
        {
            const float Y=436.f+51*I;
            const bool Short=Spend>Have;
            Line(X,Y-26,X+W,Y-26,Edge);
            Label(Name,X+9,Y,23,Ivory,.23f*W);
            End(FString::FromInt(Have),Stock,Y,23,Ivory,.23f*W);
            End(FString::FromInt(Spend),Price,Y,23,Short?Down:Spend?Gold:Mist,.17f*W);
            if(Short)End(FString::Printf(TEXT("%s %d"),T(TEXT("Need"),Spend-Have==1?TEXT("Falta"):TEXT("Faltam")),
                Spend-Have),After,Y,22,Down,.25f*W);
            else End(FString::FromInt(Have-Spend),After,Y,23,Spend?Up:Mist,.25f*W);
        };
        Row(0,T(TEXT("Iron"),TEXT("Ferro")),Home.Chest.Iron,Cost.Iron);
        Row(1,T(TEXT("Silver"),TEXT("Prata")),Home.Chest.Silver,Cost.Silver);
        Row(2,T(TEXT("Amber"),TEXT("Âmbar")),Home.Chest.Amber,Cost.Amber);
        Line(X,564,X+W,564,Edge);
    }

    void Button(int32 Index,const TCHAR* Key,const TCHAR* Action,bool Enabled)
    {
        const auto& B=L.Boxes[Index];
        const bool Hot=Enabled&&Hover==Index;
        if(Hot)Cut(B.X,B.Y,B.W,B.H,Light,Honey,B.Corner);
        else Plate(B.X,B.Y,B.W,B.H,Enabled?Brass:Edge,Enabled?Slate:Ink,B.Corner);
        if(!Enabled)
        {
            Mid(Action,B.X+B.W*.5f,B.CY(),21,Mist,B.W-18);
            return;
        }
        const float KeyW=Pad?33.f:44.f;
        Cut(B.X+10,B.CY()-16,KeyW,32,Hot?Ink:Light,Hot?Slate:Honey,5);
        Mid(Key,B.X+10+KeyW*.5f,B.CY(),18,Hot?Ivory:Ink,KeyW-5);
        Mid(Action,B.X+(B.W+KeyW+10)*.5f,B.CY(),22,Hot?Ink:Ivory,B.W-KeyW-27);
    }

    void Actions(const FString& Notice)
    {
        const int32 Rank=Home.Ranks[Focus];
        const auto Equip=!Rank?T(TEXT("Locked"),TEXT("Bloqueada")):Home.Equipped==Focus?
            T(TEXT("Equipped"),TEXT("Em uso")):T(TEXT("Equip"),TEXT("Equipar"));
        const bool Ready=CryptLoot::CanImprove(Home,Focus);
        const auto Improve=Rank==FCryptProfile::MaxRank?T(TEXT("Maximum rank"),TEXT("Nível máximo")):
            CryptLoot::NeedsBell(Home,Focus)?T(TEXT("Need a bell"),TEXT("Falta um sino")):
            !Ready?T(TEXT("Need materials"),TEXT("Faltam materiais")):
            !Rank?T(TEXT("Unlock"),TEXT("Desbloquear")):T(TEXT("Improve"),TEXT("Melhorar"));
        Button(FLayout::Equip,Pad?TEXT("A"):TEXT("Enter"),Equip,CanEquip(Home,Focus));
        Button(FLayout::Improve,Pad?TEXT("Y"):TEXT("F"),Improve,Ready);
        Rule(L.Margin,668,L.Width-2*L.Margin,Brass);
        Button(FLayout::Back,Pad?TEXT("B"):TEXT("Esc"),T(TEXT("Close"),TEXT("Fechar")),true);

        const float Space=L.Boxes[FLayout::Back].X-L.Margin-22;
        Label(T(TEXT("Last deposit"),TEXT("Último depósito")),L.Margin,701,20,Gold,141);
        const FString Receipt=Home.Receipt.Empty()?FString(T(TEXT("None yet"),TEXT("Nenhum"))):
            CryptLoot::Summary(Home.Receipt,PT);
        Label(Receipt,L.Margin+151,701,21,Ivory,Space-151);
        if(!Notice.IsEmpty())Label(Notice,L.Margin,737,22,Light,Space);
        else Label(T(TEXT("Return alive to keep what you find."),TEXT("Volte com vida para guardar o que encontrar.")),
            L.Margin,737,21,Mist,Space);
    }
};
}

bool FCryptChest::VerifyLayout(FString& Report)
{
    using namespace RegiaChestUI;
    if(!Folio::Iron())return true;
    // Exercise the exact pointer conversion and the partial bottom row.
    int32 Count=0;
    bool Ok=FLayout::Across(0,1)==4&&FLayout::Across(4,1)==8&&
        FLayout::Across(8,1)==0&&FLayout::Across(0,-1)==8&&
        FLayout::Across(7,1)==10&&FLayout::Across(10,-1)==6;
    const FIntPoint Views[]={{960,1080},{1024,768},{1024,846},{1024,847},{1280,720},
        {1440,900},{1600,900},{1920,1080},{2560,1080},{3440,1440},{5120,1440}};
    for(const auto& Size:Views)
    {
        const FLayout L(Size.X,Size.Y);
        const auto Probe=[&](float X,float Y,int32 Expected)
        {
            ++Count;
            if(L.Hit(L.Left+X*L.K,L.Top+Y*L.K)!=Expected)Ok=false;
        };
        for(int32 I=0;I<FLayout::Count;++I)
        {
            const auto B=L.Boxes[I];
            if(B.X<0||B.Y<0||B.W<=0||B.H<=0||B.X+B.W>L.Width||B.Y+B.H>L.Height)Ok=false;
            const float U=B.X+B.W*.5f,V=B.CY();
            for(float A:{B.X+.25f,U,B.X+B.W-.25f})
                for(float D:{B.Y+.25f,V,B.Y+B.H-.25f})Probe(A,D,I);
            Probe(B.X-.25f,V,INDEX_NONE);Probe(B.X+B.W+.25f,V,INDEX_NONE);
            Probe(U,B.Y-.25f,INDEX_NONE);Probe(U,B.Y+B.H+.25f,INDEX_NONE);
        }
        const auto& Last=L.Boxes[FCryptProfile::WeaponCount-1];
        Probe(Last.X+Last.W*.5f,Last.CY()+122.f,INDEX_NONE);
    }
    Report+=FString::Printf(TEXT("%s iron chest regions %d\n"),Ok?TEXT("PASS"):TEXT("FAILED"),Count);
    return Ok;
}

void FCryptChest::Show(const FCryptProfile& Home)
{
    Open=true;
    Pad=false;
    Selected=FMath::Clamp(Home.Equipped,0,FCryptProfile::WeaponCount-1);
    Hover=INDEX_NONE;
    LastMouse=FVector2D(-1.,-1.);
}

void FCryptChest::Close()
{
    Open=false;
}

ECryptChestCommand FCryptChest::Tick(APlayerController& PC,const FCryptProfile& Home,bool PT)
{
    using namespace RegiaChestUI;
    using Command=ECryptChestCommand;
    if(!Open)return Command::None;
    const auto Press=[&](const FKey& Key){return PC.WasInputKeyJustPressed(Key);};
    if(Press(EKeys::Escape)||Press(EKeys::Gamepad_FaceButton_Right)||Press(EKeys::RightMouseButton))
        return Command::Close;

    const bool Click=Press(EKeys::LeftMouseButton);
    const bool Accept=Press(EKeys::Gamepad_FaceButton_Bottom),Upgrade=Press(EKeys::Gamepad_FaceButton_Top);
    const int32 Stick=int32(Press(EKeys::Gamepad_DPad_Down))-int32(Press(EKeys::Gamepad_DPad_Up));
    const int32 Keys=int32(Press(EKeys::Down)||Press(EKeys::S))-int32(Press(EKeys::Up)||Press(EKeys::W));
    const int32 PadX=Folio::Iron()?int32(Press(EKeys::Gamepad_DPad_Right))-int32(Press(EKeys::Gamepad_DPad_Left)):0;
    const int32 KeyX=Folio::Iron()?int32(Press(EKeys::D)||Press(EKeys::Right))-int32(Press(EKeys::A)||Press(EKeys::Left)):0;
    const int32 Wheel=int32(Press(EKeys::MouseScrollDown))-int32(Press(EKeys::MouseScrollUp));
    float X=0,Y=0;
    const bool Mouse=PC.GetMousePosition(X,Y);
    const bool Moved=Mouse&&LastMouse.X>=0&&FVector2D::DistSquared(LastMouse,FVector2D(X,Y))>1.;
    if(Mouse)LastMouse=FVector2D(X,Y);
    if(Stick||PadX||Accept||Upgrade)Pad=true;
    else if(Click||Wheel||Keys||KeyX||Moved||Press(EKeys::Enter)||Press(EKeys::F))Pad=false;
    if(PC.bShowMouseCursor==Pad)PC.SetShowMouseCursor(!Pad);

    int32 SX=0,SY=0;
    PC.GetViewportSize(SX,SY);
    if(!Mouse||Pad||Keys||KeyX||Wheel||Press(EKeys::P)||SX<2||SY<2)Hover=INDEX_NONE;
    else if(Click||Moved||Hover!=INDEX_NONE)Hover=FLayout(SX,SY).Hit(X,Y);
    if(Click&&Hover==FLayout::Back)return Command::Close;

    // Crossing another row on the way to an action must not retarget spending.
    if(Click&&Hover>=0&&Hover<FCryptProfile::WeaponCount)
    {
        Selected=Hover;
        return Command::None;
    }
    if(PadX||KeyX)
    {
        Selected=FLayout::Across(Selected,PadX?PadX:KeyX);
        return Command::None;
    }
    const int32 Step=Stick?Stick:Keys?Keys:Wheel;
    if(Step)
    {
        Selected=(Selected+Step+FCryptProfile::WeaponCount)%FCryptProfile::WeaponCount;
        return Command::None;
    }
    if(Accept||Press(EKeys::Enter)||(Click&&Hover==FLayout::Equip))
        return CanEquip(Home,Selected)?Command::Equip:Command::None;
    if(Upgrade||Press(EKeys::F)||(Click&&Hover==FLayout::Improve))
        return CryptLoot::CanImprove(Home,Selected)?Command::Improve:Command::None;
    return Command::None;
}

void FCryptChest::Draw(AHUD& Hud,UCanvas& Canvas,const FCryptProfile& Home,bool PT,const FString& Notice)
{
    using namespace RegiaChestUI;
    if(!Open||Canvas.SizeX<2||Canvas.SizeY<2||!GEngine||!GEngine->GetMediumFont()||!GWhiteTexture)return;
    const FLayout Layout(Canvas.SizeX,Canvas.SizeY);
    FPanel Panel(Hud,Canvas,Layout,Home,Selected,Hover,PT,Pad);
    if(RegiaYardUI::Folio::On())Panel.Workshop(NewWeapons,Notice);
    else
    {
        Panel.Heading();
        Panel.Weapons(NewWeapons);
        Panel.Preview();
        Panel.Materials();
        Panel.Actions(Notice);
    }
    Panel.Flush();
}
