#include "YardCollectionDraw.h"
#include "YardCollection.h"
#include "Yard.h"
#include "YardMenuArt.h"
#include "YardShowcase.h"
#include "FolioTurntable.h"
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
    const FolioTurntable::FLayout& Board;
    const float W,H,Centre,LeftEdge,RightEdge,Span;

    FPage(AHUD& Owner,UCanvas& Canvas,const FYard& InGame,const FYardCollection& InCollection,
          int32 Selected,bool Turning,const FolioTurntable::FLayout& Frame):
        FPaint(Owner,Canvas,Frame.Unit,0.f,0.f),Game(InGame),Collection(InCollection),Index(Selected),
        PT(Game.Portuguese),Pad(Game.UsingPad),Auto(Turning),Id(FYardCollection::Items()[Index]),
        Piece(Game.Items.Find(Id)),Board(Frame),W(Frame.W),H(Frame.H),Centre(W*.5f),
        LeftEdge(Frame.Left),RightEdge(Frame.Right),Span(Frame.Span)
    {
        UseGuideType(Folio::Polished());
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

        // Use a real comparison when there is no authored effect.
        if(!Piece->PlainArmour())return Piece->Description(PT);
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
        if(Other==Piece)return Game.Slots.FindChecked(Piece->Slot).Name(PT);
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

    void IlluminatedHeading()
    {
        const float End=Board.Tall?Board.Nav-154.f:Centre-Span*.12f;
        const float R=Board.Heading();
        // Tool marks sit outside the fitted object, even on the narrow layout.
        if(!Folio::Iron())for(float Side:{-1.f,1.f})for(float EndY:{-1.f,1.f})
        {
            const float U=Side<0?LeftEdge:RightEdge,V=EndY<0?R+27:H-Board.Footer()-27;
            const float K=-Side,J=-EndY;
            const auto BrassInk=Fade(Folio::Foil,.68f);
            Line(U,V,U+K*54,V,BrassInk);
            Line(U,V,U,V+J*54,BrassInk);
            Diamond(U,V,4,BrassInk);
            Diamond(U+K*11,V+J*11,3,BrassInk);
            Line(U+K*5,V+J*24,U+K*24,V+J*5,BrassInk);
        }
        Gradient(0,0,W,R,Folio::Indigo,Fade(Folio::Indigo,.89f));
        Folio::Band(*this,LeftEdge,R-3,Span,Folio::Foil,.83f);
        const float Y=Board.Tall?41.f:49.f;
        if(!Folio::Iron()&&!Folio::Roundel(*this,Id,LeftEdge+38,Y,72))
        {
            FMark Mark(*this,LeftEdge+38,Y,59);
            if(Piece)Mark.Item(Id,Piece->Slot,Piece->Type);
            else if(Flask())Mark.Flask(Id);
            else Mark.Bow(Bolt()?"crossbow":"bow");
        }
        const float X=LeftEdge+(Folio::Iron()?0.f:90.f);
        if(Folio::Polished())
        {
            // Match the inventory. The model is a study, not an equip action.
            FString Status=T(TEXT("Armoury"),TEXT("Arsenal"));
            bool Equipped=false;
            if(Piece)
            {
                Equipped=Game.Profile.Gear.FindRef(Piece->Slot)==Id;
                if(Equipped)Status=T(TEXT("Equipped"),TEXT("Em uso"));
                else if(Game.Profile.Owned.Contains(Id))Status=T(TEXT("In pack"),TEXT("Na bolsa"));
                else if(Piece->Price>0)Status=T(TEXT("For sale"),TEXT("À venda"));
            }
            Label(Status+TEXT("   ·   ")+Slot(),X,Y-20,19,Equipped?Up:Mist,End-X-8);
        }
        else
        {
            const FString KeyText=Folio::Iron()?TEXT("    /    ")+Id.ToString().ToLower():FString();
            Label(FString(T(TEXT("ARMOURY"),TEXT("ARSENAL")))+TEXT("     /     ")+Slot().ToUpper()+KeyText,
                X,Y-20,17.5f,Gold,End-X-8);
        }
        Label(Title(),X,Y+14,38,Ivory,End-X-8);
        for(int32 Key:{FolioTurntable::Previous,FolioTurntable::Next})
        {
            const auto B=Board.Region(Key);
            const auto C=Folio::Button(*this,B.X,B.Y,B.W,B.H,Hot(Key));
            const float D=Key==FolioTurntable::Previous?-1.f:1.f;
            Line(B.CX()-5*D,B.CY()-11,B.CX()+6*D,B.CY(),C,2.3f);
            Line(B.CX()+6*D,B.CY(),B.CX()-5*D,B.CY()+11,C,2.3f);
        }
        Mid(Pad?TEXT("D-PAD"):T(TEXT("ARROWS"),TEXT("SETAS")),Board.Nav,Board.Tall?24.f:29.f,
            Folio::Polished()?18.f:16.f,Folio::Polished()?Mist:Gold,113);
    }

    bool Hot(int32 Key)const{return Game.Gallery&&Game.Gallery->Hover==Key&&!Pad;}
    void IlluminatedCounter(int32 Cursor,int32 Count)
    {
        Mid(FString::Printf(TEXT("%02d    /    %02d"),Cursor+1,Count),Board.Nav,Board.Tall?48.f:54.f,25,Ivory,128);
        const float Wide=FMath::Min(130.f,Span*.105f);
        const float Start=Board.Nav-Wide*.5f,Y=Board.Tall?69.f:76.f;
        const float Stop=Start+Wide*(Cursor+.5f)/FMath::Max(1,Count);
        Rule(Start,Y,Wide,Edge);
        Rule(Start,Y,Stop-Start,Folio::Polished()?Folio::Foil:Gold);
        if(Folio::Iron())Rect(Stop-2,Y-3,4,6,Folio::Polished()?Light:Folio::Wax);
        else Diamond(Stop,Y,4.5f,Folio::Foil);
    }

    void IlluminatedControls()
    {
        const float Ht=Board.Footer(),Y=H-Ht;
        Gradient(0,Y,W,Ht,Fade(Folio::Indigo,.89f),Folio::Indigo);
        Folio::Band(*this,LeftEdge,Y+3,Span,Folio::Foil,.83f);
        Folio::TextBlock(*this,Advice(),LeftEdge+15,Y+8,Span-30,Ht-(Board.Tall?92.f:73.f),22,Ivory,.5f);
        const float Keys=Span-Board.Rail()-13;
        const float MidY=Board.Region(FolioTurntable::Detail).CY();
        const float Zoom=Game.Gallery?Game.Gallery->Zoom:1.f;
        const FString Percent=Number(Zoom*100)+TEXT("%");
        Label(Pad?T(TEXT("RS   Turn and tilt"),TEXT("RS   Girar e inclinar")):
            T(TEXT("Drag   ·   A D   Turn    W S   Tilt"),TEXT("Arraste   ·   A D   Girar    W S   Inclinar")),
            LeftEdge,MidY-11,18,Ivory,Keys);
        Label((Pad?FString(TEXT("LT RT    Zoom    ")):FString(T(TEXT("Wheel    Zoom    "),TEXT("Roda    Zoom    "))))+Percent,
            LeftEdge,MidY+11,18,Folio::Polished()?Mist:Gold,Keys);
        struct FCommand {const TCHAR* Key;const TCHAR* Action;};
        const FCommand Commands[]={
            {Pad?(Folio::Polished()?TEXT("R3"):TEXT("RS")):TEXT("F"),Zoom>1.15f?T(TEXT("Fit"),TEXT("Enquadrar")):T(TEXT("Detail"),TEXT("Detalhe"))},
            {Pad?TEXT("A"):T(TEXT("Space"),TEXT("Espaço")),Auto?T(TEXT("Pause"),TEXT("Pausar")):T(TEXT("Spin"),TEXT("Girar"))},
            {Pad?TEXT("Y"):TEXT("R"),T(TEXT("Reset"),TEXT("Redefinir"))},
            {Pad?TEXT("X"):TEXT("P"),T(TEXT("Português"),TEXT("English"))},
            {Pad?TEXT("B"):TEXT("Esc"),T(TEXT("Back"),TEXT("Voltar"))}
        };
        for(int32 I=0;I<UE_ARRAY_COUNT(Commands);++I)
        {
            const int32 Key=I+FolioTurntable::Detail;
            const auto B=Board.Region(Key);
            const auto C=Folio::Button(*this,B.X,B.Y,B.W,B.H,Hot(Key),true,!Folio::Iron()&&Key==FolioTurntable::Back);
            const auto& K=Commands[I];
            const FString Prompt=FString(K.Key)+TEXT("    ")+K.Action;
            if(Measure(Prompt,19)<=B.W-19)Mid(Prompt,B.CX(),B.CY(),19,C,B.W-14);
            else
            {
                Mid(K.Key,B.CX(),B.CY()-11,16,C,B.W-12);
                Mid(K.Action,B.CX(),B.CY()+10,19,C,B.W-12);
            }
        }
    }

    void Heading()
    {
        if(Folio::On())IlluminatedHeading();
        else ClassicHeading();
        Counter();
    }

    void ClassicHeading()
    {
        Gradient(0,0,W,111,Fade(Ink,.93f),Fade(Ink,0));
        Gradient(LeftEdge,101,Span*.5f,1,Fade(Brass,.88f),Fade(Brass,.1f),true);
        Gradient(Centre,101,Span*.5f,1,Fade(Brass,.1f),Fade(Brass,.88f),true);
        Medallion();
        const float X=LeftEdge+86,Width=Span*.381f-91;
        const FString Section=FString(T(TEXT("ARMOURY"),TEXT("ARSENAL")))+TEXT("     /     ")+Slot().ToUpper();
        Label(Section,X,25,17,Gold,Width);
        Label(Title(),X,62,42,Ivory,Width);
    }

    void Counter()
    {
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
        if(Folio::On()){IlluminatedCounter(Cursor,Count);return;}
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

        if(Folio::On())
        {
            const float Wide=Board.Tall?Span:FMath::Min(Span*.38f,Cells.Num()*158.f);
            const float X=RightEdge-Wide,Y=Board.Tall?83.f:13.f,Ht=Board.Tall?55.f:72.f;
            const float Cell=Wide/Cells.Num();
            Folio::Leaf(*this,X,Y,Wide,Ht,false);
            for(int32 I=0;I<Cells.Num();++I)
            {
                const float At=X+(I+.5f)*Cell;
                if(I)Line(At-.5f*Cell,Y+8,At-.5f*Cell,Y+Ht-8,Folio::Ruling);
                Mid(Cells[I].Name,At,Y+Ht*.28f,Folio::Polished()?18.f:16.5f,Folio::Polished()?Mist:Folio::Rubric,Cell-10);
                Mid(Cells[I].Value,At,Y+Ht*.69f,24,Folio::Script,Cell-10);
            }
            return;
        }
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
        if(Folio::On()){IlluminatedControls();return;}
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
    const FolioTurntable::FLayout Board(Canvas.SizeX,Canvas.SizeY);
    RegiaCollectionUI::FPage Page(HUD,Canvas,Game,Collection,Index,AutoTurn,Board);
    Page.Heading();
    Page.Data();
    Page.Controls();
    Page.Flush();
}
