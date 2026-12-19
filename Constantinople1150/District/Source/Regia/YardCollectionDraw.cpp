#include "YardCollectionDraw.h"
#include "YardCollection.h"
#include "Yard.h"
#include "YardMenuArt.h"
#include "Misc/CommandLine.h"

namespace RegiaCollectionUI
{
using namespace RegiaYardUI;

// The model is the subject. Keeping every word in the two outer strips
// leaves the full diagonal available for spear points and bow tips.
struct FPage : FPaint
{
    const FYard& Game;
    const FYardCollection& Collection;
    const int32 Index;
    const bool PT,Pad,Auto;
    const FName Id;
    const FYardItem* Piece;
    const float W,H,Centre,LeftEdge,RightEdge,Span;

    FPage(AHUD& Owner,UCanvas& Canvas,const FYard& InGame,const FYardCollection& InCollection,
          int32 Selected,bool Turning,float Unit):
        FPaint(Owner,Canvas,Unit,0.f,0.f),Game(InGame),Collection(InCollection),Index(Selected),
        PT(Game.Portuguese),Pad(Game.UsingPad),Auto(Turning),Id(FYardCollection::Items()[Index]),
        Piece(Game.Items.Find(Id)),W(Canvas.SizeX/Unit),H(Canvas.SizeY/Unit),Centre(W*.5f),
        LeftEdge(FMath::Max(32.f,Centre-918.f)),RightEdge(W-LeftEdge),Span(W-2*LeftEdge)
    {
        UseGuideType();
        FineLines=true;
    }

    const TCHAR* T(const TCHAR* EN,const TCHAR* BR)const{return PT?BR:EN;}
    FString Number(double Value,int32 Digits=0)const
    {
        FString S=FString::Printf(TEXT("%.*f"),Digits,Value);
        if(PT)S.ReplaceInline(TEXT("."),TEXT(","));
        return S;
    }

    bool Flask()const{return Id=="red"||Id=="green"||Id=="blue";}
    bool Bolt()const{return Id=="bolt"||Id=="boltcase";}
    FString Title()const
    {
        if(Piece)return Piece->Name(PT);
        if(Id=="red")return T(TEXT("Healing flask"),TEXT("Frasco de cura"));
        if(Id=="blue")return T(TEXT("Mana flask"),TEXT("Frasco de mana"));
        if(Id=="green")return T(TEXT("Stamina flask"),TEXT("Frasco de vigor"));
        if(Id=="arrow")return T(TEXT("Arrow"),TEXT("Flecha"));
        if(Id=="bolt")return T(TEXT("Bolt"),TEXT("Virote"));
        return Bolt()?T(TEXT("Bolt case"),TEXT("Estojo de virotes")):
            T(TEXT("Quiver"),TEXT("Aljava"));
    }

    FString Slot()const
    {
        if(!Piece)
        {
            if(Flask())return T(TEXT("Supplies"),TEXT("Suprimentos"));
            if(Id=="arrow"||Id=="bolt")return T(TEXT("Ammunition"),TEXT("Munição"));
            return T(TEXT("Belt"),TEXT("Cinto"));
        }
        if(Piece->Slot=="weapon")
            return Piece->Hands==2?T(TEXT("Two hands"),TEXT("Duas mãos")):T(TEXT("One hand"),TEXT("Uma mão"));
        if(const auto* Label=Game.Slots.Find(Piece->Slot))return Label->Name(PT);
        return {};
    }

    FString Advice()const
    {
        if(Flask())return T(TEXT("All three flasks share a cooldown. Find cover before you drink."),
                            TEXT("Os três frascos compartilham a recarga. Procure abrigo antes de beber."));
        if(!Piece)
        {
            if(Id=="arrow")return T(TEXT("Draw the bow fully to send a faster arrow."),
                                     TEXT("Puxe a corda até o fim para lançar uma flecha mais veloz."));
            if(Id=="bolt")return T(TEXT("The first bolt is ready. Leave room to reload after the shot."),
                                    TEXT("O primeiro virote já está pronto. Deixe espaço para recarregar após o disparo."));
            return Bolt()?T(TEXT("Short bolts ride beside the tiller hand."),
                            TEXT("Os virotes curtos ficam ao alcance da mão que segura a coronha.")):
                          T(TEXT("The nocks sit above the rim so the archer can reach them by touch."),
                            TEXT("As ranhuras ficam acima da borda para que o arqueiro as encontre pelo tato."));
        }

        // Equipment without a special effect has only a generated shop
        // label in the inventory. Compare against a real alternative here.
        if(Piece->Family!="armor"||Id=="bracers"||Id=="robe")return Piece->Description(PT);
        const FYardItem* Lightest=Piece;
        const FYardItem* Strongest=Piece;
        for(const auto& Pair:Game.Items)
        {
            const auto& Candidate=Pair.Value;
            if(Candidate.Slot!=Piece->Slot)continue;
            if(Candidate.Weight<Lightest->Weight)Lightest=&Candidate;
            if(Candidate.Armor>Strongest->Armor)Strongest=&Candidate;
        }
        const FYardItem* Other=Lightest==Piece?Strongest:Lightest;
        if(Other==Piece)return Piece->Description(PT);
        const float Difference=Piece->Armor-Other->Armor;
        const FString Rating=(Difference>0?FString(TEXT("+")):FString())+Number(Difference);
        const FString Delta=Number(FMath::Abs(Piece->Weight-Other->Weight),2);
        const TCHAR* Relative=Piece->Weight>Other->Weight?T(TEXT("heavier"),TEXT("a mais")):
                                                            T(TEXT("lighter"),TEXT("a menos"));
        return FString(T(TEXT("Compared with "),TEXT("Em relação a ")))+Other->Name(PT)+
            TEXT("    ·    ")+Rating+T(TEXT(" armour"),TEXT(" de armadura"))+
            TEXT("    ·    ")+Delta+TEXT(" kg ")+Relative;
    }

    void Medallion()
    {
        const float X=LeftEdge+34,Y=51;
        Disk(X,Y,34,Slate,Ink,40);
        Arc(X,Y,34,0,360,Brass,1.3f,48);
        Arc(X,Y,30,9,171,Fade(Gold,.67f),1.f,24);
        Arc(X,Y,30,189,351,Fade(Gold,.67f),1.f,24);
        FMark Mark(*this,X,Y,45);
        if(Piece)Mark.Item(Id,Piece->Slot,Piece->Type);
        else if(Flask())Mark.Flask(Id);
        else Mark.Bow(Bolt()?"crossbow":"bow");
    }

    void Heading()
    {
        Gradient(0,0,W,111,Fade(Ink,.93f),Fade(Ink,0));
        Gradient(LeftEdge,101,Span*.5f,1,Fade(Brass,.88f),Fade(Brass,.1f),true);
        Gradient(Centre,101,Span*.5f,1,Fade(Brass,.1f),Fade(Brass,.88f),true);
        Medallion();
        const float X=LeftEdge+86,Width=Span*.381f-91;
        const FString Section=FString(T(TEXT("ARMOURY"),TEXT("ARSENAL")))+TEXT("     /     ")+Slot().ToUpper();
        Label(Section,X,25,17,Gold,Width);
        Label(Title(),X,62,42,Ivory,Width);

        // The selector skips unearned rewards. Keep its counter consecutive
        // without revealing them. Film and developer views include every item.
        const auto& All=FYardCollection::Items();
        int32 Count=All.Num(),Cursor=Index;
        if(!Game.Playback&&!FParse::Param(FCommandLine::Get(),TEXT("YardGallery")))
        {
            for(int32 I=0;I<All.Num();++I)
            {
                const auto* Entry=Game.Items.Find(All[I]);
                if(I==Index||!Entry||Entry->Price>=0||Game.Profile.Owned.Contains(All[I]))continue;
                --Count;
                if(I<Index)--Cursor;
            }
        }
        const float Step=FMath::Min(6.f,Span*.21f/FMath::Max(1,Count-1));
        Mid(FString::Printf(TEXT("%02d  %s  %02d"),Cursor+1,T(TEXT("of"),TEXT("de")),Count),
            Centre,39,25,Ivory,Span*.18f);
        for(int32 I=0;I<Count;++I)
        {
            const float At=Centre+(I-.5f*(Count-1))*Step;
            if(I==Cursor){Diamond(At,69,Step*.72f,Gold,2.f);continue;}
            if(FMath::Abs(I-Cursor)==1)continue;
            const float Radius=I%5==0?4.f:2.5f;
            Line(At,69-Radius,At,69+Radius,I<Cursor?Brass:Fade(Mist,.43f),1.35f);
        }
    }

    void Data()
    {
        struct FCell {FString Name,Value;};
        TArray<FCell,TInlineAllocator<4>> Cells;
        if(Piece)
        {
            if(Piece->Slot=="weapon")
            {
                Cells.Add({T(TEXT("BASE HIT"),TEXT("DANO BASE")),Number(Piece->Damage)});
                Cells.Add({T(TEXT("PIERCE"),TEXT("PERFURAÇÃO")),Number(Piece->Pierce*100)+TEXT("%")});
            }
            else if(Piece->Slot!="charm")
            {
                Cells.Add({T(TEXT("ARMOUR"),TEXT("ARMADURA")),Number(Piece->Armor)});
                if(Piece->Block>0.f)
                    Cells.Add({T(TEXT("BLOCK"),TEXT("BLOQUEIO")),Number(100*Piece->Block)+TEXT("%")});
            }
            Cells.Add({T(TEXT("WEIGHT"),TEXT("PESO")),Number(Piece->Weight,2)+TEXT(" kg")});
        }
        else if(Flask())
        {
            Cells.Add({T(TEXT("RESTORES"),TEXT("RECUPERA")),Number(Id=="red"?48.:Id=="blue"?55.:65.)});
            Cells.Add({T(TEXT("COOLDOWN"),TEXT("RECARGA")),Number(5.75,2)+TEXT(" s")});
        }
        else
        {
            Cells.Add({T(TEXT("USED WITH"),TEXT("USO")),Bolt()?T(TEXT("Crossbow"),TEXT("Besta")):
                                                                  T(TEXT("Bows"),TEXT("Arcos"))});
        }
        const FVector Dimensions=Collection.Extent()*2.;
        const bool Tall=Dimensions.Z>=FMath::Max(Dimensions.X,Dimensions.Y);
        const auto* MeasureName=Tall?T(TEXT("HEIGHT"),TEXT("ALTURA")):T(TEXT("SPAN"),TEXT("LARGURA"));
        Cells.Add({MeasureName,Number(Dimensions.GetMax(),1)+TEXT(" cm")});

        const float Size=FMath::Min(166.f,Span*.38f/Cells.Num());
        for(int32 I=0;I<Cells.Num();++I)
        {
            const float X=RightEdge-Size*(Cells.Num()-I-.5f);
            if(I>0)Line(X-Size*.5f,29,X-Size*.5f,74,Fade(Brass,.46f));
            Mid(Cells[I].Name,X,31,16,Gold,Size-10);
            Mid(Cells[I].Value,X,63,26,Ivory,Size-11);
        }
    }

    void Controls()
    {
        Gradient(0,H-118,W,118,Fade(Ink,0),Fade(Ink,.97f));
        const auto Tip=Advice();
        const float TipWidth=FMath::Min(Span*.76f,Measure(Tip,23.f));
        const float RuleWidth=(Span-TipWidth)*.5f-36.f;
        Mid(Tip,Centre,H-81,23,Ivory,TipWidth);
        Rule(LeftEdge,H-81,RuleWidth);
        Rule(RightEdge-RuleWidth,H-81,RuleWidth);
        Diamond(LeftEdge+RuleWidth+12,H-81,3.5f,Gold);
        Diamond(RightEdge-RuleWidth-12,H-81,3.5f,Gold);

        struct FBinding {const TCHAR* Key;const TCHAR* Help;};
        TArray<FBinding,TInlineAllocator<7>> Keys;
        Keys.Add({Pad?TEXT("D-pad"):TEXT(""),TEXT("Item")});
        if(Pad)Keys.Add({TEXT("RS"),T(TEXT("Turn and tilt"),TEXT("Girar e inclinar"))});
        else
        {
            Keys.Add({TEXT("A D"),T(TEXT("Turn"),TEXT("Girar"))});
            Keys.Add({TEXT("W S"),T(TEXT("Tilt"),TEXT("Inclinar"))});
        }
        Keys.Add({Pad?TEXT("LT RT"):T(TEXT("Wheel"),TEXT("Roda")),TEXT("Zoom")});
        Keys.Add({Pad?TEXT("A"):T(TEXT("Space"),TEXT("Espaço")),
                  Auto?T(TEXT("Pause"),TEXT("Pausar")):T(TEXT("Spin"),TEXT("Giro"))});
        Keys.Add({Pad?TEXT("Y"):TEXT("R"),T(TEXT("Reset"),TEXT("Redefinir"))});
        Keys.Add({Pad?TEXT("B"):TEXT("Esc"),T(TEXT("Back"),TEXT("Voltar"))});

        const float Cell=FMath::Min(211.f,Span/Keys.Num());
        for(int32 I=0;I<Keys.Num();++I)
        {
            const auto& Binding=Keys[I];
            const float X=Centre+Cell*(I-.5f*(Keys.Num()-1)),Y=H-35;
            const float KeyW=*Binding.Key?FMath::Clamp(Measure(Binding.Key,18)+19,33.f,Cell*.46f):53.f;
            const float TextW=FMath::Min(Measure(Binding.Help,20),Cell-KeyW-20);
            const float At=X-(KeyW+10+TextW)*.5f;
            Plate(At,Y-15,KeyW,30,Fade(Brass,.8f),Ink,4);
            if(*Binding.Key)Mid(Binding.Key,At+KeyW*.5f,Y,18,Gold,KeyW-9);
            else
            {
                // Arrowheads also work with the fallback system font.
                for(float Sign:{-1.f,1.f})
                {
                    const float U=At+KeyW*.5f+Sign*10;
                    Line(U-6,Y,U+6,Y,Gold,1.6f);
                    Line(U+6*Sign,Y,U+Sign,Y-5,Gold,1.6f);
                    Line(U+6*Sign,Y,U+Sign,Y+5,Gold,1.6f);
                }
            }
            Label(Binding.Help,At+KeyW+10,Y,20,Mist,TextW);
        }
    }
};
}

void FCollectionDisplay::Draw(AHUD& HUD,UCanvas& Canvas,const FYard& Game,
                              const FYardCollection& Collection,int32 Index,bool AutoTurn)
{
    if(!GEngine||!GEngine->GetMediumFont()||!GWhiteTexture||Canvas.SizeX<=0||Canvas.SizeY<=0||
       !FYardCollection::Items().IsValidIndex(Index)||!Collection.Triangles())return;
    const float Unit=FMath::Min(Canvas.SizeY/900.f,Canvas.SizeX/1140.f);
    RegiaCollectionUI::FPage Page(HUD,Canvas,Game,Collection,Index,AutoTurn,Unit);
    Page.Heading();
    Page.Data();
    Page.Controls();
    Page.Flush();
}
