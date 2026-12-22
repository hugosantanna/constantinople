#include "PauseMenu.h"
#include "InterfaceStyle.h"
#include "YardMenuArt.h"

namespace RegiaPauseArt
{
using namespace RegiaYardUI;

struct FBox
{
    float X,Y,W,H;
    float CX()const{return X+.5f*W;}
    float CY()const{return Y+.5f*H;}
    bool Has(float U,float V)const{return U>=X&&U<X+W&&V>=Y&&V<Y+H;}
};

// Rebuild from the current viewport on both paths. No last-frame hit map,
// even when the first input after resizing is a click or a drag.
struct FLayout
{
    const int32 Page;
    const bool Narrow,Guide,Spread;
    const float W,H,K,OX,OY,X,Span;

    FLayout(int32 Width,int32 Height,int32 Screen):
        Page(Screen),Narrow(Width<Height*1.19f),Guide(Page==2),Spread(Page==0||Page>=3),
        W(Narrow?760.f:Guide?1350.f:1224.f),
        H(Narrow?(Guide?1340.f:1060.f):(Guide?886.f:832.f)),
        K(FMath::Min(Width/W,Height/H)),OX((Width-W*K)*.5f),OY((Height-H*K)*.5f),
        X(Narrow?62.f:Spread?554.f:76.f),Span(W-X-(Narrow?62.f:76.f)){}

    int32 Rows()const{return Page==0?5:Page==1?7:Guide?1:2;}
    FBox Box(int32 I)const
    {
        if(Page==0)return {X,(Narrow?329.f:249.f)+I*(Narrow?99.f:81.f)+(I>=3?12:0),
                           Span,Narrow?85.f:68.f};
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

    void Frame()
    {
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
        const float Y=L.Narrow?209:111;
        Mid(PAUSE_TX("Paused","Pausa"),Centre,Y,59,Ivory,L.Span);
        Mid(View.Scene,Centre,Y+60,27,Gold,L.Span-25);
        FlowerRule(L.X+34,Y+101,L.Span-68);
        Button(0,PAUSE_TX("Resume","Continuar"));
        Button(1,PAUSE_TX("Controls & settings","Controles e ajustes"));
        Button(2,PAUSE_TX("Key guide","Guia de comandos"));
        Button(3,View.Palace?PAUSE_TX("Return to workshop","Voltar à oficina"):
            View.Expedition?PAUSE_TX("Return home","Voltar para casa"):PAUSE_TX("Return to the street","Voltar à rua"));
        Button(4,PAUSE_TX("Quit game","Sair do jogo"));
    }

    void Confirm()
    {
        const bool Quit=L.Page==3;
        const float Y=L.Narrow?376:239;
        Disk(Centre,Y-97,38,Garnet,Deep,32);
        Arc(Centre,Y-97,37,0,360,Bronze,1.5f,38);
        Icon(Quit?4:3,Centre,Y-97,Light);
        Mid(Quit?PAUSE_TX("Quit the game?","Sair do jogo?"):
            View.Palace?PAUSE_TX("Return to workshop?","Voltar à oficina?"):View.Expedition?
            PAUSE_TX("Return home?","Voltar para casa?"):PAUSE_TX("Return to the street?","Voltar à rua?"),
            Centre,Y,47,Ivory,L.Span);
        Mid(View.Scene,Centre,Y+57,25,Gold,L.Span-20);
        FlowerRule(L.X+33,Y+97,L.Span-66);
        const FString Note=View.Expedition?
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
        Paragraph(Note,Centre,Y+151,L.Span-48,27,Mist,3,true);
        Button(0,PAUSE_TX("Cancel","Cancelar"));
        Button(1,Quit?PAUSE_TX("Quit game","Sair do jogo"):
            View.Palace?PAUSE_TX("To workshop","À oficina"):View.Expedition?
            PAUSE_TX("Return home","Voltar para casa"):PAUSE_TX("Leave","Voltar à rua"),true);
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
        const float Y=L.Narrow?(Combat?645:138):164;
        const float Step=L.Narrow?44.f:47.f;
        const float Keys=X+.609f*W,Pad=X+.88f*W;
        Label(Combat?PAUSE_TX("Combat","Combate"):PAUSE_TX("Exploration","Exploração"),X,Y,30,Gold,W*.411f);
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
        Mid(PAUSE_TX("Key guide","Guia de comandos"),Centre,83,43,Ivory,L.Span);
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
        const bool Pad=View.Pad;
        const bool Slider=L.Page==1&&View.Row<5&&View.Row!=1;
        if(View.SaveError)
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

int32 FRegiaPauseView::Hit(int32 Width,int32 Height,float X,float Y,float& Fraction)const
{
    Fraction=-1;
    if(Width<=0||Height<=0||Page<0||Page>4)return INDEX_NONE;
    const RegiaPauseArt::FLayout L(Width,Height,Page);
    const float U=(X-L.OX)/L.K,V=(Y-L.OY)/L.K;
    for(int32 I=0;I<L.Rows();++I)
    {
        if(!L.Box(I).Has(U,V))continue;
        if(Page==0&&I==3&&!CanLeave)return INDEX_NONE;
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
