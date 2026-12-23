#include "PauseMenu.h"
#include "Folio.h"
#include "DistrictMode.h"
#include "IronSettings.inl"
#include "InterfaceStyle.h"
#include "YardMenuArt.h"
#include "CryptLoot.h"

namespace RegiaPauseArt
{
using namespace RegiaYardUI;

using FBox=IronSettings::FRect;

// Rebuild from the current viewport on both paths. No last-frame hit map,
// even when the first input after resizing is a click or a drag.
struct FLayout
{
    const int32 Page;
    const bool Narrow,Guide,Spread,Dark;
    const float W,H,K,OX,OY,X,Span;

    FLayout(int32 Width,int32 Height,int32 Screen):
        Page(Screen),Narrow(Width<Height*1.19f),Guide(Page==2),Spread(Page==0||Page>=3),
        Dark(Folio::Iron()),
        W(Dark&&!Guide?(Page==0?516.f:Page>=3?692.f:Narrow?790.f:1280.f):
            Narrow?760.f:Guide?(Dark?1320.f:1350.f):1224.f),
        H(Dark&&!Guide?(Page==0?808.f:Page>=3?522.f:Narrow?1030.f:806.f):
            Narrow?(Guide?(Dark?1194.f:1340.f):1060.f):(Guide?886.f:832.f)),
        K(FMath::Min(Width/(Dark&&Page==0?688.f:W),
            Height/(Dark&&Page>=3?810.f:H))),
        OX(Dark&&Page==0?FMath::Min(Width*.04f,(Width-W*K)*.5f):(Width-W*K)*.5f),
        OY((Height-H*K)*.5f),
        X(Dark&&!Guide?(Page==0?37.f:Page==1&&Narrow?43.f:48.f):
            Narrow?62.f:Spread?554.f:Folio::On()&&Page==1?55.f:76.f),
        Span(Dark&&!Guide?(Page==1&&!Narrow?742.f:W-X*2):
            Folio::On()&&Page==1&&!Narrow?688.f:W-X-(Narrow?62.f:76.f)){}

    FBox Section(int32 I)const
    {
        if(Dark)
        {
            const float Half=(Span-10)*.5f;
            return {X+(I?Half+10:0.f),109,Half,46};
        }
        return {X,Narrow?(I?402.f:99.f):(I?382.f:112.f),Span,36.f};
    }

    int32 Rows()const{return Page==0?5:Page==1?7:Guide?1:2;}
    FBox Box(int32 I)const
    {
        if(Dark&&!Guide)
        {
            if(Page==0)return {X,182.f+69*I+(I>=3?23.f:0.f),Span,60};
            if(Page==1&&I<5)
                return {X,(Narrow?170.f:174.f)+I*(Narrow?86.f:69.f)+(I>=3?(Narrow?12.f:18.f):0.f),
                    Span,Narrow?80.f:64.f};
            const float Half=(Span-16)*.5f;
            return {X+(I==(Page==1?5:0)?0.f:Half+16),Page==1?(Narrow?802.f:596.f):320.f,Half,60};
        }
        if(Page==0)return {X,(Narrow?329.f:249.f)+I*(Narrow?99.f:81.f)+(I>=3?12:0),
                           Span,Narrow?85.f:68.f};
        if(Folio::On()&&Page==1)
        {
            if(I<5)return {X,(Narrow?144.f:155.f)+I*(Narrow?87.f:75.f)+(I>=3?(Narrow?41.f:49.f):0.f),
                           Span,Narrow?80.f:68.f};
            const float Room=(Span-18)*.5f;
            return {X+(I==5?0.f:Room+18),Narrow?813.f:612.f,Room,Narrow?73.f:65.f};
        }
        if(Page==1&&I<5)return {X,(Narrow?176.f:158.f)+I*(Narrow?121.f:81.f),
                                 Span,Narrow?111.f:72.f};
        if(Guide)return {X+Span*.5f-150,H-194,300,62};
        const float Half=(Span-18)*.5f;
        return {X+(I==(Page==1?5:0)?0:Half+18),Page==1?H-235:H-(Narrow?322:302),
                Half,Narrow?78.f:66.f};
    }
    FBox Track(int32 I)const
    {
        const FBox B=Box(I);
        if(Dark)return Narrow?FBox{B.X+34,B.Y+39,B.W-68,35}:
            FBox{B.X+337,B.Y+12,B.W-448,B.H-24};
        if(Folio::On())return Narrow?FBox{B.X+34,B.Y+42,B.W-68,34}:
            FBox{B.X+322,B.Y+11,B.W-436,B.H-22};
        return Narrow?FBox{B.X+34,B.Y+55,B.W-68,48}:
            FBox{B.X+B.W*.455f,B.Y,B.W*.395f,B.H};
    }
    float Fraction(int32 I,float U)const
    {
        const FBox T=Track(I);
        return FMath::Clamp((U-T.X)/T.W,0.f,1.f);
    }
};

// A small city illumination. The arch, sea, lateen sail and church are
// drawn in the same canvas batch as the rest of the menu.
struct FHarbour : FMark
{
    static inline const FTint Deep=Pigment(0x081419);
    static inline const FTint Bronze=Pigment(0xb38b56);
    static inline const FTint Reed=Pigment(0xe0b676);
    static inline const FTint Paper=Pigment(0xffedc6);

    FHarbour(FPaint& Paint,float X,float Y,float Width):FMark(Paint,X,Y,Width){}
    void Wash(float X,float Y,float W,float H,FTint A,FTint B)
    {
        P.Gradient(U(X),V(Y),W*K,H*K,A,B);
    }
    void Band(float X,float Y,float W,float H,FTint C){Wash(X,Y,W,H,C,C);}

    void Dome(float X,float Y,float R,FTint Roof,FTint Wall)
    {
        P.Disk(U(X),V(Y),R*K,Roof,Mix(Roof,Deep,.28f),30,.62f);
        for(int32 I=-2;I<=2;++I)
            L(X+I*.32f*R,Y,X+I*.11f*R,Y-.57f*R,Fade(Paper,.34f),.24f);
        Wash(X-R,Y,2*R,.83f*R,Wall,Mix(Wall,Deep,.55f));
        Band(X-R,Y,2*R,.07f*R,Reed);
        for(int32 I=-3;I<=3;++I)
        {
            const float A=X+I*.252f*R;
            Band(A-.052f*R,Y+.2f*R,.104f*R,.27f*R,Deep);
            if(I!=-2&&I!=1)Band(A-.034f*R,Y+.23f*R,.068f*R,.20f*R,Paper);
        }
    }
    void Paint()
    {
        const FTint Sky=Pigment(0x173446),Sea=Pigment(0x1d535d);
        const FTint Coral=Pigment(0xdc8762),Plum=Pigment(0x634251),Clay=Pigment(0xb4533a);
        const FTint Shade=Pigment(0x233340);
        Wash(0,0,100,70,Sky,Plum);
        Wash(0,70,100,23,Plum,Coral);
        P.Disk(U(50),V(48),38*K,Fade(Honey,.38f),Fade(Honey,0),56);
        Dot(50,48,12,Paper,Reed,54);
        Arc(50,48,14,0,360,Fade(Paper,.55f),.20f,52);
        for(int32 I=0;I<26;++I)
        {
            const float A=16+(I*43)%68,B=24+(I*17)%35;
            if((A-50)*(A-50)+(B-48)*(B-48)>269)Sun(A,B,I%4?.44f:.93f,Paper);
        }
        for(int32 S:{-1,1})
        {
            for(int32 I=0;I<7;++I)
            {
                const float A=50+S*(13+I*5),B=69+((I+3*S)*11+60)%10;
                T(FMath::Max(0.f,A-18),85,A+3,B,FMath::Min(100.f,A+21),85,Plum);
                Wash(A-4,B,8,20,Mix(Plum,Coral,.24f),Shade);
                T(A-5,B,A,B-3,A+5,B,Plum);
            }
        }
        Band(8,82,84,15,Shade);
        L(50,64,50,48,Deep,.93f);
        L(47.8f,51.3f,52.2f,51.3f,Deep,.81f);
        Dome(50,64,15.6f,Pigment(0x567579),Pigment(0xa7634b));
        for(int32 S:{-1,1})
        {
            Dome(50+S*16,73,9.2f,Sea,Clay);
            const float A=50+S*12.5f;
            Wash(A-2,68,4,17,Coral,Plum);
            T(A-2.5f,68,A,65,A+2.5f,68,Shade);
            Band(A-.5f,70,1,3,Deep);
        }
        Dome(50,76,10,Clay,Plum);
        for(int32 I=0;I<11;++I)
        {
            const float A=10+I*8,B=85-(I*47)%6;
            Wash(A-4,B,8,96-B,I%2?Plum:Shade,Deep);
            T(A-5,B,A,B-3,A+5,B,I%2?Clay:Coral);
            for(int32 J:{-1,1})Band(A+J*1.5f-.44f,B+1.2f,.88f,1.6f,Reed);
        }
        for(int32 S:{-1,1})for(int32 I=0;I<3;++I)
        {
            const float A=50+S*(29+3*I),B=69+(I*7)%11;
            P.Disk(U(A),V(82),2.45f*K,Deep,Deep,12,(92-B)/2.45f);
        }
        Wash(0,90,100,39,Sea,Deep);
        for(int32 I=0;I<59;++I)
        {
            const float A=50+(I*29)%21-10,B=91+.52f*I;
            const float D=.8f+(I*23)%7;
            L(A-D,B,A+D,B,Fade(I%3?Reed:Paper,.67f-.009f*I),.26f);
        }
        for(int32 I=0;I<33;++I)
        {
            const float A=14+(I*41)%64,B=93+(I*17)%26;
            L(A,B,A+3+I%6,B,Fade(Mist,.4f),.23f);
        }
        // The spar extends above the city's reflection.
        L(64,88,64,108,Deep,.68f);
        T(54,104,71,88,70,104,Paper);
        T(57,103,69,92,66,102,Reed);
        L(52,105,72,87,Deep,.54f);
        Q(49,106,76,106,71,110,53,110,Deep,Deep);
        L(52,107,73,107,Clay,.55f);
        for(int32 I=0;I<3;++I)L(53+I*2,111+I,72-I*2,111+I,Fade(Deep,.68f),.58f);
        Wash(0,111,100,18,Fade(Deep,0),Deep);
        Band(0,129,100,29,Deep);
        // Inlaid stone around a semicircular opening.
        Band(0,0,100,9,Deep);
        for(int32 S:{-1,1})
        {
            FPoint Last=Pt(50,9);
            for(int32 I=1;I<=32;++I)
            {
                const float A=I*PI/64;
                const FPoint Next=Pt(50+S*41*FMath::Sin(A),50-41*FMath::Cos(A));
                P.Tri(Pt(50+50*S,9),Last,Next,Deep);
                Last=Next;
            }
            P.Tri(Pt(50+50*S,9),Last,Pt(50+50*S,50),Deep);
            Band(S<0?0:91,50,9,79,Deep);
            for(int32 I:{0,1,2})
            {
                const float A=50+S*(41+I*1.25f);
                L(A,50,A,116,I==1?Bronze:Reed,I==1?.6f:.23f);
            }
            Sun(50+S*35,16,4.9f,Reed);
            Jewel(50+S*35,16,1.5f,Deep);
            Jewel(50+S*42.25f,116,1.12f,Gold);
        }
        for(int32 I:{0,1,2})Arc(50,50,41+I*1.25f,180,360,I==1?Bronze:Reed,I==1?.62f:.25f,56);
        for(int32 I=0;I<=16;++I)
        {
            const float A=I*PI/16;
            Dot(50+42.25f*FMath::Cos(A),50-42.25f*FMath::Sin(A),.73f,Paper,Bronze);
        }
        P.FlowerRule(U(17),V(123),66*K);
    }
};

#define PAUSE_TX(En,Pt) (View.PT?TEXT(Pt):TEXT(En))

struct FMenu final : FPaint
{
    const FRegiaPauseView& View;
    const FLayout& L;
    const float Centre;

    // Resolve after startup. The original menu shares the miniature's pigments.
    // Keep dark ink under warning text and on the light selected row.
    const bool Styled=RegiaInterface::Styled();
    const FTint Deep=Styled?Ink:FHarbour::Deep;
    const FTint Pool=Styled?Slate:Pigment(0x122c32);
    const FTint Silk=Styled?Mix(Slate,Gold,.05f):Pigment(0x21464a);
    const FTint Bronze=Styled?Brass:FHarbour::Bronze;
    const FTint Reed=Styled?Honey:FHarbour::Reed;
    const FTint Paper=Styled?Ivory:FHarbour::Paper;
    const FTint Garnet=Styled?Mix(Ink,Rose,.15f):Pigment(0x722e2b);
    const FTint Ash=Styled?Mix(Smoke,Mist,.33f):Pigment(0xa4b8b6);
    const FTint Rail=Styled?Mix(Slate,Ivory,.2f):Pigment(0x648385);

    FMenu(AHUD& Owner,UCanvas& Canvas,const FRegiaPauseView& State,const FLayout& Sizes):
        FPaint(Owner,Canvas,Sizes.K,Sizes.OX,Sizes.OY),View(State),L(Sizes),Centre(L.X+L.Span*.5f)
    {
        UseGuideType();
        FineLines=true;
    }

    void Rim(float X,float Y,float W,float H,FTint TopEdge,FTint BaseEdge,
             FTint TopFill,FTint BaseFill,float Radius,float Weight=2.f)
    {
        const float S=Weight*StrokeScale;
        Cut(X,Y,W,H,TopEdge,BaseEdge,Radius);
        Cut(X+S,Y+S,W-2*S,H-2*S,TopFill,BaseFill,Radius-StrokeScale);
    }

    void IlluminatedFrame()
    {
        Folio::Shade(*this,.54f);
        Folio::Book(*this,22,22,L.W-44,L.H-44);
        if(L.Spread)
        {
            const auto Subject=(View.Expedition||View.Cistern)?Folio::EPlate::Catacomb:Folio::EPlate::Marmara;
            const float X=33,Y=33,W=L.Narrow?L.W-66:466,H=L.Narrow?121:L.H-66;
            Folio::Print(*this,Subject,X,Y,W,H,.5f,L.Narrow?.33f:.5f);
            Gradient(X,Y+H*(L.Narrow?0:.6f),W,H*(L.Narrow?1:.4f),Fade(Ink,L.Narrow?.35f:0.f),Fade(Ink,.98f));
            Folio::Border(*this,X+6,Y+6,W-12,H-12,Fade(Gold,.82f),1.3f);
            Mid(PAUSE_TX("Constantinople","Constantinopla"),X+W*.5f,Y+H-(L.Narrow?77:111),46,Ivory,W-50);
            Mid(TEXT("1 1 5 0"),X+W*.5f,Y+H-(L.Narrow?32:55),22,Gold,W-90);
            if(!L.Narrow)
            {
                Rect(512,65,1,L.H-130,Edge);
                for(float A:{.18f,.5f,.82f})Diamond(512,L.H*A,4,Brass,2);
                Folio::Seal(*this,507,109,27);
            }
            return;
        }
        if(L.Guide)
        {
            Folio::Seal(*this,86,81,33);
            Folio::Band(*this,137,116,L.W-209,Brass,.86f);
            if(!L.Narrow)
            {
                const float Room=(L.Span-44)*.5f;
                for(float A:{L.X,L.X+Room+44})Rect(A-11,139,Room+22,525,Fade(Ink,.5f));
            }
        }
    }

    void FolioAction(int32 Id,const FString& Text,bool Alert)
    {
        const FBox B=L.Box(Id);
        const bool Locked=L.Page==0&&Id==3&&!View.CanLeave;
        const bool Hot=Id==View.Row&&!Locked;
        if(L.Page==0)
        {
            const FTint C=Locked?Smoke:Hot?Folio::Script:Ivory;
            if(Hot)
            {
                Gradient(B.X,B.Y,B.W,B.H,Folio::Paper,Pigment(0xe7c998),true);
                Rect(B.X,B.Y,6,B.H,Folio::Wax);
                Folio::Pointer(*this,B.X+B.W-26,B.CY(),Folio::Rubric,7);
            }
            else Folio::Row(*this,B.X,B.Y,B.W,B.H,false,false);
            Icon(Id,B.X+43,B.CY(),Locked?Smoke:Hot?Folio::Rubric:Gold,Locked);
            Label(Text,B.X+89,B.CY(),L.Narrow?36:33,C,B.W-136);
        }
        else
        {
            const FTint C=Folio::Button(*this,B.X,B.Y,B.W,B.H,Hot,true,Alert&&Hot);
            if(Hot)Folio::Pointer(*this,B.X+22,B.CY(),Alert?Light:Folio::Rubric,5);
            Mid(Text,B.CX()+4,B.CY(),L.Page==1?25:30,C,B.W-57);
        }
    }

    FString SettingName(int32 Id)const
    {
        switch(Id)
        {
        case 0:return PAUSE_TX("Mouse sensitivity","Sensibilidade do mouse");
        case 1:return PAUSE_TX("Invert mouse Y","Inverter eixo Y do mouse");
        case 2:return PAUSE_TX("Keyboard & stick speed","Giro com teclado e analógico");
        case 3:return PAUSE_TX("Master volume","Volume geral");
        case 4:return PAUSE_TX("Field of view","Campo de visão");
        case 5:return PAUSE_TX("Restore defaults","Restaurar padrões");
        default:return PAUSE_TX("Back","Voltar");
        }
    }
    FString SettingHelp()const
    {
        switch(View.Row)
        {
        case 0:return PAUSE_TX("Turn farther with the same hand movement. Lower it for finer aim. The stick has its own speed.",
            "Gire mais com o mesmo movimento da mão. Reduza para mirar com precisão. O analógico tem ajuste próprio.");
        case 1:return View.Invert?PAUSE_TX("Moving the mouse forward looks down. Turn this off to look up instead.",
            "Mover o mouse para a frente faz olhar para baixo. Desative para olhar para cima."):
            PAUSE_TX("Moving the mouse forward looks up. Invert this axis to look down instead.",
            "Mover o mouse para a frente faz olhar para cima. Inverta o eixo para olhar para baixo.");
        case 2:return PAUSE_TX("Adjust how fast the camera turns with the keys or right stick. Mouse sensitivity stays the same.",
            "Ajuste o giro da câmera com as teclas ou o analógico direito. A sensibilidade do mouse não muda.");
        case 3:return PAUSE_TX("Adjust all game sounds together. At zero the game is silent.",
            "Ajuste todos os sons do jogo de uma vez. Em zero, o jogo fica em silêncio.");
        case 4:return PAUSE_TX("A wider view reveals more on either side. A narrower view brings the centre closer.",
            "Um campo maior mostra mais nas laterais. Um campo menor aproxima o centro.");
        case 5:return PAUSE_TX("Reset only these five controls. The other city settings and your language stay as they are.",
            "Redefina só estes cinco ajustes. O idioma e as demais opções da cidade não mudam.");
        default:return PAUSE_TX("Return to the pause menu. Your current settings remain active.",
            "Volte à pausa. Os ajustes atuais continuam ativos.");
        }
    }

    void Demonstration(float X,float Y,float R)
    {
        // Diagrams reflect the actual discrete value. No dummy switches.
        const auto Tone=Folio::Rubric,Quiet=Folio::Sepia;
        if(View.Row==3)
        {
            for(int32 I=0;I<10;++I)
            {
                const float H=R*(.22f+.09f*I);
                Rect(X-R+I*R*.2f,Y+.57f*R-H,.135f*R,H,View.Volume>10*I?Tone:Folio::Ruling);
            }
        }
        else if(View.Row==4)
        {
            const float A=View.Lens*.5f;
            const float DX=R*FMath::Sin(FMath::DegreesToRadians(A)),DY=R*FMath::Cos(FMath::DegreesToRadians(A));
            Y+=R*.5f;
            Tri({X,Y},{X-DX,Y-DY},{X+DX,Y-DY},Fade(Folio::Wax,.24f));
            Arc(X,Y,R,-144,-36,Folio::Ruling,2,32);
            Arc(X,Y,R,-90-A,-90+A,Tone,4,32);
            for(float Side:{-1.f,1.f})Line(X,Y,X+Side*DX,Y-DY,Tone,2);
            Disk(X,Y,R*.11f,Gold,Tone);
        }
        else if(View.Row==1)
        {
            const float D=View.Invert?1.f:-1.f;
            Arc(X,Y,.56f*R,0,360,Folio::Ruling,1.8f);
            Line(X,Y-D*.55f*R,X,Y+D*.52f*R,Tone,3);
            Tri({X,Y+D*.8f*R},{X-.20f*R,Y+D*.38f*R},{X+.20f*R,Y+D*.38f*R},Tone);
            for(float Side:{-1.f,1.f})Diamond(X+Side*R*.56f,Y,.066f*R,Quiet);
        }
        else if(View.Row==0||View.Row==2)
        {
            const float T=View.Row==0?(View.Mouse-25)/275.f:(View.Stick-40)/180.f;
            const float Angle=180.f+180.f*T;
            Y+=.42f*R;
            Arc(X,Y,R,180,360,Folio::Ruling,1.6f,40);
            Arc(X,Y,R,180,Angle,Tone,4,40);
            for(int32 I=0;I<=12;++I)
            {
                const float A=PI*(1+I/12.f);
                const float U=R*FMath::Cos(A),V=R*FMath::Sin(A);
                Line(X+U*.81f,Y+V*.81f,X+U*.94f,Y+V*.94f,Quiet,I%3?1:2);
            }
            const float Dir=FMath::DegreesToRadians(Angle);
            Line(X,Y,X+R*.8f*FMath::Cos(Dir),Y+R*.8f*FMath::Sin(Dir),Tone,3.5f);
            Disk(X,Y,.092f*R,Light,Tone);
        }
        else Folio::Seal(*this,X,Y,.67f*R);
    }

    void FolioSettings()
    {
        Label(PAUSE_TX("Controls & settings","Controles e ajustes"),L.X-2,L.Narrow?63:77,
            L.Narrow?39:44,Ivory,L.Span*.75f);
        const auto Key=View.Pad?TEXT("LB / RB"):TEXT("Tab");
        End(FString(Key)+PAUSE_TX("  ·  Group","  ·  Grupo"),L.X+L.Span,L.Narrow?64:81,18,Gold,L.Span*.23f);
        for(int32 I:{0,3})
        {
            const auto Section=L.Section(I);
            const bool Active=View.Row>=I&&View.Row<(I?5:3);
            Rect(Section.X,Section.CY()+13,Section.W,1,Active?Brass:Edge);
            if(Active)Diamond(Section.X+6,Section.CY()-3,4,Gold,1.4f);
            Label(I?PAUSE_TX("II   SOUND & VIEW","II   SOM E VISÃO"):PAUSE_TX("I   LOOK CONTROLS","I   CÂMERA"),
                Section.X+18,Section.CY()-3,18,Active?Gold:Mist,Section.W-38);
        }
        const int32 Values[]={View.Mouse,int32(View.Invert),View.Stick,View.Volume,View.Lens};
        const float Minima[]={25,0,40,0,65},Maxima[]={300,1,220,100,103};
        const auto Reading=[&](int32 I)->FString
        {
            if(I==1)return View.Invert?PAUSE_TX("On","Sim"):PAUSE_TX("Off","Não");
            if(I>=5)return FString();
            return FString::FromInt(Values[I])+(I==4?TEXT("°"):TEXT("%"));
        };
        for(int32 I=0;I<5;++I)
        {
            const auto B=L.Box(I),T=L.Track(I);
            const float Y=L.Narrow&&I!=1?B.Y+22:B.CY();
            const bool Active=View.Row==I;
            const auto C=Folio::Row(*this,B.X,B.Y,B.W,B.H,Active,false);
            if(Active)Folio::Pointer(*this,B.X+19,Y,Gold,4.5f);
            Label(SettingName(I),B.X+34,Y,L.Narrow?24:22.5f,C,L.Narrow?B.W-166:T.X-B.X-58);
            End(Reading(I),B.X+B.W-14,Y,24,Active?Light:Ivory,81);
            if(I==1)
            {
                const float A=B.X+B.W-167;
                Folio::Border(*this,A,Y-14,73,28,View.Invert?Gold:Mist,1.6f);
                Rect(A+(View.Invert?44:4),Y-10,25,20,View.Invert?Light:Smoke);
                continue;
            }
            const float T01=FMath::Clamp((Values[I]-Minima[I])/(Maxima[I]-Minima[I]),0.f,1.f);
            const float Stop=T.X+T.W*T01;
            Rect(T.X,T.CY()-2,T.W,4,Rail);
            Gradient(T.X,T.CY()-3,T.W*T01,6,Brass,Gold,true);
            for(int32 J=0;J<=4;++J)
            {
                const float U=T.X+J*T.W*.25f;
                Rect(U-1,T.CY()-6,2,12,U<=Stop?Gold:Smoke);
            }
            Disk(Stop,T.CY(),12,Active?Folio::Wax:Slate,Ink);
            Arc(Stop,T.CY(),11,0,360,Active?Light:Gold,2);
            Diamond(Stop,T.CY(),4,Light);
        }
        const float X=L.Narrow?L.X:L.X+L.Span+39.f;
        const float Y=L.Narrow?633.f:46.f;
        const float W=L.Narrow?L.Span:L.W-X-47,H=L.Narrow?164.f:631.f;
        Folio::Leaf(*this,X,Y,W,H,!L.Narrow);
        const int32 Active=View.Row;
        if(L.Narrow)
        {
            Demonstration(X+83,Y+78,51);
            Label(SettingName(Active),X+169,Y+32,24,Folio::Rubric,W-193);
            Folio::TextBlock(*this,SettingHelp(),X+169,Y+55,W-193,H-68,21,Folio::Script,0,true);
        }
        else
        {
            const float U=X+W*.5f;
            Mid(SettingName(Active),U,Y+56,34,Folio::Script,W-55);
            Folio::Band(*this,X+45,Y+96,W-90,Folio::Sepia,.89f);
            Demonstration(U,Y+202,92);
            if(Active<5)Mid(Reading(Active),U,Y+303,43,Folio::Rubric,W-63);
            Folio::TextBlock(*this,SettingHelp(),X+38,Y+346,W-76,134,23,Folio::Script,.5f,true);
            Rect(X+39,Y+502,W-78,1,Folio::Ruling);
            Folio::TextBlock(*this,PAUSE_TX("Restore defaults changes only the five controls on this page.",
                  "Restaurar padrões afeta apenas os cinco ajustes desta página."),X+38,Y+523,W-76,80,20,Folio::Sepia,.5f);
        }
        Button(5,PAUSE_TX("Reset this page","Redefinir esta página"));
        Button(6,SettingName(6));
    }

#include "IronPause.inl"

    void Frame()
    {
        if(L.Dark){IronFrame();return;}
        if(Folio::On()){IlluminatedFrame();return;}
        Rect(-Left/Scale,-Top/Scale,Surface.SizeX/Scale,Surface.SizeY/Scale,Fade(Deep,.68f));
        Cut(14,21,L.W-28,L.H-32,Fade(Deep,.6f),Fade(Deep,.75f),25);
        Rim(23,23,L.W-46,L.H-46,Reed,Bronze,Pool,Deep,19);
        Rim(32,32,L.W-64,L.H-64,Fade(Bronze,.54f),Fade(Bronze,.54f),Pool,Deep,14,1);
        for(float A:{43.f,L.W-43})for(float B:{43.f,L.H-43})
        {
            Diamond(A,B,10,Deep);
            Star(A,B,9,Gold);
        }
        if(!L.Spread)return;
        const FString City=PAUSE_TX("Constantinople","Constantinopla");
        if(L.Narrow)
        {
            Mid(City+TEXT("  ·  1150"),Centre,105,34,Gold,L.Span);
            FlowerRule(L.X+86,147,L.Span-172);
        }
        else
        {
            FHarbour(*this,278,278,468).Paint();
            Mid(City,278,676,46,Paper,419);
            Mid(TEXT("1 1 5 0"),278,736,25,Gold,160);
            for(float A:{130.f,330.f})Rule(A,736,96,Bronze);
            Line(519,49,519,L.H-49,Edge);
            for(float B:{80.f,L.H*.5f,L.H-80})Diamond(519,B,4,Gold,1.65f);
        }
    }

    void Icon(int32 Id,float X,float Y,FTint C,bool Lock=false)
    {
        FMark M(*this,X,Y,39);
        if(Lock)
        {
            M.Arc(50,43,19,180,360,C,6);
            M.L(31,43,31,51,C,6); M.L(69,43,69,51,C,6);
            M.Q(22,49,78,49,78,84,22,84,C,C);
            M.Jewel(50,66,7,Deep);
        }
        else if(Id==0)M.T(27,13,87,50,27,87,C);
        else if(Id==1)
        {
            for(int32 I=0;I<3;++I)
            {
                const float A=I==1?63.f:37.f,B=24+I*26;
                M.L(10,B,A-10,B,C,5); M.L(A+10,B,90,B,C,5);
                M.Jewel(A,B,9,C);
            }
        }
        else if(Id==2)
        {
            for(int32 S:{-1,1})
            {
                M.L(50,29,50+S*23,19,C,5);
                M.L(50+S*23,19,50+S*40,19,C,5);
                M.L(50+S*40,17,50+S*40,75,C,5);
                M.L(50+S*40,73,50+S*23,73,C,5);
                M.L(50+S*23,73,50,82,C,5);
                for(float B:{39.f,53.f})M.L(50+S*12,B+5,50+S*30,B,C,4);
            }
            M.L(50,29,50,82,C,5);
        }
        else if(Id==3)
        {
            M.Arc(50,48,30,180,360,C,6);
            for(float A:{20.f,80.f})M.L(A,48,A,86,C,6);
            M.L(9,86,91,86,C,6);
            M.Arc(50,62,12,180,360,C,6);
            for(float A:{38.f,62.f})M.L(A,62,A,86,C,6);
        }
        else
        {
            M.Arc(50,54,33,-58,238,C,6,26);
            M.L(50,9,50,53,C,7);
        }
    }

    void Button(int32 Id,const FString& Text,bool Alert=false)
    {
        if(L.Dark){IronAction(Id,Text,Alert);return;}
        if(Folio::On()){FolioAction(Id,Text,Alert);return;}
        const FBox B=L.Box(Id);
        const bool Main=L.Page==0,Locked=Main&&Id==3&&!View.CanLeave;
        const bool Hot=View.Row==Id&&!Locked;
        const FTint Body=Locked?Deep:Alert?Garnet:Pool;
        const FTint TextColor=Locked?Ash:Hot?Deep:Ivory;
        const FTint Mark=Locked?Ash:Hot?Garnet:Gold;
        Rim(B.X,B.Y,B.W,B.H,Hot?Light:Locked?Fade(Smoke,.36f):Bronze,Hot?Gold:Edge,
            Hot?Paper:Body,Hot?Reed:Mix(Body,Deep,.33f),10);
        if(Main)
        {
            Icon(Id,B.X+46,B.CY(),Mark,Locked);
            Line(B.X+86,B.Y+14,B.X+86,B.Y+B.H-14,Fade(Mark,.42f));
            const float Limit=B.W-164;
            Label(Text,B.X+112,B.CY(),L.Narrow?35:32,TextColor,Limit);
        }
        else Mid(Text,B.CX(),B.CY(),30,TextColor,B.W-67);
        if(Hot)
        {
            if(!Main)Diamond(B.X+21,B.CY(),5,Mark,1.6f);
            Diamond(B.X+B.W-25,B.CY(),6,Mark,1.6f);
        }
    }

    void Home()
    {
        if(!L.Dark)
        {
            const float Y=L.Narrow?209:111;
            Mid(PAUSE_TX("Paused","Pausa"),Centre,Y,59,Ivory,L.Span);
            Mid(View.Scene,Centre,Y+60,27,Gold,L.Span-25);
            FlowerRule(L.X+34,Y+101,L.Span-68);
        }
        Button(0,View.Opening?(View.HasChest?PAUSE_TX("Enter Mangana","Entrar em Mangana"):
            PAUSE_TX("Explore the city","Explorar a cidade")):PAUSE_TX("Resume","Continuar"));
        Button(1,PAUSE_TX("Controls & settings","Controles e ajustes"));
        Button(2,PAUSE_TX("Key guide","Guia de comandos"));
        Button(3,View.Opening?PAUSE_TX("Português","English"):View.Palace?PAUSE_TX("Return to workshop","Voltar à oficina"):
            View.Expedition?PAUSE_TX("Return home","Voltar para casa"):PAUSE_TX("Return to the street","Voltar à rua"));
        Button(4,PAUSE_TX("Quit game","Sair do jogo"));
    }

    const TCHAR* ConfirmationTitle()const
    {
        return L.Page==3?PAUSE_TX("Quit the game?","Sair do jogo?"):
            View.Palace?PAUSE_TX("Return to workshop?","Voltar à oficina?"):View.Expedition?
            PAUSE_TX("Return home?","Voltar para casa?"):PAUSE_TX("Return to the street?","Voltar à rua?");
    }

    const TCHAR* Consequence()const
    {
        return View.Expedition?
            (View.Banked?PAUSE_TX("Your loot is safe in the home chest.","Seu saque está guardado no baú de casa."):
            PAUSE_TX("You will lose everything in your satchel. Your home chest and weapons are safe.",
                     "Você perderá todo o saque da bolsa. Seu baú e suas armas estão a salvo.")):
            View.ChestUnavailable?
            PAUSE_TX("This session could not open the home chest. Your expedition saves are unchanged.",
                     "Esta sessão não pôde abrir o baú de casa. Seus dados de expedição estão intactos."):
            View.HasChest?
            PAUSE_TX("Your chest, weapon and upgrades are saved. The workshop winch resets when you quit.",
                     "Seu baú, sua arma e melhorias ficam salvos. O guincho reinicia ao sair."):
            View.Chapter?
            PAUSE_TX("Completed objectives carry over. Any unfinished fight starts again when you return.",
                     "Os objetivos concluídos ficam registrados. Ao voltar, a luta em andamento recomeça."):
            View.CanLeave?
            PAUSE_TX("Any unfinished fight starts again when you return. Equipment previews are temporary.",
                     "Ao voltar, a luta em andamento recomeça. As prévias de equipamento são temporárias."):
            PAUSE_TX("The game will close. Any changes made in preview are temporary.",
                     "O jogo será fechado. As alterações feitas na prévia são temporárias.");
    }

    void ConfirmationActions()
    {
        const bool Quit=L.Page==3;
        Button(0,PAUSE_TX("Cancel","Cancelar"));
        Button(1,Quit?PAUSE_TX("Quit game","Sair do jogo"):
            View.Palace?PAUSE_TX("To workshop","À oficina"):View.Expedition?
            PAUSE_TX("Return home","Voltar para casa"):PAUSE_TX("Leave","Voltar à rua"),true);
    }

    void Confirm()
    {
        if(L.Dark){IronConfirm();return;}
        const bool Quit=L.Page==3;
        const float Y=L.Narrow?376:239;
        Disk(Centre,Y-97,38,Garnet,Deep,32);
        Arc(Centre,Y-97,37,0,360,Bronze,1.5f,38);
        Icon(Quit?4:3,Centre,Y-97,Light);
        Mid(ConfirmationTitle(),
            Centre,Y,47,Ivory,L.Span);
        Mid(View.Scene,Centre,Y+57,25,Gold,L.Span-20);
        FlowerRule(L.X+33,Y+97,L.Span-66);
        Paragraph(Consequence(),Centre,Y+151,L.Span-48,27,Mist,3,true);
        ConfirmationActions();
    }

    void Setting(int32 Id,const FString& Name,int32 Value,int32 Min,int32 Max)
    {
        const FBox B=L.Box(Id),T=L.Track(Id);
        const bool Hot=View.Row==Id,Toggle=Id==1;
        const float Y=L.Narrow&&!Toggle?B.Y+32:B.CY();
        const float EndX=B.X+B.W-33;
        const FTint Accent=Hot?Light:Gold;
        Rim(B.X,B.Y,B.W,B.H,Hot?Gold:Edge,Hot?Reed:Fade(Bronze,.32f),Hot?Silk:Pool,Hot?Pool:Deep,8);
        if(Hot)Diamond(B.X+16,B.CY(),5,Gold,1.75f);
        Label(Name,B.X+34,Y,27,Ivory,L.Narrow?B.W-200:T.X-B.X-63);
        if(Toggle)
        {
            const float A=EndX-170;
            Plate(A,Y-16,68,32,View.Invert?Up:Ash,View.Invert?Silk:Deep,14);
            Disk(A+(View.Invert?51:17),Y,11,Ivory,View.Invert?Up:Ash);
            End(View.Invert?PAUSE_TX("On","Sim"):PAUSE_TX("Off","Não"),EndX,Y,27,Accent,88);
            return;
        }
        End(FString::FromInt(Value)+(Id==4?TEXT("°"):TEXT("%")),EndX,Y,27,Accent,109);
        const float Ratio=FMath::Clamp((Value-Min)/float(Max-Min),0.f,1.f);
        const float A=T.X+T.W*Ratio;
        Rect(T.X,T.CY()-3,T.W,6,Rail);
        Gradient(T.X,T.CY()-3,A-T.X,6,Reed,Light,true);
        for(int32 I=0;I<=4;++I)
        {
            const float U=T.X+I*T.W*.25f;
            Line(U,T.CY()-7,U,T.CY()+7,U>A?Ash:Gold,1.6f);
        }
        Diamond(A,T.CY(),14,Deep,1.36f);
        Diamond(A,T.CY(),11,Hot?Light:Reed,1.36f);
        Diamond(A,T.CY(),5,Hot?Garnet:Deep,1.36f);
    }

    void Settings()
    {
        if(L.Dark){IronControls();return;}
        if(Folio::On()){FolioSettings();return;}
        Mid(PAUSE_TX("Controls & settings","Controles e ajustes"),Centre,89,45,Ivory,L.Span-40);
        FlowerRule(L.X,131,L.Span);
        Setting(0,PAUSE_TX("Mouse sensitivity","Sensibilidade do mouse"),View.Mouse,25,300);
        Setting(1,PAUSE_TX("Invert mouse Y","Inverter eixo Y do mouse"),View.Invert?1:0,0,1);
        Setting(2,PAUSE_TX("Keyboard & stick look speed","Giro da câmera · teclado e analógico"),View.Stick,40,220);
        Setting(3,PAUSE_TX("Master volume","Volume geral"),View.Volume,0,100);
        Setting(4,PAUSE_TX("Field of view","Campo de visão"),View.Lens,65,103);
        Button(5,PAUSE_TX("Restore defaults","Restaurar padrões"));
        Button(6,PAUSE_TX("Back","Voltar"));
    }

    void Bindings(bool Combat)
    {
        const float W=L.Narrow?L.Span:(L.Span-44)*.5f;
        const float X=L.X+(Combat&&!L.Narrow?W+44:0);
        const float Y=L.Narrow?(Combat?(L.Dark?571:645):138):164;
        const float Step=L.Narrow?(L.Dark?38.f:44.f):47.f;
        const float Keys=X+.609f*W,Pad=X+.88f*W;
        const bool Home=Folio::On()&&!View.Expedition&&(View.HasChest||View.ChestUnavailable);
        Label(!Combat?PAUSE_TX("Exploration","Exploração"):Home?PAUSE_TX("Home & travel","Casa e viagens"):
            PAUSE_TX("Combat","Combate"),X,Y,30,Gold,W*.411f);
        Mid(PAUSE_TX("Keys / mouse","Teclas / mouse"),Keys,Y,21,View.Pad?Ash:Gold,W*.295f);
        Mid(PAUSE_TX("Gamepad","Controle"),Pad,Y,21,View.Pad?Gold:Ash,W*.214f);
        Line(X,Y+25,X+W,Y+25,Bronze);
        // Mark the active input independently of the palette.
        const float Device=View.Pad?Pad:Keys;
        Rect(Device-W*.058f,Y+22,W*.116f,4,Gold);
        int32 Index=0;
        auto Entry=[&](const TCHAR* Action,const TCHAR* Key,const TCHAR* ButtonName,int32 Arrows=0)
        {
            const float B=Y+49+Step*Index;
            if(Index%2==0)Rect(X-5,B-.5f*Step,W+10,Step,Fade(Silk,.38f));
            Label(Action,X+4,B,23,Ivory,W*.424f);
            Mid(Key,Keys,B,22,View.Pad?Mist:Gold,W*.311f);
            const FTint Color=View.Pad?Gold:Mist;
            if(Arrows==3)
                for(int32 J=0;J<3;++J)DPad(*this,J,Pad+(J-1)*35,B,Color,25);
            else if(Arrows==1)
            {
                DPad(*this,3,Pad-34,B,Color,25);
                Mid(ButtonName,Pad+19,B,22,Color,67);
            }
            else Mid(ButtonName,Pad,B,22,Color,W*.219f);
            ++Index;
        };
        if(View.Expedition&&Combat)
        {
            Entry(PAUSE_TX("Light attack","Ataque leve"),PAUSE_TX("Left click","Clique esq."),TEXT("RT"));
            Entry(PAUSE_TX("Heavy / draw","Forte / puxar"),PAUSE_TX("Right click","Clique dir."),TEXT("RB"));
            Entry(PAUSE_TX("Guard / parry","Bloquear / aparar"),TEXT("Q"),TEXT("LT"));
            Entry(PAUSE_TX("Roll","Rolar"),PAUSE_TX("Space","Espaço"),TEXT("A"));
            Entry(PAUSE_TX("Spells","Feitiços"),TEXT("1  /  2  /  3"),TEXT(""),3);
            Entry(PAUSE_TX("Flask","Frasco"),TEXT("R"),TEXT("X"));
            Entry(PAUSE_TX("Hold ground","Ficar parado"),TEXT("Shift"),TEXT("LB"));
            Entry(PAUSE_TX("Begin / use door","Iniciar / usar porta"),TEXT("F / Enter"),TEXT("Y"));
            Entry(PAUSE_TX("Combat help","Ajuda de combate"),TEXT("F1"),TEXT("View"));
            Entry(PAUSE_TX("Display options","Opções de tela"),TEXT("F2"),TEXT("L3"));
            return;
        }
        if(View.Expedition)
        {
            Entry(PAUSE_TX("Move","Mover"),TEXT("W A S D"),TEXT("LS"));
            Entry(PAUSE_TX("Aim","Mirar"),TEXT("Mouse"),TEXT("RS"));
            Entry(PAUSE_TX("Change camera","Mudar câmera"),TEXT("C"),TEXT("R3"));
            Entry(PAUSE_TX("Zoom","Zoom"),PAUSE_TX("Wheel","Roda"),TEXT("—"));
            Entry(PAUSE_TX("Sound","Som"),TEXT("M"),TEXT("—"));
            Entry(PAUSE_TX("Language","Idioma"),TEXT("P"),TEXT("—"));
            Entry(PAUSE_TX("Pause","Pausa"),TEXT("Esc"),TEXT("Menu"));
            Entry(PAUSE_TX("Floor map","Mapa do andar"),TEXT("Tab"),TEXT(""),1);
            Entry(PAUSE_TX("Abandon loot","Deixar saque"),TEXT("B  × 2"),TEXT("Menu"));
            return;
        }
        if(View.HasChest||View.ChestUnavailable)
        {
            if(Combat&&View.ChestUnavailable)
            {
                Entry(PAUSE_TX("Chest unavailable","Baú indisponível"),TEXT("—"),TEXT("—"));
                Entry(PAUSE_TX("Practice yard","Pátio de treino"),TEXT("B"),TEXT("L3"));
            }
            else if(Combat)
            {
                Entry(PAUSE_TX("Home chest","Baú de casa"),TEXT("I"),PAUSE_TX("D-pad up","Dir. cima"));
                Entry(PAUSE_TX("Select a weapon","Selecionar arma"),TEXT("W / S"),PAUSE_TX("D-pad","Direcional"));
                Entry(PAUSE_TX("Equip","Equipar"),TEXT("Enter"),TEXT("A"));
                Entry(PAUSE_TX("Forge / improve","Forjar / melhorar"),TEXT("F"),TEXT("Y"));
                Entry(PAUSE_TX("Close chest","Fechar baú"),TEXT("Esc"),TEXT("B"));
                Entry(PAUSE_TX("Bell Vault shortcut","Atalho à cripta"),TEXT("Y"),PAUSE_TX("View then RB","View e RB"));
                Entry(PAUSE_TX("Daphne shortcut","Atalho para Dafne"),TEXT("J"),PAUSE_TX("RB + D-pad up","RB + Dir. cima"));
                Entry(PAUSE_TX("Enter the crypt","Entrar na cripta"),TEXT("E"),TEXT("A"));
                Entry(PAUSE_TX("Practice yard","Pátio de treino"),TEXT("B"),TEXT("L3"));
            }
            else
            {
                Entry(PAUSE_TX("Move","Mover"),TEXT("W A S D"),TEXT("LS"));
                Entry(PAUSE_TX("Look","Olhar"),TEXT("Mouse"),TEXT("RS"));
                Entry(PAUSE_TX("City map","Mapa da cidade"),TEXT("M"),TEXT("View"));
                Entry(PAUSE_TX("Run","Correr"),TEXT("Shift"),TEXT("LB"));
                Entry(PAUSE_TX("Use / talk","Usar / conversar"),TEXT("E"),TEXT("A"));
                Entry(PAUSE_TX("Change camera","Mudar câmera"),TEXT("V"),TEXT("R3"));
                Entry(PAUSE_TX("Return home","Voltar para casa"),TEXT("R"),TEXT("—"));
                Entry(PAUSE_TX("Language","Idioma"),TEXT("P"),TEXT("—"));
            }
            return;
        }
        if(Combat)
        {
            Entry(PAUSE_TX("Light attack","Ataque leve"),PAUSE_TX("Z / Left click","Z / Clique esq."),TEXT("RT"));
            Entry(PAUSE_TX("Heavy attack","Ataque forte"),TEXT("C"),TEXT("RB"));
            Entry(PAUSE_TX("Block","Bloquear"),PAUSE_TX("X / Right click","X / Clique dir."),TEXT("LT"));
            Entry(PAUSE_TX("Bash","Empurrão"),TEXT("E"),TEXT("LB"));
            Entry(PAUSE_TX("Dodge","Esquiva"),PAUSE_TX("Space","Espaço"),TEXT("A"));
            Entry(PAUSE_TX("Swap shoulder","Trocar ombro"),TEXT("Q"),TEXT("R3"));
            Entry(PAUSE_TX("Spells","Feitiços"),TEXT("1  /  2  /  3"),TEXT(""),3);
            Entry(PAUSE_TX("Potions","Poções"),TEXT("4  /  5  /  6"),TEXT("X  /  B"),1);
            Entry(PAUSE_TX("Pause","Pausa"),TEXT("Esc"),TEXT("Menu"));
            Entry(PAUSE_TX("Advance dialogue","Avançar diálogo"),TEXT("Enter"),TEXT("A"));
        }
        else
        {
            Entry(PAUSE_TX("Move","Mover"),TEXT("W A S D"),TEXT("LS"));
            Entry(PAUSE_TX("Look","Olhar"),TEXT("Mouse"),TEXT("RS"));
            if(View.Cistern)
            {
                Entry(PAUSE_TX("Back to the stairs","Voltar à escada"),TEXT("R"),TEXT("View"));
                Entry(PAUSE_TX("Exit at the stairs","Sair pela escada"),TEXT("E"),TEXT("A"));
                Entry(PAUSE_TX("Winch / carving","Guincho / pedra"),TEXT("E"),TEXT("A"));
                Entry(PAUSE_TX("Run","Correr"),TEXT("Shift"),TEXT("LB"));
                Entry(PAUSE_TX("Torch","Tocha"),TEXT("T"),TEXT("L3"));
                Entry(PAUSE_TX("Change camera","Mudar câmera"),TEXT("V"),TEXT("R3"));
                Entry(PAUSE_TX("Hold to zoom","Segure para ampliar"),PAUSE_TX("Right click","Clique dir."),TEXT("RB"));
                Entry(PAUSE_TX("City settings","Opções da cidade"),TEXT("O"),TEXT("X"));
                return;
            }
            if(View.Chapter)
            {
                Entry(PAUSE_TX("Local map","Mapa local"),TEXT("M"),TEXT("View"));
                Entry(PAUSE_TX("Map · track quest","Mapa · seguir missão"),TEXT("T"),TEXT("X"));
                Entry(PAUSE_TX("Return to street","Voltar à rua"),TEXT("B"),TEXT("L3"));
                Entry(PAUSE_TX("Sound","Som"),TEXT("Shift + M"),TEXT("—"));
                Entry(PAUSE_TX("Choose a reply","Escolher resposta"),TEXT("1  /  2"),PAUSE_TX("Left / right","Esq. / dir."));
                Entry(PAUSE_TX("Confirm choice","Confirmar escolha"),TEXT("Enter"),TEXT("A"));
            }
            else
            {
                Entry(PAUSE_TX("City map","Mapa da cidade"),TEXT("M"),TEXT("View"));
                Entry(View.FirstHill?PAUSE_TX("Local case","Caso local"):PAUSE_TX("Campaign book","Campanha"),
                      TEXT("Tab"),TEXT("RB + View"));
                Entry(PAUSE_TX("Bakery journal","Diário da padaria"),TEXT("J"),TEXT("RB + L3"));
                Entry(PAUSE_TX("Bronze Yard","Pátio de Bronze"),TEXT("B"),TEXT("L3"));
                Entry(PAUSE_TX("Street · run","Rua · correr"),TEXT("Shift"),TEXT("LB"));
                Entry(PAUSE_TX("Street · talk","Rua · conversar"),TEXT("E"),TEXT("A"));
            }
            if(View.FirstHill&&!View.Chapter)
            {
                Entry(PAUSE_TX("Map · grove","Mapa · bosque"),TEXT("Y"),TEXT("RB"));
                Entry(PAUSE_TX("Map · Hippodrome","Mapa · Hipódromo"),TEXT("G"),TEXT("Y"));
            }
            else
            {
                Entry(PAUSE_TX("Valley · dusk / dawn","Vale · noite / dia"),TEXT("T"),TEXT("Y"));
                Entry(PAUSE_TX("Valley · open gate","Vale · abrir portão"),TEXT("E"),TEXT("A"));
            }
        }
    }

    // Keep the portable tour independent of the campaign controls. Flight
    // uses the keyboard and mouse, so give the key names the whole column.
    void VisitorBindings(bool Flying)
    {
        const float W=L.Narrow?L.Span:(L.Span-44)*.5f;
        const float X=L.X+(Flying&&!L.Narrow?W+44:0);
        const float Y=L.Narrow?(Flying?645:138):164;
        const float Step=L.Narrow?44.f:47.f;
        const float Keys=X+(Flying?.79f:.609f)*W,Pad=X+.88f*W;
        const bool OnPad=View.Pad&&!Flying;
        Label(Flying?PAUSE_TX("Free flight","Voo livre"):PAUSE_TX("On foot","A pé"),X,Y,30,Gold,W*.42f);
        Mid(PAUSE_TX("Keys / mouse","Teclas / mouse"),Keys,Y,21,OnPad?Ash:Gold,W*.30f);
        if(!Flying)Mid(PAUSE_TX("Gamepad","Controle"),Pad,Y,21,OnPad?Gold:Ash,W*.21f);
        Line(X,Y+25,X+W,Y+25,Bronze);
        Rect((OnPad?Pad:Keys)-W*.058f,Y+22,W*.116f,4,Gold);
        int32 Index=0;
        auto Entry=[&](const TCHAR* Action,const TCHAR* Key,const TCHAR* ButtonName=nullptr)
        {
            const float B=Y+49+Step*Index;
            if(Index%2==0)Rect(X-5,B-.5f*Step,W+10,Step,Fade(Silk,.38f));
            Label(Action,X+4,B,23,Ivory,W*(Flying?.58f:.424f));
            Mid(Key,Keys,B,22,OnPad?Mist:Gold,W*(Flying?.39f:.311f));
            if(ButtonName)Mid(ButtonName,Pad,B,22,OnPad?Gold:Mist,W*.219f);
            ++Index;
        };
        if(Flying)
        {
            Entry(PAUSE_TX("Fly / return","Voar / voltar"),TEXT("G"));
            Entry(PAUSE_TX("Move","Mover"),TEXT("W A S D"));
            Entry(PAUSE_TX("Look","Olhar"),TEXT("Mouse"));
            Entry(PAUSE_TX("Rise","Subir"),PAUSE_TX("Space","Espaço"));
            Entry(PAUSE_TX("Descend","Descer"),TEXT("Ctrl"));
            Entry(PAUSE_TX("Fly faster","Acelerar"),TEXT("Shift"));
            Entry(PAUSE_TX("Adjust speed","Ajustar velocidade"),PAUSE_TX("Wheel","Roda"));
            Entry(PAUSE_TX("Land here","Pousar aqui"),TEXT("T"));
            Entry(PAUSE_TX("Change time","Mudar a hora"),TEXT("L"));
            Entry(PAUSE_TX("Flight help","Ajuda de voo"),TEXT("H"));
        }
        else
        {
            Entry(PAUSE_TX("Walk","Andar"),TEXT("W A S D"),TEXT("LS"));
            Entry(PAUSE_TX("Look","Olhar"),TEXT("Mouse"),TEXT("RS"));
            Entry(PAUSE_TX("Run","Correr"),TEXT("Shift"),TEXT("LB"));
            Entry(PAUSE_TX("Interact","Interagir"),TEXT("E"),TEXT("A"));
            Entry(PAUSE_TX("Change camera","Mudar câmera"),TEXT("V"),TEXT("R3"));
            Entry(PAUSE_TX("City map","Mapa da cidade"),TEXT("M"),TEXT("View"));
            Entry(PAUSE_TX("Start free flight","Iniciar voo livre"),TEXT("G"),TEXT("—"));
            Entry(PAUSE_TX("Language","Idioma"),TEXT("P"),TEXT("—"));
            Entry(PAUSE_TX("Street help","Ajuda na rua"),TEXT("H"),TEXT("—"));
            Entry(PAUSE_TX("Pause","Pausa"),TEXT("Esc"),TEXT("Menu"));
        }
    }

    void Guide()
    {
        if(L.Dark)
        {
            Label(PAUSE_TX("Key guide","Guia de comandos"),L.X,77,42,Ivory,L.Span*.52f);
            End(View.Scene,L.X+L.Span,79,22,Mist,L.Span*.44f);
            Rect(L.X,111,L.Span,1,Edge);
        }
        else Mid(PAUSE_TX("Key guide","Guia de comandos"),Centre,83,43,Ivory,L.Span);
        if(!L.Narrow)Line(Centre,144,Centre,666,Edge);
        if(View.MilionWalk)
        {
            VisitorBindings(false);
            VisitorBindings(true);
        }
        else
        {
            Bindings(false);
            Bindings(true);
        }
        Button(0,PAUSE_TX("Back","Voltar"));
    }

    void Footer()
    {
        if(L.Dark&&!L.Guide){IronFooter();return;}
        const bool Pad=View.Pad;
        const bool Slider=L.Page==1&&View.Row<5&&View.Row!=1;
        if(Folio::On()&&L.Page==1)
        {
            const auto State=View.Pending?
                PAUSE_TX("Release to save","Solte para salvar"):View.SaveError?
                PAUSE_TX("Save failed. Changes apply to this session only.","Falha ao salvar. Ajustes válidos só nesta sessão."):
                View.Saved?PAUSE_TX("Settings saved","Ajustes salvos"):
                PAUSE_TX("Changes save automatically","Os ajustes são salvos automaticamente");
            Mid(State,Centre,L.H-114,21,View.Pending?Gold:View.SaveError?Down:View.Saved?Up:Gold,L.Span-12);
        }
        else if(View.SaveError)
        {
            const float Y=L.H-111;
            Cut(L.X,Y-16,L.Span,32,Garnet,Garnet,6);
            Mid(PAUSE_TX("Settings could not be saved. Changes last for this session.",
                        "Não foi possível salvar. Os ajustes valem só nesta sessão."),
                Centre,Y,22,Ivory,L.Span-24);
        }
        else if(Slider&&!Pad)
            Mid(PAUSE_TX("Click or drag along the bar to adjust the value.",
                         "Clique ou arraste na barra para ajustar o valor."),Centre,L.H-119,22,Gold,L.Span-20);
        else Rule(L.X,L.H-102,L.Span,Bronze);
        const float Y=L.H-67;
        if(L.Guide)
        {
            if(View.MilionWalk)
            {
                Mid(PAUSE_TX("On the map    G    Hippodrome     ·     C    Basilica Cistern",
                             "No mapa    G    Hipódromo     ·     C    Cisterna da Basílica"),Centre,Y-6,22,Gold,L.Span-20);
                Mid(PAUSE_TX("R3   ·   Press the right stick","R3   ·   Pressione o analógico direito"),Centre,Y+22,22,Mist,L.Span-20);
                return;
            }
            const bool ShowCistern=View.FirstHill&&!View.Cistern&&!View.Chapter;
            if(ShowCistern)
                Mid(PAUSE_TX("On the map    C / LB    Basilica Cistern entrance",
                             "No mapa    C / LB    Entrada da Cisterna da Basílica"),Centre,Y-6,22,Gold,L.Span-20);
            Mid(PAUSE_TX("L3 / R3   ·   Press the left / right stick",
                         "L3 / R3   ·   Pressione o analógico esquerdo / direito"),Centre,Y+(ShowCistern?22:0),22,Mist,L.Span-20);
            return;
        }
        const float Cell=FMath::Min(247.f,L.Span/3);
        auto Hint=[&](int32 Id,const TCHAR* Key,const TCHAR* Name,int32 Axis=INDEX_NONE)
        {
            const bool Paddles=Pad&&Axis>=0;
            const float KeyW=Paddles?66.f:FMath::Max(36.f,Measure(Key,20)+21);
            const float LabelW=FMath::Min(Measure(Name,22),Cell-KeyW-20);
            const float A=Centre+Id*Cell-(LabelW+KeyW+10)*.5f;
            if(Paddles)
            {
                DPad(*this,Axis,A+16,Y,Gold,27);
                DPad(*this,Axis+2,A+50,Y,Gold,27);
            }
            else
            {
                Plate(A,Y-16,KeyW,32,Bronze,Pool,6);
                Mid(Key,A+KeyW*.5f,Y,20,Gold,KeyW-9);
            }
            Label(Name,A+KeyW+10,Y,22,Mist,LabelW);
        };
        const bool Pair=L.Page>=3||(L.Page==1&&View.Row>=5);
        Hint(-1,PAUSE_TX("Arrows","Setas"),PAUSE_TX("Move","Navegar"),Pair?0:1);
        if(Slider)Hint(0,PAUSE_TX("Left / right","Esq. / dir."),PAUSE_TX("Adjust","Ajustar"),0);
        else Hint(0,Pad?TEXT("A"):TEXT("Enter"),PAUSE_TX("Select","Selecionar"));
        Hint(1,Pad?TEXT("B"):TEXT("Esc"),L.Page==0?PAUSE_TX("Resume","Continuar"):PAUSE_TX("Back","Voltar"));
    }
};
#undef PAUSE_TX
}

FVector2D FRegiaPauseView::ButtonPoint(int32 Width,int32 Height,int32 Index)const
{
    if(Width<=0||Height<=0||Page<0||Page>4)return FVector2D(-1.,-1.);
    const RegiaPauseArt::FLayout L(Width,Height,Page);
    if(Index<0||Index>=L.Rows())return FVector2D(-1.,-1.);
    const auto B=L.Box(Index);
    return FVector2D(L.OX+B.CX()*L.K,L.OY+B.CY()*L.K);
}

int32 FRegiaPauseView::Hit(int32 Width,int32 Height,float X,float Y,float& Fraction)const
{
    Fraction=-1;
    if(Width<=0||Height<=0||Page<0||Page>4)return INDEX_NONE;
    const RegiaPauseArt::FLayout L(Width,Height,Page);
    const float U=(X-L.OX)/L.K,V=(Y-L.OY)/L.K;
    if(Page==1&&RegiaYardUI::Folio::On())
        for(int32 I:{0,3})if(L.Section(I).Has(U,V))return I;
    for(int32 I=0;I<L.Rows();++I)
    {
        if(!L.Box(I).Has(U,V))continue;
        if(Page==0&&I==3&&!CanLeave&&!Opening)return INDEX_NONE;
        if(Page==1&&I<5&&I!=1)
        {
            const auto T=L.Track(I);
            if(U>=T.X-14&&U<=T.X+T.W+14&&V>=T.Y&&V<T.Y+T.H)
                Fraction=L.Fraction(I,U);
        }
        return I;
    }
    return INDEX_NONE;
}

float FRegiaPauseView::FractionForDrag(int32 Width,int32 Height,float X,int32 Index)const
{
    if(Width<=0||Height<=0||Page!=1||Index<0||Index==1||Index>4)return -1;
    const RegiaPauseArt::FLayout L(Width,Height,Page);
    return L.Fraction(Index,(X-L.OX)/L.K);
}

void FRegiaPauseView::Draw(AHUD& Hud,UCanvas& Canvas)const
{
    if(Canvas.SizeX<=0||Canvas.SizeY<=0||!GEngine||!GEngine->GetMediumFont()||!GWhiteTexture||Page<0||Page>4)return;
    const RegiaPauseArt::FLayout L(Canvas.SizeX,Canvas.SizeY,Page);
    RegiaPauseArt::FMenu Menu(Hud,Canvas,*this,L);
    Menu.Frame();
    if(Page==0)Menu.Home();
    else if(Page==1)Menu.Settings();
    else if(Page==2)Menu.Guide();
    else Menu.Confirm();
    Menu.Footer();
    Menu.Flush();
}

// Runs in the native controls check without needing a renderer. Use the same
// view across resizes, keeping no pixel coordinates from a previous frame.
bool FRegiaPauseView::VerifyTargets(FString& Notes)
{
    FRegiaPauseView Probe;
    int32 Checks=0,Misses=0;
    const FIntPoint Sizes[]={{640,360},{800,600},{960,1080},{1024,768},{1070,900},{1071,900},
        {1170,900},{1280,720},{1366,768},{1440,900},{1920,1080},{2560,1080},{3840,2160}};
    for(const auto Size:Sizes)for(int32 PageId=0;PageId<5;++PageId)
    {
        const int32 W=Size.X,H=Size.Y;
        Probe.Page=PageId;
        const RegiaPauseArt::FLayout L(W,H,PageId);
        auto Expect=[&](bool OK)
        {
            ++Checks;
            if(!OK&&++Misses<=3)
                Notes+=FString::Printf(TEXT("pause control %d missed at %dx%d page %d\n"),Checks,W,H,PageId);
        };
        auto Sample=[&](const RegiaPauseArt::FBox& B,int32 Expected)
        {
            for(const float S:{.02f,.5f,.98f})for(const float T:{.02f,.5f,.98f})
            {
                const float X=L.OX+L.K*(B.X+S*B.W),Y=L.OY+L.K*(B.Y+T*B.H);
                float Part=0.f;
                Expect(X>=0&&X<W&&Y>=0&&Y<H&&Probe.Hit(W,H,X,Y,Part)==Expected);
                if(PageId!=1||Expected==1||Expected>=5)Expect(Part<0.f);
            }
        };
        Probe.CanLeave=true;
        for(int32 I=0;I<L.Rows();++I)Sample(L.Box(I),I);
        if(PageId==0)
        {
            Probe.CanLeave=false;
            Sample(L.Box(3),INDEX_NONE);
            if(L.Dark)
            {
                Probe.Opening=true;
                Sample(L.Box(3),3);
                Probe.Opening=false;
            }
        }
        float Fraction=0.f;
        Expect(Probe.Hit(W,H,-2,-2,Fraction)==INDEX_NONE&&Probe.Hit(W,H,W+1,H+1,Fraction)==INDEX_NONE);
        if(PageId!=1)continue;
        if(RegiaYardUI::Folio::On())for(const int32 I:{0,3})Sample(L.Section(I),I);
        for(const int32 I:{0,2,3,4})
        {
            const auto Track=L.Track(I);
            for(int32 J=0;J<=55;++J)
            {
                const float X=L.OX+L.K*(Track.X+Track.W*J/55.f),Y=L.OY+L.K*Track.CY();
                Expect(Probe.Hit(W,H,X,Y,Fraction)==I&&FMath::RoundToInt(Fraction*55)==J);
                Expect(FMath::RoundToInt(Probe.FractionForDrag(W,H,X,I)*55)==J);
            }
            Expect(Probe.FractionForDrag(W,H,-1,I)==0&&Probe.FractionForDrag(W,H,W+1,I)==1);
        }
        Expect(Probe.FractionForDrag(W,H,W*.5f,1)<0.f);
    }
    Notes+=FString::Printf(TEXT("%s pause targets %d checks, %d missed\n"),Misses?TEXT("FAILED"):TEXT("PASS"),Checks,Misses);
    return Misses==0;
}
