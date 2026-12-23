// The survey and projection stay in their original sheet coordinates. Portrait
// windows place the index beneath the chart, preserving a usable scale for both.
// Draw and pointer actions share this transform, including on the first resize.
namespace RegiaGuide::FieldMap
{
using namespace RegiaYardUI;

enum EAction : int32 { Grove=PlaceCount,Landmark,Cistern,Close,Language };
struct FBox
{
    float X,Y,W,H;
    float MidY()const{return Y+.5f*H;}
    bool Has(float U,float V)const{return U>=X&&V>=Y&&U<X+W&&V<Y+H;}
};
struct FPlan
{
    const bool Below,Hill,Home,Dark;
    const float K,X,Y;
    FPlan(float Width,float Height,bool First,bool Resident):
        Below(Width<Height*1.30f),Hill(First),Home(Resident),Dark(Folio::Iron()),
        K(FMath::Min(Width/(Below?1410.f:2048.f),Height/(Below?1660.f:1152.f))),
        X(.5f*Width-(Below?1349.f:Dark?1674.f:1024.f)*K),Y(.5f*(Height-(Below?1660.f:1152.f)*K)){}
    // The map texture starts at x=650 in survey coordinates. Shift its
    // origin with all pins, actions and the player to put the index at right.
    float IndexX()const{return Below?650.f:Dark?2048.f:0.f;}
    FBox Row(int32 I)const
    {
        if(Below)return {673.f+(I/4)*455.f,1263.f+54*(I%4),445,53};
        if(Dark)return {IndexX()+38,259.f+54*I,574,54};
        return {50,304.f+49*I,552,49};
    }
    FBox Footer(bool Lang)const
    {
        if(Below)return {Lang?1740.f:1468.f,1572,260,64};
        if(Dark)return {IndexX()+(Lang?335.f:38.f),1060,277,62};
        return {Lang?329.f:50.f,1034,273,60};
    }
    FBox Visit(int32 I)const
    {
        if(!Hill)return I?FBox{1496,666,480,198}:FBox{1572,463,404,178};
        const auto& A=HillButtons[I];
        return {A[0],A[1],A[2],A[3]};
    }
    FPoint Special(int32 I)const
    {
        if(!Hill)return FPoint(1452,543);
        const auto& A=HillVisits[Home&&I==0?3:I];
        return FPoint(A[0],A[1]);
    }
    float Radius()const{return Hill?27.f:32.f;}
    int32 Pick(float PX,float PY)const
    {
        if(K<=0)return INDEX_NONE;
        const float U=(PX-X)/K,V=(PY-Y)/K;
        const auto Spot=FPoint(U,V);
        if(Footer(false).Has(U,V))return Close;
        if(Footer(true).Has(U,V))return Language;
        for(int32 I=0;I<(Hill?3:2);++I)
            if(Visit(I).Has(U,V)||((Hill||I==0)&&(Spot-Special(I)).SizeSquared()<
                FMath::Square(Hill?27.f:24.f)))return Grove+I;
        for(int32 I=0;I<PlaceCount;++I)
            if(Row(I).Has(U,V)||(Spot-QuestMap::PinAt(I,Hill)).SizeSquared()<FMath::Square(Radius()))return I;
        return INDEX_NONE;
    }
    FBox Date()const
    {
        if(!Below&&Dark)return {IndexX()+39,148,260,49};
        return Below?FBox{1428,1170,258,68}:FBox{66,218,244,39};
    }
};

#include "FolioStops.inl"
#define PLAN_TX(En,Pt) (PT?TEXT(Pt):TEXT(En))
static FString Key(int32 I){return I==10?FString(TEXT("B")):FString::FromInt((I+1)%10);}
static void Index(FPaint& P,const FPlan& Plan,const ADistrictMode& M,const FStoryGoal& Goal,int32 Hot)
{
    const bool PT=M.bPortuguese,Hill=Plan.Hill,Below=Plan.Below;
    const bool Tracked=QuestMap::HasStop(Goal);
    const float Left=Plan.IndexX(),Top=Below?1152.f:0.f,W=Below?1398.f:650.f;
    const float H=Below?508.f:1152.f;
    const float Strip=Below?96.f:205.f;
    const float L=Left+(Plan.Dark?39.f:53.f);
    // A 1024 x 768 window draws the full survey at exactly half scale.
    // Keep the smaller captions at least 12 physical pixels there.
    const float Caption=Plan.Dark&&Plan.K<.56f?27.f:24.f;
    const FString Name=Hill?PLAN_TX("First Hill","Primeira Colina"):PLAN_TX("Hagia Sophia","Bairro de Santa Sofia");
    if(Plan.Dark)
    {
        // Retain the field survey, including the actual colours of all paths.
        P.FineLines=true;
        P.Gradient(650,0,1398,96,Fade(Ink,.27f),Fade(Ink,0));
        Folio::Stone(P,Left,Top,W,H);
        if(Below)P.Rect(Left,Top,W,1,Edge);
        else P.Rect(Left,Top,1,H,Edge);
        P.Label(PLAN_TX("CONSTANTINOPLE   /   1150","CONSTANTINOPLA   /   1150"),
            L,Top+(Below?26:44),Caption,Mist,476);
        P.Label(Name,L,Top+(Below?66:99),Below?43.f:54.f,Ivory,Hill?(Below?496.f:407.f):560.f);
        P.Rect(Left+32,Top+(Below?99:208),W-64,1,Edge);
        if(!Hill&&!Below)
            P.Label(PLAN_TX("Visit a landmark or follow a walking route","Visite um lugar ou explore os trajetos a pé"),
                L,170,24,Mist,W-72);
    }
    else
    {
        Folio::Book(P,Left,Top,W,H);
        Folio::Print(P,Folio::EPlate::Marmara,Left+8,Top+8,W-16,Strip-8,.5f,.5f);
        P.Gradient(Left+8,Top+8,W-16,Strip-8,Fade(Folio::Indigo,.99f),Fade(Folio::Indigo,Below?.86f:.4f),true);
        Folio::Bookmark(P,L-13,Top-2,53,Below?87:128,Folio::Wax);
        Folio::Seal(P,L+13.5f,Top+(Below?42:68),31);
        P.Label(PLAN_TX("CONSTANTINOPLE    /    1150","CONSTANTINOPLA    /    1150"),L+65,Top+(Below?27:67),22,Gold,458);
        P.Label(Name,Below?L+65:L-4,Top+(Below?65:153),Below?42:60,Ivory,Below?378:388);
    }
    if(Hill)
    {
        FString Area(SurveyArea);
        if(PT)Area.ReplaceInline(TEXT("."),TEXT(","));
        P.End(Area,Below?1387.f:Plan.Dark?Left+608:586.f,Top+(Below?57:Plan.Dark?102:156),27,Light,152);
        const auto Date=Plan.Date();
        P.Label(M.Celestial.WorkToday(PT),Date.X+Date.W+10,Date.MidY(),25,Light,Below?318:265);
    }
    if(!Plan.Dark)Folio::Leaf(P,Left+21,Top+(Below?103:263),W-43,Below?231:592);
    if(!Below)P.Label(PLAN_TX("PLACES TO VISIT","LUGARES PARA VISITAR"),L,Plan.Dark?235:284,Plan.Dark?Caption:21.f,Folio::Rubric,525);
    for(int32 I=0;I<PlaceCount;++I)
    {
        const auto B=Plan.Row(I);
        const bool Marked=Tracked&&I==Goal.Stop,Selected=M.MapIndex==I;
        const FTint C=Folio::Row(P,B.X,B.Y,B.W,B.H,Selected,Hot==I,true);
        const float X=B.X+36,Y=B.MidY();
        const float R=Selected?17.f:16.f;
        if(Plan.Dark)
        {
            P.Mid(Key(I),X,Y,Caption,Selected?Light:Gold,31);
            P.Rect(X+23,Y-13,1,26,Edge);
        }
        else
        {
            P.Disk(X,Y,R,Selected?Folio::Wax:Folio::Indigo,Selected?Folio::Rubric:Folio::Indigo,25);
            P.Mid(Key(I),X,Y,23,Ivory,28);
        }
        P.Label(Names[I][PT?1:0],X+31,Y,Below?26:30,C,B.W-76-(Marked?47:0));
        if(Marked)StoryHUD::Seal(P,Goal,B.X+B.W-23,Y,38);
    }
    if(Below)
    {
        // The twelfth cell is spare. Keep it purely descriptive.
        P.Mid(PLAN_TX("Select a place to visit","Escolha um lugar para visitar"),
            1806,1451,Plan.Dark?Caption:23.f,Folio::Sepia,390);
    }
    else if(!Hill&&!Plan.Dark)Folio::Band(P,46,235,556,Folio::Foil,1.18f);
    constexpr uint32 Routes[][4]={{0xbd5742,0x5ba499,0x88a7de,0xdea168},{0x84c9d3,0xf6d8a2,0xe5b16a,EasternWalk}};
    const TCHAR* Descriptions[][4]={
        {PLAN_TX("By the shops","Pelas lojas"),PLAN_TX("By the artisans’ lane","Pela rua dos artesãos"),
         PLAN_TX("To the Mangana landing","Até o cais de Mangana"),PLAN_TX("To the Great Palace","Até o Grande Palácio")},
        {PLAN_TX("Road to the upper market","Caminho do mercado alto"),PLAN_TX("Craft streets and burial grove","Oficinas e bosque"),
         PLAN_TX("Market to the Hippodrome","Do mercado ao hipódromo"),PLAN_TX("Palace, gardens and harbour","Palácio, jardins e porto")}};
    for(int32 I=0;I<4;++I)
    {
        const float U=Below?697.f+(I/2)*665.f:Plan.Dark?L+6:68.f;
        const float V=Below?1509.f+(I%2)*34.f:Plan.Dark?885.f+I*31:878.f+I*30;
        const auto C=Pigment(Routes[int32(Hill)][I]);
        if(Hill)P.Rect(U,V-2,39,4,C);
        else for(int32 N=0;N<4;++N)P.Disk(U+N*12,V,4,C,C,9);
        P.Label(Descriptions[int32(Hill)][I],U+55,V,25,Mist,Below?593:458);
    }
    const auto Help=PLAN_TX("Up / Down    Select      Enter / A    Visit","Cima / Baixo    Escolher      Enter / A    Visitar");
    P.Label(Help,L,Below?1602:Plan.Dark?1023:1006,Caption,Ivory,Below?739:535);
    for(bool Lang:{false,true})
    {
        const auto B=Plan.Footer(Lang);
        const auto Dye=Folio::Button(P,B.X,B.Y,B.W,B.H,Hot==(Lang?Language:Close));
        const auto Back=Plan.Dark?PLAN_TX("M / View   Close","M / View   Fechar"):
            PLAN_TX("M    Close map","M    Fechar mapa");
        P.Mid(Lang?PLAN_TX("P    Português","P    English"):Back,B.X+B.W*.5f,B.MidY(),Caption,Dye,B.W-24);
    }
}

static void Markers(FPaint& P,const FPlan& Plan,const ADistrictMode& M,int32 Hot)
{
    const bool PT=M.bPortuguese;
    const auto Pin=[&](const FPoint& Where,const FString& Text,float R,bool Primary,bool Active)
    {
        const float X=Where.X,Y=Where.Y;
        if(Plan.Dark)
        {
            const auto Fill=Active?Folio::Wax:Ink;
            const auto EdgeTint=Active?Light:Primary?Mist:Azure;
            P.Disk(X,Y,R,Fill,Fill,30);
            P.Arc(X,Y,R-1,0,360,EdgeTint,Active?3.4f:2.f,30);
            P.Mid(Text,X,Y,FMath::Max(R*1.04f,27.f),Active?Light:EdgeTint,1.48f*R);
            return;
        }
        const FTint Field=Primary?Folio::Rubric:Pigment(0x134756);
        P.Disk(X,Y,R,Active?Folio::Paper:Field,Active?Folio::Foil:Field,26);
        P.Arc(X,Y,R-1,0,360,Active?Folio::Wax:Gold,Active?3.f:1.85f,30);
        P.Mid(Text,X,Y,R*1.03f,Active?Folio::Rubric:Ivory,1.48f*R);
    };
    for(int32 I=0;I<PlaceCount;++I)
        Pin(QuestMap::PinAt(I,Plan.Hill),Key(I),Plan.Radius(),true,M.MapIndex==I);
    for(int32 I=0;I<(Plan.Hill?3:2);++I)
    {
        const auto B=Plan.Visit(I);
        const bool Over=Hot==Grove+I;
        const FString Symbol=I==0?TEXT("Y"):I==1?TEXT("G"):TEXT("C");
        if(Plan.Hill||!I)Pin(Plan.Special(I),Symbol,Plan.Hill?27:24,false,Over);
        if(!Plan.Hill)
        {
            // Retain the authored Galata elevation and route notes.
            Folio::Border(P,B.X,B.Y,B.W,B.H,Over?Light:Folio::Foil,Over?5:2);
            if(Over)P.Rect(B.X+1,B.Y+1,B.W-2,B.H-2,Fade(Gold,.095f));
            continue;
        }
        if(Plan.Dark)P.Rect(B.X,B.Y,B.W,B.H,Ink);
        const auto C=Folio::Button(P,B.X,B.Y,B.W,B.H,Over);
        if(!Plan.Dark&&!Over)P.Rect(B.X+2,B.Y+2,B.W-4,B.H-4,Folio::Indigo);
        const auto Destination=I==0?(Plan.Home?PLAN_TX("St George","São Jorge"):PLAN_TX("Mangana Grove","Bosque de Mangana")):
            I==1?PLAN_TX("Hippodrome","Hipódromo"):PLAN_TX("Basilica Cistern","Cisterna da Basílica");
        const auto Note=I==0?(Plan.Home?PLAN_TX("Vaults or return","Abóbadas ou volta"):PLAN_TX("Visit or return","Ir ou voltar")):
            I==1?PLAN_TX("West track","Pista oeste"):PLAN_TX("Street entrance","Porta da rua");
        const float A=B.X+78;
        if(Plan.Dark)P.Rect(B.X+64,B.Y+21,1,63,Edge);
        else Folio::Border(P,B.X+16,B.Y+22,49,61,Over?Folio::Rubric:Gold);
        P.Mid(Symbol,B.X+40.5f,B.Y+52,26,C,42);
        P.Label(Destination,A,B.Y+36,28,C,B.W-88);
        P.Label(Note,A,B.Y+70,Plan.Dark&&Plan.K<.56f?27.f:23.f,Over?Folio::Sepia:Mist,B.W-88);
    }
}
#undef PLAN_TX
}
