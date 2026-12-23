#include "YardModelsUI.h"
#include "YardModelsView.h"
#include "YardMenuPaint.h"

namespace RegiaModelUI
{
using namespace RegiaYardUI;
struct FBar : FPaint
{
    using EPanel=FYardModels::EPanel;
    const FYardModels& D;
    const FLayout& Board;
    const bool PT,Pad;
    const FTint Bone=Pigment(0xf4ebd9),Pale=Pigment(0xc3bbb0),Metal=Pigment(0xc5a77b);
    const FTint Base=Pigment(0x0e0f11),Lift=Pigment(0x25262a),Hover=Pigment(0x383638);
    const FTint Red=Pigment(0x852b2a),Bright=Pigment(0xef8263),Thread=Pigment(0x665e55);

    FBar(AHUD& Owner,UCanvas& Canvas,const FYardModels& Desk,const FLayout& Layout,const FYard& Live):
        FPaint(Owner,Canvas,Layout.Unit,0.f,0.f),D(Desk),Board(Layout),PT(Live.Portuguese),Pad(Live.UsingPad)
    {
        UseGuideType();
        FineLines=true;
    }

    const TCHAR* T(const TCHAR* EN,const TCHAR* Local)const{return PT?Local:EN;}
    bool Hot(int32 Id)const{return D.Hover==Id&&!Pad;}

    void Button(int32 Id,const FString& Title,const FString& Key={},bool Main=false)
    {
        const auto& B=Board.Box(Id);
        const auto Colour=Hot(Id)?(Main?Pigment(0xa6372f):Hover):Main?Red:Lift;
        Rect(B.X,B.Y,B.W,B.H,Colour);
        Rect(B.X,B.Y,B.W,1.f,Hot(Id)?Bone:Main?Bright:Thread);
        const float Cap=Key.IsEmpty()?0.f:FMath::Min(B.W*.42f,Measure(Key,16)+12);
        if(Cap>0)
        {
            const float A=B.X+8;
            Rect(A,B.Centre()-12,Cap,24,Fade(Base,.5f));
            Mid(Key,A+.5f*Cap,B.Centre(),16,Main?Bone:Metal,Cap-6);
        }
        Mid(Title,B.Mid()+.5f*Cap,B.Centre(),20,Bone,B.W-Cap-(Cap>0?24:10));
    }

    void Arrow(int32 Id,int32 Sign,bool Vertical=false,bool Step=false)
    {
        const auto& B=Board.Box(Id);
        Rect(B.X,B.Y,B.W,B.H,Hot(Id)?Hover:Fade(Lift,.76f));
        const float X=B.Mid(),Y=B.Centre();
        const auto Colour=Hot(Id)?Bone:Metal;
        if(Vertical)
        {
            Line(X-7,Y-3*Sign,X,Y+4*Sign,Colour,2);
            Line(X+7,Y-3*Sign,X,Y+4*Sign,Colour,2);
        }
        else if(Step)
        {
            Tri({X-6*Sign,Y-7},{X-6*Sign,Y+7},{X+4*Sign,Y},Colour);
            Rect(X+6*Sign-1,Y-7,2,14,Colour);
        }
        else
        {
            Line(X-3*Sign,Y-7,X+4*Sign,Y,Colour,2);
            Line(X-3*Sign,Y+7,X+4*Sign,Y,Colour,2);
        }
    }

    void Close(int32 Id)
    {
        const auto& B=Board.Box(Id);
        Rect(B.X,B.Y,B.W,B.H,Hot(Id)?Red:Lift);
        Line(B.Mid()-6,B.Centre()-6,B.Mid()+6,B.Centre()+6,Bone,2);
        Line(B.Mid()-6,B.Centre()+6,B.Mid()+6,B.Centre()-6,Bone,2);
    }

    void TopLine()
    {
        Gradient(0,0,Board.W,103,Base,Fade(Base,.56f));
        Gradient(0,103,Board.W,42,Fade(Base,.56f),Fade(Base,0));
        const auto& A=Board.Box(Actors);
        Arrow(PrevActor,-1);Arrow(NextActor,1);
        if(Hot(Actors))Rect(A.X,A.Y,A.W,A.H,Hover);
        const auto Index=FString::Printf(TEXT("%02d  /  %02d"),D.Subject+1,D.Subjects.Num());
        Label(D.Group(PT),A.X+10,29,16,Metal,A.W-92);
        End(Index,A.X+A.W-10,29,16,Pale,72);
        Label(D.Actor().Name(PT),A.X+10,57,31,Bone,A.W-20);
        if(D.Person())
        {
            const auto& B=Board.Box(Weapons);
            if(Hot(Weapons))Rect(B.X,B.Y,B.W,B.H,Hover);
            Rect(B.X,B.Y+4,1,B.H-8,Thread);
            Label(T(TEXT("WEAPON"),TEXT("ARMA")),B.X+14,29,16,Metal,B.W-99);
            End(Pad?TEXT("LS"):TEXT("Q  /  E"),B.X+B.W-10,29,16,Pale,76);
            Label(D.Weapons[D.Weapon].Name(PT),B.X+14,56,24,Bone,B.W-25);
        }
        Button(Objects,T(TEXT("Gear"),TEXT("Itens")),Pad?TEXT("View"):TEXT("F8"));
        Button(Help,Pad?TEXT("Menu"):TEXT("F1"));
        Button(Language,PT?TEXT("EN"):TEXT("PT"));
        Close(Leave);
        if(D.PoseError>0)
        {
            Rect(Board.W*.5f-225,98,450,41,Base);
            Mid(T(TEXT("Pose unavailable. Showing the default take."),TEXT("Pose indisponível. Usando a pose inicial.")),
                Board.W*.5f,118,20,Bright,434);
        }
        if(!D.Ready)
        {
            Rect(Board.W*.5f-189,Board.H*.49f-24,378,48,Base);
            Mid(T(TEXT("Waiting for the rig"),TEXT("Aguardando o modelo")),Board.W*.5f,Board.H*.49f,23,Bone,350);
        }
    }

    void Strip()
    {
        const auto& B=Board.Box(Timeline);
        const float Y=B.Centre();
        const auto Project=[&](int32 At){return B.X+B.W*At/FMath::Max(1,D.Last());};
        if(Hot(Timeline)||D.Drag==Timeline)Rect(B.X,B.Y,B.W,B.H,Lift);
        for(int32 I=0;I<=D.Last();I+=12)
        {
            const bool Mark=I%60==0;
            Rect(Project(I),Y-5,1.f,Mark?10.f:6.f,Mark?Metal:Thread);
        }
        Rect(B.X,Y-1,B.W,3,Thread);
        const float At=Project(D.Frame);
        Rect(B.X,Y-1,At-B.X,3,Bright);
        for(int32 Hit:D.Contacts)
        {
            const float X=Project(Hit);
            Tri({X-4.,Y-11.},{X+4.,Y-11.},{X,Y-5.},Metal);
            Rect(X-1,Y-5,2,11,Metal);
        }
        Rect(At-2,Y-9,4,18,Bone);
    }

    void Controls()
    {
        const float Y=Board.Footer;
        Gradient(0,Y-25,Board.W,25,Fade(Base,0),Fade(Base,.97f));
        Rect(0,Y,Board.W,Board.H-Y,Fade(Base,.97f));
        const auto& C=Board.Box(Motions);
        Arrow(PrevClip,-1,true);Arrow(NextClip,1,true);
        if(Hot(Motions))Rect(C.X,C.Y,C.W,C.H,Hover);
        Mid(D.Clips[D.Clip].Name(PT),C.Mid(),C.Centre(),24,Bone,C.W-13);
        const float A=Board.L+359;
        const FString Step=FString::Printf(TEXT("%02d  /  %02d"),D.Clip+1,D.Clips.Num());
        Label(Step,A,Y+19,17,Pale,101);
        Label(D.Beat(PT),A,Y+40,18,Metal,126);
        const float Clock=Board.R-136;
        const auto Address=D.Code();
        int32 Split=0;
        if(Board.Span<1110&&Address.FindChar(':',Split))
        {
            End(Address.Left(Split),Clock-21,Y+19,18,Bone,Clock-A-157);
            End(Address.Mid(Split),Clock-21,Y+40,17,Metal,Clock-A-157);
        }
        else End(Address,Clock-21,Y+30,19,Bone,Clock-A-157);
        Rect(Clock-7,Y+10,1,40,Thread);
        End(FString::Printf(TEXT("%03d  /  %03d"),D.Frame,D.Last()),Board.R,Y+18,22,Bone,132);
        End(FString::Printf(TEXT("%.3f s   ·   120 Hz"),float(D.Frame)/FYardModels::Hz),Board.R,Y+41,16,Pale,130);
        Strip();
        Button(Play,D.Playing?T(TEXT("Pause"),TEXT("Pausar")):T(TEXT("Play"),TEXT("Reproduzir")),
            Pad?TEXT("A"):T(TEXT("Space"),TEXT("Espaço")),true);
        Arrow(Previous,-1,false,true);Arrow(Next,1,false,true);
        Button(Replay,T(TEXT("Replay"),TEXT("Repetir")),Pad?TEXT("X"):TEXT("Home"));
        FString RateText=D.Speed==0?TEXT("0.125x"):D.Speed==1?TEXT("0.25x"):D.Speed==2?TEXT("0.5x"):TEXT("1x");
        if(PT)RateText.ReplaceInline(TEXT("."),TEXT(","));
        Button(Speed,RateText,Pad?TEXT("Y"):TEXT("V"));
        const auto View=D.Focus==1?(D.Person()?T(TEXT("Grip"),TEXT("Empunhadura")):T(TEXT("Detail"),TEXT("Detalhe"))):
            D.Focus==2?T(TEXT("Head"),TEXT("Cabeça")):D.Focus==3?T(TEXT("Off hand"),TEXT("Outra mão")):
            D.Focus==RegiaModelView::BothHands?T(TEXT("Both hands"),TEXT("Duas mãos")):
            T(TEXT("Full view"),TEXT("Corpo inteiro"));
        Button(Detail,View,Pad?TEXT("RS"):TEXT("F"));
        Button(Reset,T(TEXT("Reset view"),TEXT("Enquadrar")),Pad?TEXT(""):TEXT("R"));
        const int32 Named=RegiaModelView::Current(D);
        Button(Angle,Named==INDEX_NONE?T(TEXT("Angle"),TEXT("Ângulo")):
            T(RegiaModelView::Angles[Named].EN,RegiaModelView::Angles[Named].PT),Pad?TEXT("LS"):TEXT("C"));
        const auto HelpLine=Pad?
            T(TEXT("D-pad   Fighter / motion      ·      LB  RB   Step      ·      RS   Orbit      ·      LT  RT   Zoom      ·      Menu   Help"),
              TEXT("Direcional   Modelo / ação      ·      LB  RB   Quadro      ·      RS   Girar      ·      LT  RT   Zoom      ·      Menu   Ajuda")):
            T(TEXT("Tab   Cast      ·      M   Motions      ·      ,   .   Step      ·      Drag   Orbit      ·      Wheel   Zoom      ·      F1   Controls"),
              TEXT("Tab   Modelos      ·      M   Ações      ·      ,   .   Quadro      ·      Arraste   Girar      ·      Roda   Zoom      ·      F1   Controles"));
        Mid(HelpLine,Board.W*.5f,Board.H-16,16.5f,Pale,Board.Span);
    }

    void KeyGuide()
    {
        struct FHint{const TCHAR* PC;const TCHAR* PadKey;const TCHAR* EN;const TCHAR* Local;};
        static const FHint Rows[]={
            {TEXT("Left / Right   ·   Tab"),TEXT("D-pad L / R"),TEXT("Select model"),TEXT("Escolher modelo")},
            {TEXT("Up / Down   ·   M"),TEXT("D-pad U / D"),TEXT("Select motion"),TEXT("Escolher ação")},
            {TEXT("Q / E   ·   1"),TEXT("LS  + / -"),TEXT("Try a weapon"),TEXT("Testar uma arma")},
            {TEXT("Space"),TEXT("A"),TEXT("Pause or resume"),TEXT("Pausar ou continuar")},
            {TEXT(",   /   ."),TEXT("LB / RB"),TEXT("Step one frame"),TEXT("Avançar ou voltar um quadro")},
            {TEXT("Home   /   V"),TEXT("X / Y"),TEXT("Replay  /  Speed"),TEXT("Repetir  /  Velocidade")},
            {TEXT("W A S D"),TEXT("RS"),TEXT("Orbit and tilt"),TEXT("Girar e inclinar")},
            {TEXT("[   /   ]"),TEXT("LT / RT"),TEXT("Zoom"),TEXT("Zoom")},
            {TEXT("F   /   C"),TEXT("RS  /  LS  < >"),TEXT("Focus  /  Fixed angle"),TEXT("Foco  /  Ângulo fixo")},
            {TEXT("F8"),TEXT("View"),TEXT("Equipment gallery"),TEXT("Galeria de itens")},
            {TEXT("P   /   Esc"),TEXT("LS / B"),TEXT("Language  /  Back"),TEXT("Idioma  /  Voltar")}
        };
        const auto& S=Board.Sheet;
        for(int32 I=0;I<UE_ARRAY_COUNT(Rows);++I)
        {
            const auto& L=Rows[I];
            const float Y=S.Y+91+I*37;
            Label(Pad?L.PadKey:L.PC,S.X+34,Y,20,Metal,224);
            Label(T(L.EN,L.Local),S.X+281,Y,21,Bone,S.W-309);
        }
        Mid(T(TEXT("Drag the playhead to scrub. Triangles mark contact or release."),
              TEXT("Arraste o marcador. Os triângulos indicam contato ou lançamento.")),
            S.Mid(),S.Y+520,19,Pale,S.W-42);
    }

    void Dialog()
    {
        const auto& S=Board.Sheet;
        Rect(0,0,Board.W,Board.H,Fade(Base,.66f));
        Rect(S.X,S.Y,S.W,S.H,Base);
        Rect(S.X,S.Y,S.W,2,Thread);
        Rect(S.X+22,S.Y+66,S.W-44,1,Thread);
        const auto Title=D.Panel==EPanel::Help?T(TEXT("Controls"),TEXT("Controles")):
            D.Panel==EPanel::Actors?T(TEXT("Cast"),TEXT("Modelos")):
            D.Panel==EPanel::Motions?T(TEXT("Motions"),TEXT("Ações")):
            D.Panel==EPanel::Weapons?T(TEXT("Weapons"),TEXT("Armas")):
            T(TEXT("Leave the gallery?"),TEXT("Sair da galeria?"));
        Label(Title,S.X+25,S.Y+35,32,Bone,S.W-101);
        Close(Dismiss);
        if(D.Panel==EPanel::Help){KeyGuide();return;}
        if(D.Panel==EPanel::Quit)
        {
            Mid(T(TEXT("Your game is unchanged."),TEXT("Seu jogo permanece intacto.")),S.Mid(),S.Y+96,21,Pale,S.W-50);
            Button(Cancel,T(TEXT("Stay"),TEXT("Ficar")),FString(),D.Row==0);
            Button(Confirm,T(TEXT("Exit"),TEXT("Sair")),FString(),D.Row!=0);
            return;
        }
        for(int32 I=0;I<Board.Rows;++I)
        {
            const int32 Id=FirstRow+I;
            const auto& B=Board.Box(Id);
            const int32 At=Board.First+I;
            const auto Entry=D.Entry(At);
            const bool Selected=D.Row==At;
            Rect(B.X,B.Y,B.W,B.H,Hot(Id)?Hover:Selected?Lift:Fade(Lift,.36f));
            if(Selected)Rect(B.X,B.Y,4,B.H,Bright);
            Label(Entry.Name(PT),B.X+16,B.Centre(),22,Selected?Bone:Pale,B.W*.59f-21);
            End(Entry.Id.ToString().ToLower(),B.X+B.W-13,B.Centre(),17,Selected?Bone:Metal,B.W*.41f-12);
        }
        if(D.Count()>8){Arrow(PrevPage,-1);Arrow(NextPage,1);}
        Mid(FString::Printf(TEXT("%02d    /    %02d"),D.Row+1,D.Count()),S.Mid(),S.Y+536,19,Metal,210);
    }
};
}

void FYardModels::Draw(AHUD& HUD,UCanvas& Canvas,const FYard& Live)const
{
    if(!GEngine||!GEngine->GetMediumFont()||!GWhiteTexture||Canvas.SizeX<2||Canvas.SizeY<2)return;
    const RegiaModelUI::FLayout Board(Canvas.SizeX,Canvas.SizeY,*this);
    RegiaModelUI::FBar Bar(HUD,Canvas,*this,Board,Live);
    if(Panel==EPanel::None){Bar.TopLine();Bar.Controls();}
    else Bar.Dialog();
    Bar.Flush();
}
