#include "CryptChest.h"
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

// Keep the weapon order and all eleven rows in view even in a tall window.
// A row is a preview. Only the two distinct actions can change the profile.
struct FLayout
{
    enum { Equip=FCryptProfile::WeaponCount, Improve, Back, Count };
    static constexpr float Margin=45,Height=790;
    const bool Narrow;
    const float Width,K,Left,Top,ListW,PageX,PageW;
    FRegion Boxes[Count]{};

    FLayout(int32 SX,int32 SY):
        Narrow(SX<1.21f*SY),Width(Narrow?834.f:1148.f),
        K(FMath::Min(SX/Width,SY/Height)),Left((SX-Width*K)*.5f),Top((SY-Height*K)*.5f),
        ListW(Narrow?285.f:405.f),PageX(Margin+ListW+36),PageW(Width-PageX-Margin)
    {
        for(int32 I=0;I<FCryptProfile::WeaponCount;++I)
            Boxes[I]={Margin,176.f+43*I,ListW,39};
        const float Half=(PageW-12)*.5f;
        Boxes[Equip]={PageX,590,Half,55,9};
        Boxes[Improve]={PageX+Half+12,590,Half,55,9};
        Boxes[Back]={Width-Margin-151,693,151,52,9};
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
    const int32 Wheel=int32(Press(EKeys::MouseScrollDown))-int32(Press(EKeys::MouseScrollUp));
    float X=0,Y=0;
    const bool Mouse=PC.GetMousePosition(X,Y);
    const bool Moved=Mouse&&LastMouse.X>=0&&FVector2D::DistSquared(LastMouse,FVector2D(X,Y))>1.;
    if(Mouse)LastMouse=FVector2D(X,Y);
    if(Stick||Accept||Upgrade)Pad=true;
    else if(Click||Wheel||Keys||Moved||Press(EKeys::Enter)||Press(EKeys::F))Pad=false;
    if(PC.bShowMouseCursor==Pad)PC.SetShowMouseCursor(!Pad);

    int32 SX=0,SY=0;
    PC.GetViewportSize(SX,SY);
    if(!Mouse||Pad||Keys||Wheel||Press(EKeys::P)||SX<2||SY<2)Hover=INDEX_NONE;
    else if(Click||Moved||Hover!=INDEX_NONE)Hover=FLayout(SX,SY).Hit(X,Y);
    if(Click&&Hover==FLayout::Back)return Command::Close;

    // Crossing another row on the way to an action must not retarget spending.
    if(Click&&Hover>=0&&Hover<FCryptProfile::WeaponCount)
    {
        Selected=Hover;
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
    Panel.Heading();
    Panel.Weapons(NewWeapons);
    Panel.Preview();
    Panel.Materials();
    Panel.Actions(Notice);
    Panel.Flush();
}
