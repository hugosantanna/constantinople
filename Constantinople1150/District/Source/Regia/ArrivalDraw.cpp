#include "ArrivalDraw.h"
#include "Yard.h"
#include "YardMenuArt.h"
#include "Folio.h"
#include "IronSpeech.inl"

// This fictional exchange introduces the existing Blue Knot journal. No
// equipment, purchase, journal progress or saved identity is changed by Draw.
namespace RegiaArrival
{
using namespace RegiaYardUI;

struct FAnswer
{
    const TCHAR* Build;
    const TCHAR* Trade;
    const TCHAR* TradePT;
    const TCHAR* Reply;
    const TCHAR* ReplyPT;
    const TCHAR* Clerk;
    const TCHAR* ClerkPT;
};

// One manifest determines the order of the portraits, their keyboard and
// controller positions, the spoken answer and the clerk's parting remark.
static constexpr FAnswer Manifest[]={
    {TEXT("warden"),TEXT("Caravan guard"),TEXT("Guarda de caravana"),
     TEXT("I guard the grain carts. A boy slipped past my shield with a loaf last night. I let him."),
     TEXT("Guardo carroças de trigo. Ontem um menino passou com um pão por baixo do meu escudo. Eu deixei."),
     TEXT("Then you know what a loaf is worth. Take this."),
     TEXT("Então sabe quanto vale um pão. Pegue isto.")},
    {TEXT("breaker"),TEXT("Shipwright"),TEXT("Carpinteiro naval"),
     TEXT("I cut timber for ships. Ask the men who tried to take this one how I handle a sword."),
     TEXT("Corto madeira para navios. Pergunte a quem tentou tomar este aqui como uso a espada."),
     TEXT("A shipwright with a sword. I'll remember that."),
     TEXT("Um carpinteiro de espada na mão. Vou me lembrar disso.")},
    {TEXT("scout"),TEXT("Marsh hunter"),TEXT("Caçador do brejo"),
     TEXT("I hunt wild duck. The skipper bet his supper I couldn't hit one from a moving boat. I ate well."),
     TEXT("Caço patos. O barqueiro apostou o jantar que eu erraria o tiro com o barco em movimento. Comi bem."),
     TEXT("Sharp eyes, then. Look closely at the thread."),
     TEXT("Tem bons olhos, pelo visto. Olhe bem para o fio.")},
    {TEXT("lancer"),TEXT("Cistern watch"),TEXT("Vigia das cisternas"),
     TEXT("I patrol the cisterns. I tapped my spear on the paving once. Something below tapped back."),
     TEXT("Vigio as cisternas. Uma vez bati a lança nas pedras. Algo lá embaixo respondeu."),
     TEXT("I think I'll draw my water from the well today."),
     TEXT("Acho que hoje vou tirar água do poço.")},
    {TEXT("sage"),TEXT("Copyist"),TEXT("Copista"),
     TEXT("I copy old books. I read one word aloud and the ink froze. Would you like to hear it?"),
     TEXT("Copio livros antigos. Li uma palavra em voz alta e a tinta congelou. Quer ouvir?"),
     TEXT("Spare my ink. Here's something to read in silence."),
     TEXT("Poupe minha tinta. Aqui vai uma leitura para fazer em silêncio.")},
    {TEXT("duelist"),TEXT("Lamp maker"),TEXT("Artesão de lamparinas"),
     TEXT("My mother makes lamps. I tried to light one with my blade. I still owe her a roof."),
     TEXT("Minha mãe faz lamparinas. Tentei acender uma com a espada. Ainda devo a ela um telhado."),
     TEXT("Keep that blade away from my awning. This is yours."),
     TEXT("Mantenha essa espada longe do meu toldo. Isto é seu.")}
};
static_assert(UE_ARRAY_COUNT(Manifest)==6);

#define QUAY(En,Pt) (PT?TEXT(Pt):TEXT(En))

struct FRegister final : FPaint
{
    const FTint Deep=PanelTint(0x08111a,Ink);
    const FTint Sea=PanelTint(0x152e35,Slate);
    const FTint Wax=PanelTint(0x101e23,Mix(Ink,Slate,.5f));
    const FTint Thread=PanelTint(0x85cceb,Azure);
    const FTint BrassEdge=PanelTint(0xb58d53,Brass);
    const FTint Linen=PanelTint(0xfcecd2,Ivory);
    const FTint Paper=PanelTint(0xc8d4d0,Mist);

    using FHotspot=TFunctionRef<bool(int32,float,float,float,float)>;
    const FYard& Game;
    FHotspot Hot;
    const bool PT,Pad;
    const float W,Centre,Leaf;
    static constexpr float Margin=32.f;

    FRegister(AHUD& Owner,UCanvas& Canvas,const FYard& Source,float K,float Width,FHotspot Map):
        FPaint(Owner,Canvas,K,.5f*(Canvas.SizeX-K*Width),.5f*(Canvas.SizeY-900.f*K)),
        Game(Source),Hot(Map),PT(Source.Portuguese),Pad(Source.UsingPad),
        W(Width),Centre(.5f*W),Leaf(FMath::Clamp(Width*.253f,342.f,425.f))
    {
        UseGuideType();
        FineLines=true;
    }

    // Extend the shade to the edge of ultrawide and portrait viewports
    // while retaining the same safe area for controls and character preview.
    void Shade(bool Above,float Depth,float Strength)
    {
        const float X=Left/Scale,Y=Top/Scale;
        const auto Solid=Fade(Deep,Strength),Clear=Fade(Deep,0);
        Gradient(-X,Above?0:900.f-Depth,W+2*X,Depth,Above?Solid:Clear,Above?Clear:Solid);
        Rect(-X,Above?-Y:900.f,W+2*X,Y,Solid);
    }

    void Caption(const FString& Title,float X,float Y,float Size,float Width,FTint Dye)
    {
        const float Span=FMath::Min(Measure(Title,Size),Width-70.f);
        const float RuleWidth=FMath::Max(0.f,(Width-Span)*.5f-20.f);
        for(float Sign:{-1.f,1.f})
        {
            const float EndX=X+Sign*(Span*.5f+13.f);
            Diamond(EndX,Y,2.7f,Dye,1.32f);
            const auto A=Fade(Dye,.78f),B=Fade(Dye,0);
            Gradient(Sign<0?EndX-RuleWidth-5.f:EndX+5.f,Y-.5f,RuleWidth,1.f,
                Sign<0?B:A,Sign<0?A:B,true);
        }
        Mid(Title,X,Y,Size,Dye,Span);
    }

    // A lateen sail and two counter-running wave strokes. The emblem is
    // built at its final screen size and has no font or texture dependency.
    void Sail(float X,float Y,float K,float Opacity)
    {
        const auto GoldLeaf=Fade(Gold,Opacity),White=Fade(Ivory,Opacity);
        const auto Blue=Fade(Thread,Opacity),Under=Fade(Brass,Opacity);
        auto P=[=](float U,float V){return FPoint(X+K*U,Y+K*V);};
        auto Stroke=[&](float U,float V,float M,float N,FTint Dye,float Width)
        {
            Line(X+K*U,Y+K*V,X+K*M,Y+K*N,Dye,K*Width);
        };
        Tri(P(-17,-19),P(-13,6),P(14,6),GoldLeaf);
        Tri(P(-17,-19),P(-22,2),P(-14,6),Under);
        Tri(P(-17,-19),P(-13,6),P(-9,6),White);
        Stroke(-20,-26,20,7,White,1.8f);
        Stroke(-6,6,-6,11,GoldLeaf,2);
        Stroke(11,5,11,11,GoldLeaf,1.7f);
        Quad(P(-27,8),P(-12,11),P(23,10),P(12,17),White,GoldLeaf,GoldLeaf,Under);
        Tri(P(-27,8),P(12,17),P(-16,17),GoldLeaf);
        Stroke(18,11,27,5,White,2);
        for(float Sign:{-1.f,1.f})
        {
            const float B=Sign<0.f?22.f:27.f;
            Stroke(-22*Sign,B,-9*Sign,B-1.7f,Blue,1.7f);
            Stroke(-9*Sign,B-1.7f,8*Sign,B+1.7f,Blue,1.7f);
            Stroke(8*Sign,B+1.7f,22*Sign,B-.7f,Blue,1.7f);
        }
    }

    void Action(int32 Id,float X,float Y,float Wide,float Tall,const FString& Key,
                const FString& Title,bool Primary=false)
    {
        const bool Over=Hot(Id,X,Y,Wide,Tall);
        if(Folio::On())
        {
            const FTint Dye=Folio::Button(*this,X,Y,Wide,Tall,Over,true,Primary);
            const float Prefix=FMath::Max(29.f,Measure(Key,17.f)+14.f);
            const float Size=Tall>50?23.f:20.f;
            const float LabelW=FMath::Min(Wide-Prefix-34.f,Measure(Title,Size));
            const float Start=X+(Wide-Prefix-10.f-LabelW)*.5f;
            const float Baseline=Y+Tall*.5f;
            Folio::Border(*this,Start,Baseline-14,Prefix,28,Fade(Dye,.72f));
            Mid(Key,Start+.5f*Prefix,Baseline,17,Dye,Prefix-6);
            Label(Title,Start+Prefix+10,Baseline,Size,Dye,LabelW);
            return;
        }
        const auto Accent=Primary?Deep:Over?Light:Gold;
        const auto Fill=Primary?Mix(Gold,Honey,Over?0.f:.36f):Over?Sea:Fade(Deep,.96f);
        const float Radius=7.f;
        Cut(X,Y,Wide,Tall,Over?Light:Primary?Gold:BrassEdge,Over?Light:Primary?Brass:Edge,Radius);
        Cut(X+1.5f,Y+1.5f,Wide-3,Tall-3,
            Primary?Mix(Fill,Ivory,Over?.48f:.23f):Mix(Fill,Slate,.32f),Fill,Radius-1);
        const float Size=Tall>50?23.f:20.f;
        const float Prefix=FMath::Max(29.f,Measure(Key,17.f)+14.f);
        const float LabelW=FMath::Min(Wide-Prefix-39.f,Measure(Title,Size));
        const float Start=X+(Wide-Prefix-12.f-LabelW)*.5f;
        const float Y0=Y+Tall*.5f;
        Cut(Start,Y0-14.f,Prefix,28.f,Fade(Accent,.85f),Fade(Accent,.85f),4.f);
        Cut(Start+1,Y0-13.f,Prefix-2,26.f,Fill,Fill,3.5f);
        Mid(Key,Start+.5f*Prefix,Y0,17,Accent,Prefix-6);
        Label(Title,Start+Prefix+12.f,Y0,Size,Primary?Deep:Ivory,LabelW);
    }

    void Voyage(float Seconds)
    {
        const float A=FMath::SmoothStep(.45f,1.65f,Seconds)*(1.f-FMath::SmoothStep(6.2f,8.f,Seconds));
        if(Folio::Iron())
        {
            const float Y=900.f+Top/Scale;
            const float V=Y-85+(1.f-A)*8.f;
            Gradient(-Left/Scale,Y-246,W+2*Left/Scale,246,Fade(Deep,0),Fade(Deep,.95f));
            if(A>.001f)
            {
                Sail(64,V,.84f,A);
                Label(QUAY("Constantinople","Constantinopla"),112,V-14,47,Fade(Ivory,A),W*.56f);
                Label(QUAY("MANGANA QUAY    ·    1150","CAIS DE MANGANA    ·    1150"),114,V+28,19,Fade(Gold,A),W*.56f);
            }
            Action(8,W-Margin-248,Y-96,248,48,Pad?TEXT("A"):QUAY("Space","Espaço"),
                QUAY("Skip voyage","Pular viagem"));
            return;
        }
        if(A>.001f)
        {
            Shade(false,437.f,.83f*A);
            const float U=92.f,V=687.f+(1.f-A)*9.f;
            Arc(U,V,45,-169,-11,Fade(Gold,A),1.1f,24);
            Arc(U,V,45,11,169,Fade(Gold,A),1.1f,24);
            for(float D:{-45.f,45.f})Diamond(U+D,V,3.1f,Fade(Gold,A));
            Sail(U,V,1.03f,A);
            if(Folio::On())
            {
                Rect(U+68,V+22,100,3,Fade(Folio::Wax,A));
                Rect(U+168,V+23,218,1,Fade(Gold,A*.7f));
            }
            Label(QUAY("Constantinople","Constantinopla"),U+68,V-11,64,Fade(Ivory,A),W*.61f);
            Label(QUAY("MANGANA QUAY    ·    1150","CAIS DE MANGANA    ·    1150"),U+70,V+41,22,Fade(Gold,A),W*.55f);
        }
        Action(8,W-Margin-248,820,248,48,Pad?TEXT("A"):QUAY("Space","Espaço"),
            QUAY("Skip voyage","Pular viagem"));
    }

    // Keep the clerk's face and the register in his hands visible. The
    // conversation follows the lower edge on portrait screens too.
    void QuayExchange(bool Welcome,const FAnswer& Person,bool Existing)
    {
        const float Width=FMath::Min(1020.f,W-104),X=Centre-.5f*Width;
        const float Height=Welcome&&!Existing?200.f:164.f;
        const float Y=900.f+Top/Scale-Height-32.f;
        const float U=X+29,Room=Width-299;
        IronSpeech::Dialogue(*this,X,Y,Width,Height);
        IronSpeech::Voice(*this,QUAY("Quay clerk","Escrivão do cais"),TEXT("Mangana"),U,Y+36,Room);
        if(Welcome)
        {
            const FString Reply=Existing?
                QUAY("I've seen that blue knot before. Safe roads, friend.","Já vi esse nó azul antes. Boa viagem, amigo."):
                (PT?Person.ClerkPT:Person.Clerk);
            Folio::TextBlock(*this,Reply,U,Y+60,Room,55,26,Ivory);
            if(!Existing)
                Folio::TextBlock(*this,QUAY("A scrap of linen bound in blue thread waits for you on the quay.",
                    "Um retalho de linho amarrado com fio azul espera por você no cais."),
                    U,Y+117,Room,44,21,Mist);
            Label(Pad?QUAY("RB + L3    The Blue Knot          L3    The Bronze Yard",
                           "RB + L3    O nó azul          L3    Pátio de Bronze"):
                      QUAY("J    The Blue Knot          B    The Bronze Yard","J    O nó azul          B    Pátio de Bronze"),
                U,Y+Height-23,20,Thread,Room);
        }
        else
        {
            Folio::TextBlock(*this,Existing?
                QUAY("I know that face. Remind me what to put in the register.",
                     "Conheço esse rosto. O que ponho no registro desta vez?"):
                QUAY("Someone paid your passage. They left the name blank.",
                     "Alguém pagou sua passagem. Deixou o nome em branco."),
                U,Y+54,Room,44,24,Mist);
            Label(QUAY("Who are you?","Quem é você?"),U,Y+122,36,Ivory,Room);
        }
        Action(6,X+Width-246,Y+Height-78,219,54,Pad?TEXT("A"):TEXT("Enter"),
            Welcome?QUAY("Step ashore","Desembarcar"):QUAY("Answer","Responder"),true);
    }

    void IronCalling(int32 Index,bool Existing)
    {
        // Feather the side fields toward the actual fighter on the quay.
        // Preserve the register's original selection centres for the pointer,
        // including on the narrowest view. Leave the shaft of the spear clear.
        const float Extra=Left/Scale,Above=Top/Scale;
        const float Tall=900.f+2*Above,Wide=Leaf+Margin;
        const FTint Full=Fade(Deep,.96f),Clear=Fade(Deep,0);
        Rect(-Extra,-Above,Extra+Wide,Tall,Full);
        Rect(W-Wide,-Above,Extra+Wide,Tall,Full);
        for(int32 Side:{0,1})
        {
            const float U=Side?W-Wide-51:Wide;
            Gradient(U,-Above,51,Tall,Side?Clear:Full,Side?Full:Clear,true);
        }
        Shade(false,153,.88f);
        const float X=Margin+6;
        Label(TEXT("MANGANA    ·    1150"),X,49,19,Gold,Leaf-26);
        Label(QUAY("Choose a calling","Escolha seu ofício"),X,98,39,Ivory,Leaf-18);
        if(Pad)
        {
            DPad(*this,1,X+13,154,Gold,23);
            DPad(*this,3,X+42,154,Gold,23);
        }
        else Label(QUAY("Up / Down","Cima / Baixo"),X,154,20,Mist,Leaf-126);
        End(FString::Printf(TEXT("%d  /  %d"),Index+1,int32(UE_ARRAY_COUNT(Manifest))),
            X+Leaf-25,154,20,Mist,97);
        for(int32 I=0;I<int32(UE_ARRAY_COUNT(Manifest));++I)
        {
            const float Y=231.f+94.f*I,RowW=Leaf-9;
            const bool Selected=I==Index;
            const bool Over=Hot(I,Margin-5,Y-42,RowW,84);
            Folio::Row(*this,Margin-5,Y-42,RowW,84,Selected,Over);
            if(Selected||Over)IronSpeech::Next(*this,Margin+RowW-23,Y,Selected?Light:Mist);
            const auto* Build=Game.Builds.Find(FArrivalDraw::Builds()[I]);
            if(Build)
            {
                const auto Item=Build->Gear.FindRef(Build->Id=="warden"?"shield":"weapon");
                FMark(*this,X+27,Y,56).Item(Item);
                Label(Build->Name(PT),X+74,Y-14,30,Selected||Over?Light:Ivory,RowW-125);
            }
            Label(PT?Manifest[I].TradePT:Manifest[I].Trade,X+74,Y+18,20,Selected?Gold:Mist,RowW-125);
        }
        const auto& Player=Game.Fighters[0];
        const auto& Stats=Player.Stats;
        const float U=W-Wide+22,Room=Leaf-29;
        if(const auto* Build=Game.Builds.Find(FArrivalDraw::Builds()[Index]))
        {
            Label(Build->Name(PT),U,53,39,Ivory,Room);
            Folio::TextBlock(*this,Build->Description(PT),U,84,Room,75,22,Mist,0,false);
        }

        Rect(U,169,Room,1,Fade(Mist,.27f));
        const auto Reading=[&](int32 I,const TCHAR* CaptionText,float Value,FTint Tint)
        {
            const float Cell=(Room-23)*.5f;
            const float A=U+(I%2)*(Cell+23),Y=198.f+33.f*(I/2);
            Label(CaptionText,A,Y,20,Mist,Cell-49);
            End(FString::FromInt(FMath::RoundToInt(Value)),A+Cell,Y,24,Tint,46);
        };
        Reading(0,QUAY("Health","Vida"),Stats.HP,Down);
        Reading(1,TEXT("Mana"),Stats.Mana,Azure);
        Reading(2,QUAY("Stamina","Vigor"),Stats.Stamina,Up);
        Reading(3,QUAY("Armour","Armadura"),Stats.Armor,Ivory);
        Rect(U,259,Room,1,Fade(Mist,.27f));

        const auto Piece=[&](float Y,FName Id)
        {
            if(const auto* Item=Game.Items.Find(Id))
            {
                FMark(*this,U+24,Y,46).Item(Id,Item->Slot,Item->Type);
                Label(Item->Name(PT),U+61,Y,22,Ivory,Room-62);
            }
        };
        Piece(296,Player.Weapon());
        Piece(349,Player.Shield().IsNone()?Player.Gear.FindRef("torso"):Player.Shield());

        Label(QUAY("SPELLS","FEITIÇOS"),U,405,18,Gold,Room);
        const float Slot=Room/3.f;
        for(int32 I=0;I<3&&I<Player.Spells.Num();++I)
        {
            const float A=U+I*Slot;
            const FName Id=Player.Spells[I];
            FMark(*this,A+Slot*.5f,454,48).Spell(Id);
            if(const auto* Ability=Game.Spells.Find(Id))
                Folio::TextBlock(*this,Ability->Name(PT),A+2,486,Slot-4,46,19,Ivory,.5f,false);
        }
        Rect(U,549,Room,1,Fade(Mist,.27f));
        Label(QUAY("YOUR ANSWER","SUA RESPOSTA"),U,576,18,Gold,Room);
        const auto& Person=Manifest[Index];
        const FString Speech=FString(TEXT("“"))+(PT?Person.ReplyPT:Person.Reply)+TEXT("”");
        Folio::TextBlock(*this,Speech,U,599,Room,101,22,Ivory,0,false);
        if(Existing)
            Folio::TextBlock(*this,QUAY("Changing your calling replaces equipped gear, spells and talents. You keep your belongings.",
                "Trocar de ofício muda o equipamento, os feitiços e os talentos em uso. Você mantém seus itens."),
                U,708,Room,83,20,Gold);
        Controls(Existing);
    }

    void Registry(bool Welcome,const FAnswer& Person,bool Existing)
    {
        Shade(false,374.f,.9f);
        const float BW=FMath::Min(1186.f,W-96),X=Centre-.5f*BW,Y=647;
        const float Art=172,ActionW=232,LineX=X+Art+36,Room=BW-Art-ActionW-98;
        Folio::Book(*this,X,Y,BW,211);
        Folio::Print(*this,Welcome?Folio::EPlate::Knot:Folio::EPlate::Marmara,
            X+10,Y+10,Art,191,.5f,Welcome?.5f:.65f);
        Folio::Border(*this,X+10,Y+10,Art,191,BrassEdge);
        Folio::Bookmark(*this,X+24,Y-3,30,52,Folio::Wax);
        Folio::Seal(*this,X+Art+10,Y+151,25);
        Label(QUAY("MANGANA   /   QUAY CLERK","MANGANA   /   ESCRIVÃO DO CAIS"),LineX,Y+33,18,Gold,Room);
        if(Welcome)
        {
            const FString Reply=Existing?
                QUAY("I've seen that blue knot before. Safe roads, friend.","Já vi esse nó azul antes. Boa viagem, amigo."):
                (PT?Person.ClerkPT:Person.Clerk);
            Label(Reply,LineX,Y+78,34,Ivory,Room);
            if(!Existing)
                Folio::TextBlock(*this,QUAY("A scrap of linen bound in blue thread waits for you on the quay.",
                    "Um retalho de linho amarrado com fio azul espera por você no cais."),
                    LineX,Y+105,Room,47,22,Paper);
            Label(Pad?QUAY("RB + L3    The Blue Knot          L3    The Bronze Yard",
                           "RB + L3    O nó azul          L3    Pátio de Bronze"):
                      QUAY("J    The Blue Knot          B    The Bronze Yard","J    O nó azul          B    Pátio de Bronze"),
                LineX,Y+175,20,Thread,Room);
        }
        else
        {
            Folio::TextBlock(*this,Existing?
                QUAY("I know that face. Remind me what to put in the register.",
                     "Conheço esse rosto. O que ponho no registro desta vez?"):
                QUAY("Someone paid your passage. They left the name blank.",
                     "Alguém pagou sua passagem. Deixou o nome em branco."),
                LineX,Y+54,Room,56,25,Paper);
            Label(QUAY("Who are you?","Quem é você?"),LineX,Y+148,57,Ivory,Room);
        }
        const float U=X+BW-ActionW-24;
        Action(6,U,Y+120,ActionW,63,Pad?TEXT("A"):TEXT("Enter"),
            Welcome?QUAY("Step ashore","Desembarcar"):QUAY("Answer","Responder"),true);
    }

    void Testimony(int32 Index,bool Existing)
    {
        const auto& Person=Manifest[Index];
        const float Origin=W-Margin-Leaf;
        const float X=Origin+29,Span=Leaf-53;
        Folio::Leaf(*this,Origin,104,Leaf,672);
        Folio::Bookmark(*this,X+Span-37,100,33,67,Folio::Wax);
        Folio::Seal(*this,X+Span-20.5f,142,19);
        Label(QUAY("Your answer","Sua resposta"),X,143,34,Folio::Rubric,Span-56);
        const FString Speech=FString(TEXT("“"))+(PT?Person.ReplyPT:Person.Reply)+TEXT("”");
        Folio::TextBlock(*this,Speech,X,172,Span,115,23,Folio::Script);
        Rule(X,301,Span,Folio::Ruling);
        const auto& Player=Game.Fighters[0];
        const auto& S=Player.Stats;
        const float Quarter=Span*.25f;
        const auto Value=[&](int32 At,const TCHAR* Term,float Amount,FTint Color)
        {
            const float U=X+Quarter*(At+.5f);
            if(At)Rect(U-Quarter*.5f,318,1,50,Folio::Ruling);
            Mid(FString::FromInt(FMath::RoundToInt(Amount)),U,331,34,Color,Quarter-8);
            Mid(Term,U,363,18,Folio::Sepia,Quarter-4);
        };
        Value(0,QUAY("Health","Vida"),S.HP,Folio::Rubric);
        Value(1,TEXT("Mana"),S.Mana,Folio::Lapis);
        Value(2,QUAY("Stamina","Vigor"),S.Stamina,Folio::Verdigris);
        Value(3,QUAY("Armour","Armadura"),S.Armor,Folio::Sepia);
        Rule(X,387,Span,Folio::Ruling);
        const auto Piece=[&](float V,FName Id)
        {
            if(const auto* Item=Game.Items.Find(Id))
            {
                FMark(*this,X+23,V,46).Item(Id,Item->Slot,Item->Type);
                Label(Item->Name(PT),X+57,V,22,Folio::Script,Span-58);
            }
        };
        Piece(421,Player.Weapon());
        Piece(476,Player.Shield().IsNone()?Player.Gear.FindRef("torso"):Player.Shield());
        Caption(QUAY("SPELLS","FEITIÇOS"),X+.5f*Span,524,18,Span,Folio::Rubric);
        for(int32 I=0;I<3&&I<Player.Spells.Num();++I)
        {
            const float Cell=Span/3.f,U=X+(I+.5f)*Cell;
            const FName Id=Player.Spells[I];
            FMark(*this,U,572,54).Spell(Id);
            if(const auto* Art=Game.Spells.Find(Id))
                Folio::TextBlock(*this,Art->Name(PT),U-.5f*Cell+2,606,Cell-4,45,19,Folio::Script,.5f,false);
        }
        Rule(X,661,Span,Folio::Ruling);
        const auto* Build=Game.Builds.Find(FArrivalDraw::Builds()[Index]);
        if(Existing)
            Folio::TextBlock(*this,QUAY("Changing your calling replaces equipped gear, spells and talents. You keep your belongings.",
                "Trocar de ofício muda o equipamento, os feitiços e os talentos em uso. Você mantém seus itens."),
                X,669,Span,93,20,Folio::Rubric);
        else if(Build)
            Folio::TextBlock(*this,Build->Description(PT),X,669,Span,93,20,Folio::Sepia);
    }

    void Conversation(bool Welcome,const FAnswer& Person,bool Existing)
    {
        if(Folio::Iron()){QuayExchange(Welcome,Person,Existing);return;}
        if(Folio::On()){Registry(Welcome,Person,Existing);return;}
        Shade(false,386.f,1.f);
        const float Full=W+2.f*Left/Scale;
        Gradient(-Left/Scale,505.f,Full,200.f,Fade(Deep,0),Fade(Deep,.85f));
        Rect(-Left/Scale,705.f,Full,195.f+Top/Scale,Fade(Deep,.85f));
        Caption(QUAY("QUAY CLERK","ESCRIVÃO DO CAIS"),Centre,629,19,476,Gold);
        if(!Welcome)
        {
            Mid(Existing?
                QUAY("I know that face. Remind me what to put in the register.",
                     "Conheço esse rosto. O que ponho no registro desta vez?"):
                QUAY("Someone paid your passage. They left the name blank.",
                     "Alguém pagou sua passagem. Deixou o nome em branco."),
                Centre,674,26,Ivory,W-180.f);
            Mid(QUAY("Who are you?","Quem é você?"),Centre,735,51,Ivory,W-180.f);
            Action(6,Centre-132,803,264,58,Pad?TEXT("A"):TEXT("Enter"),QUAY("Answer","Responder"),true);
        }
        else
        {
            const FString ClerkLine=Existing?
                QUAY("I've seen that blue knot before. Safe roads, friend.",
                     "Já vi esse nó azul antes. Boa viagem, amigo."):
                (PT?Person.ClerkPT:Person.Clerk);
            Mid(ClerkLine,Centre,679,35,Ivory,W-120.f);
            if(!Existing)
                Mid(QUAY("A scrap of linen bound in blue thread waits for you on the quay.",
                         "Um retalho de linho amarrado com fio azul espera por você no cais."),
                    Centre,729,23,Paper,W-120.f);
            const FString Hint=Pad?
                QUAY("Once ashore    ·    RB + L3    The Blue Knot        /        L3    The Bronze Yard",
                     "Em terra    ·    RB + L3    O nó azul        /        L3    Pátio de Bronze"):
                QUAY("Once ashore    ·    J    The Blue Knot        /        B    The Bronze Yard",
                     "Em terra    ·    J    O nó azul        /        B    Pátio de Bronze");
            Mid(Hint,Centre,771,19,Thread,W-102.f);
            Action(6,Centre-159,807,318,58,Pad?TEXT("A"):TEXT("Enter"),
                QUAY("Step ashore","Desembarcar"),true);
        }
    }

    void LeafFrame(float X,bool AtLeft)
    {
        constexpr float Y=104.f,H=672.f;
        Cut(X+3,Y+6,Leaf,H,Fade(Deep,.4f),Fade(Deep,.62f),13.f);
        Cut(X,Y,Leaf,H,BrassEdge,Fade(Brass,.8f),12.f);
        Cut(X+1.4f,Y+1.4f,Leaf-2.8f,H-2.8f,Mix(Sea,Wax,.48f),Deep,11.f);
        const float Spine=AtLeft?X+Leaf-10:X+10;
        const auto ThreadDark=Pigment(0x225073);
        for(float C:{Y+64,Y+H-64})
        {
            // The indigo binding runs through pairs of bronze eyelets.
            // These lie outside the text column and contain no controls.
            for(float D:{-12.f,12.f})
            {
                Disk(Spine,C+D,4.f,Gold,Brass,12);
                Disk(Spine,C+D,2.7f,Deep,Deep,10);
            }
            for(int32 Pass=0;Pass<2;++Pass)
            {
                const float DX=(AtLeft?-1.f:1.f)*Pass*1.8f;
                Line(Spine+DX,C-12,Spine+DX,C+12,Pass?Thread:ThreadDark,Pass?1.35f:3.7f);
            }
        }
    }

    void List(int32 Selected)
    {
        const float X=Margin;
        if(Folio::On())Folio::Book(*this,X,104,Leaf,672);
        else LeafFrame(X,true);
        Label(QUAY("Calling","Ofício"),X+24,143,31,Ivory,Leaf-185);
        const float Nav=X+Leaf-33;
        if(Pad)
        {
            DPad(*this,1,Nav-31,142,Gold,22);
            DPad(*this,3,Nav,142,Gold,22);
        }
        else End(QUAY("Up / Down","Cima / Baixo"),Nav,144,18,Paper,124);
        Rule(X+17,177,Leaf-34,BrassEdge);
        for(int32 I=0;I<int32(UE_ARRAY_COUNT(Manifest));++I)
        {
            const auto& Person=Manifest[I];
            const float Y=231+94.f*I;
            const float RowWidth=Leaf-38;
            const bool Active=I==Selected;
            const bool Over=Hot(I,X+16,Y-43,RowWidth,86);
            if(Folio::On())Folio::Row(*this,X+16,Y-43,RowWidth,86,Active,Over);
            else if(Active||Over)
            {
                const auto Tint=Active?Gold:Paper;
                const auto Body=Active?Pigment(0x47392a):Sea;
                Cut(X+16,Y-43,RowWidth,86,Fade(Tint,Active?.8f:.46f),Fade(Tint,.42f),8.f);
                Cut(X+17,Y-42,RowWidth-2,84,Mix(Body,Wax,.23f),Body,7);
                Line(X+16,Y-29,X+16,Y+29,Tint,3.f);
                if(Active)Diamond(X+16,Y,6.f,Light,1.5f);
            }
            else if(I<5)Rule(X+26,Y+47,Leaf-52,Fade(Edge,.66f));

            const auto* Role=Game.Builds.Find(FArrivalDraw::Builds()[I]);
            const float CX=X+62;
            Disk(CX,Y,31.f,Active?Pigment(0x423728):Sea,Deep,30);
            Arc(CX,Y,31.f,0,360,Active?Gold:BrassEdge,Active?1.7f:1.f,32);
            if(Role)
            {
                // Use the kite as the Warden's badge, so the first two
                // entries have distinct silhouettes even without colour.
                const auto GearId=Role->Gear.FindRef(Role->Id=="warden"?"shield":"weapon");
                if(!Folio::On()||!Folio::Roundel(*this,Role->Id,CX,Y,63))
                    FMark(*this,CX,Y,49).Item(GearId);
                Label(Role->Name(PT),X+111,Y-13,30,Active?Light:Ivory,Leaf-146);
            }
            Label(PT?Person.TradePT:Person.Trade,X+111,Y+18,20,Active?Gold:Paper,Leaf-146);
        }
        if(Folio::On())Folio::Band(*this,X+32,759,Leaf-64,Folio::Foil,.77f);
        else FlowerRule(X+32,759,Leaf-64);
    }

    void Choice(int32 Index,bool Existing)
    {
        const auto& Person=Manifest[Index];
        const float Origin=W-Margin-Leaf;
        const float X=Origin+30,Span=Leaf-55,C=X+Span*.5f;
        LeafFrame(Origin,false);
        Label(QUAY("Your answer","Sua resposta"),X,143,31,Ivory,Span-34);
        Sail(X+Span-16,143,.5f,1);
        Rule(X-8,177,Span+16,BrassEdge);
        const FString Speech=FString(TEXT("“"))+(PT?Person.ReplyPT:Person.Reply)+TEXT("”");
        Paragraph(Speech,X,202,Span,22.f,Linen,4);

        const auto& Player=Game.Fighters[0];
        const auto& S=Player.Stats;
        const float Quarter=Span*.25f;
        const auto Value=[&](int32 At,const TCHAR* LabelText,float Amount,const FTint& Color)
        {
            const float U=X+Quarter*(At+.5f);
            if(At)LineMarker(U-Quarter*.5f,351);
            Mid(FString::FromInt(FMath::RoundToInt(Amount)),U,337,31,Color,Quarter-9);
            Mid(LabelText,U,369,18,Paper,Quarter-5);
        };
        Rule(X,309,Span,Edge);
        Value(0,QUAY("Health","Vida"),S.HP,Down);
        Value(1,TEXT("Mana"),S.Mana,Azure);
        Value(2,QUAY("Stamina","Vigor"),S.Stamina,Up);
        Value(3,QUAY("Armour","Armadura"),S.Armor,Gold);
        Rule(X,389,Span,Edge);

        auto Piece=[&](float V,FName Id)
        {
            if(const auto* Item=Game.Items.Find(Id))
            {
                FMark(*this,X+21,V,39).Item(Id,Item->Slot,Item->Type);
                Label(Item->Name(PT),X+57,V,22,Ivory,Span-58);
            }
        };
        Piece(426,Player.Weapon());
        Piece(475,Player.Shield().IsNone()?Player.Gear.FindRef("torso"):Player.Shield());

        Caption(QUAY("SPELLS","FEITIÇOS"),C,521,17,Span,Gold);
        for(int32 I=0;I<3&&I<Player.Spells.Num();++I)
        {
            const float U=X+(I+.5f)*Span/3.f;
            const auto ArtId=Player.Spells[I];
            FMark(*this,U,568,50).Spell(ArtId);
            if(const auto* Art=Game.Spells.Find(ArtId))
            {
                const FString Name=Art->Name(PT);
                const float Fit=Span/3.f-4;
                if(Measure(Name,18)>Fit&&Name.Contains(TEXT(" ")))
                    Paragraph(Name,U,601,Fit,17,Ivory,2,true);
                else Mid(Name,U,610,18,Ivory,Fit);
            }
        }
        FlowerRule(X,640,Span);
        const auto* Build=Game.Builds.Find(FArrivalDraw::Builds()[Index]);
        if(Build&&!Existing)Paragraph(Build->Description(PT),X,677,Span,20,Paper,3);
        if(Existing)
        {
            Paragraph(QUAY("Choosing a calling replaces your equipped gear, spells and talents. You keep your belongings.",
                           "Escolher um ofício troca o equipamento, os feitiços e os talentos em uso. Você mantém seus itens."),
                X,672,Span,20,Gold,4);
        }
    }

    void LineMarker(float X,float Y)
    {
        Gradient(X,Y-30,1.f,30,Fade(Brass,0),Edge);
        Gradient(X,Y,1.f,30,Edge,Fade(Brass,0));
    }

    void Controls(bool Existing)
    {
        const float Start=Margin+Leaf+18,Room=W-2*Start;
        Action(7,Margin,813,143,53,Pad?TEXT("B"):TEXT("R"),QUAY("Back","Voltar"));
        if(Existing)
            Action(11,Margin+153,813,Leaf-153,53,Pad?TEXT("Y"):TEXT("K"),
                QUAY("Keep gear","Manter atual"));
        else
            Label(Pad?QUAY("D-pad to choose","Direcional para escolher"):
                      QUAY("Arrows to choose","Setas para escolher"),
                Margin+165,840,19,Paper,Leaf-165);

        for(int32 D:{-1,1})
        {
            const float U=Centre+D*FMath::Min(145.f,Room*.5f-29.f),V=840.f;
            const bool Over=Hot(D<0?9:10,U-27,V-27,54,54);
            FTint Tone=Gold;
            if(Folio::On())Tone=Folio::Button(*this,U-27,V-27,54,54,Over);
            else Plate(U-26,V-25,52,50,Over?Ivory:BrassEdge,Over?Sea:Deep);
            Line(U-4*D,V-9,U+5*D,V,Tone,2.3f);
            Line(U-4*D,V+9,U+5*D,V,Tone,2.3f);
        }
        Mid(Pad?QUAY("Right stick    Turn","Analógico dir.    Girar"):
                QUAY("Left / Right    Turn","Esq. / Dir.    Girar"),Centre,840,20,Ivory,FMath::Min(213.f,Room-125.f));

        Action(6,W-Margin-Leaf,809,Leaf,61,Pad?TEXT("A"):TEXT("Enter"),
            Existing?QUAY("Change calling","Trocar de ofício"):QUAY("Give my answer","Dar minha resposta"),true);
    }

    void Choose(int32 Index,bool Existing)
    {
        if(Folio::Iron()){IronCalling(Index,Existing);return;}
        Shade(true,164,.95f);
        Shade(false,182,.96f);
        Caption(TEXT("MANGANA    ·    1150"),Centre,23,17,410,Gold);
        Mid(QUAY("Choose your character","Escolha seu personagem"),Centre,64,42,Ivory,W-178.f);
        List(Index);
        if(Folio::On())Testimony(Index,Existing);
        else Choice(Index,Existing);
        Controls(Existing);
    }
};
#undef QUAY
}

const TArray<FName>& FArrivalDraw::Builds()
{
    static const TArray<FName> Order=[]
    {
        TArray<FName> Result;
        for(const auto& Person:RegiaArrival::Manifest)Result.Emplace(Person.Build);
        return Result;
    }();
    return Order;
}

int32 FArrivalDraw::Hit(float ScreenX,float ScreenY)const
{
    for(const auto& B:Buttons)
        if(ScreenX>=B.X&&ScreenY>=B.Y&&ScreenX<B.X+B.W&&ScreenY<B.Y+B.H)return B.Index;
    return INDEX_NONE;
}

void FArrivalDraw::Draw(AHUD& HUD,UCanvas& Canvas,const FYard& Game,EArrivalStep Stage,int32 Index,
                         float SecondsInStage,float MouseX,float MouseY,bool Existing)
{
    Buttons.Reset(11);
    if(!GEngine||!GEngine->GetMediumFont()||!GWhiteTexture||Canvas.SizeX<=0||Canvas.SizeY<=0)return;
    const float Scale=FMath::Min(Canvas.SizeY/900.f,Canvas.SizeX/1240.f);
    const float Width=FMath::Min(1800.f,Canvas.SizeX/Scale);
    auto Region=[&](int32 Id,float X,float Y,float W,float H)
    {
        const float Left=X*Scale+.5f*(Canvas.SizeX-Width*Scale);
        const float Top=Y*Scale+.5f*(Canvas.SizeY-900.f*Scale);
        Buttons.Add(FButton{Left,Top,W*Scale,H*Scale,Id});
        return !Game.UsingPad&&MouseX>=Left&&MouseX<Left+W*Scale&&MouseY>=Top&&MouseY<Top+H*Scale;
    };
    RegiaArrival::FRegister Page(HUD,Canvas,Game,Scale,Width,Region);
    const int32 Selected=FMath::Clamp(Index,0,Builds().Num()-1);
    if(Stage==EArrivalStep::Voyage)Page.Voyage(SecondsInStage);
    else if(Stage==EArrivalStep::Choose)Page.Choose(Selected,Existing);
    else Page.Conversation(Stage==EArrivalStep::Welcome,RegiaArrival::Manifest[Selected],Existing);
    Page.Flush();
}
