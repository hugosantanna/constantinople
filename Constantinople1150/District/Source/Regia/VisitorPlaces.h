#pragma once

// On the campaign map the numbered plaques predate the palace and the
// separate Basilica visit. These extra footprints are for discovery only.
// They do not change travel, interaction, navigation or collision.
namespace RegiaAtlas
{
struct FLandmark
{
    const TCHAR* Key;
    const TCHAR* English;
    const TCHAR* Portuguese;
    const TCHAR* Name(bool PT) const {return PT?Portuguese:English;}
};

enum EPlace
{
    Basilica,Tribunal,Nineteen,Daphne,Octagon,Onopous,Magnaura,Peristyle,
    Sigma,GoldHall,Pharos,Nea,Porphyra,Boukoleon,Harbour,PlaceCount
};
inline constexpr FLandmark Places[]={
    {TEXT("Basilica"),TEXT("Basilica Cistern"),TEXT("Cisterna da Basílica")},
    {TEXT("Tribunal"),TEXT("Tribunal court"),TEXT("Pátio do Tribunal")},
    {TEXT("Nineteen"),TEXT("Hall of the Nineteen Couches"),TEXT("Salão dos Dezenove Leitos")},
    {TEXT("Daphne"),TEXT("Daphne and Augusteus"),TEXT("Dafne e Augusteu")},
    {TEXT("Octagon"),TEXT("Octagon of Daphne"),TEXT("Octógono de Dafne")},
    {TEXT("Onopous"),TEXT("Onopous"),TEXT("Onopous")},
    {TEXT("Magnaura"),TEXT("Magnaura"),TEXT("Magnaura")},
    {TEXT("Peristyle"),TEXT("Mosaic peristyle"),TEXT("Peristilo dos mosaicos")},
    {TEXT("Sigma"),TEXT("Sigma and Triconch"),TEXT("Sigma e Triconco")},
    {TEXT("GoldHall"),TEXT("Chrysotriklinos"),TEXT("Crisotriclino")},
    {TEXT("Pharos"),TEXT("Pharos chapel"),TEXT("Capela do Farol")},
    {TEXT("Nea"),TEXT("Nea Ekklesia"),TEXT("Igreja Nova")},
    {TEXT("Porphyra"),TEXT("Porphyra"),TEXT("Pórfira")},
    {TEXT("Boukoleon"),TEXT("Boukoleon Palace"),TEXT("Palácio de Bucoleão")},
    {TEXT("Harbour"),TEXT("Boukoleon harbour"),TEXT("Porto de Bucoleão")}
};
static_assert(sizeof(Places)/sizeof(Places[0])==PlaceCount);

inline bool Hippodrome(double X,double Y)
{
    // campaign_area.arena and landmark_arena. Include the curved Sphendone,
    // leave the streets outside the stands in their own neighbourhoods.
    X+=183.718741;
    Y-=412.987157;
    const double Along=-.013392*X+.999910*Y,Across=-.999910*X-.013392*Y;
    const double End=Along>218.?Along-218.:0.;
    return Along>=-202.&&End*End+Across*Across<=58.75*58.75;
}

inline int LandmarkAt(double X,double Y,double Z)
{
    // Church axes in metres. Only the *street door* above the cistern
    // belongs here. Walking over the underground hall never discovers it.
    if(Y<175.)
        return X>=-134.5&&X<=-123.5&&Y>=77.5&&Y<=87.&&Z>-2.?Basilica:-1;

    // UpperPalace.json and the survey walks. The vault and deep court
    // below Daphne share plan coordinates with three surface monuments.
    if(Y<367.&&Z> -3.)
    {
        if(X>=-95.&&X<=16.&&Y>=196.&&Y<259.)return Tribunal;
        if(X>=-89.&&X<=-57.&&Y>=263.&&Y<=349.)return Nineteen;
        const double U=X+31.,V=Y-292.;
        if(U*U+V*V<=23.*23.)return Onopous;
        const double A=X+50.,B=Y-357.;
        if(A*A+B*B<=8.*8.)return Octagon;
        if(X>=-55.&&X<=14.&&Y>=319.&&Y<=365.)return Daphne;
    }
    if(Y<362.)
        return X>=142.&&X<=199.&&Y>=180.&&Y<=223.&&Z> -10.5?Magnaura:-1;
    if(Y<633.)
    {
        if(X>=28.&&X<=102.&&Y>=362.&&Y<=441.&&Z> -6.)return Peristyle;
        if(X>=23.&&X<=103.&&Y>=452.&&Y<=516.&&Z> -10.5)return Sigma;
        if(X>=-22.&&X<=39.&&Y>=525.&&Y<=584.&&Z> -12.)return GoldHall;
        if(X>=72.&&X<=109.&&Y>=551.&&Y<=590.&&Z> -17.)return Pharos;
        if(X>=129.&&X<=201.&&Y>=474.&&Y<=545.&&Z> -18.)return Nea;
        return -1;
    }
    if(X>=24.&&X<=41.&&Y>=684.&&Y<=703.&&Z> -20.)return Porphyra;
    // Rotate with marmara_site. The upper stair is in the palace. The
    // bottom landing and both moles belong to the harbour.
    X-=51.669497;
    Y-=745.281180;
    const double U=.843391446*X-.537299608*Y,V=.537299608*X+.843391446*Y;
    if(U>=-150.&&U<=150.&&V>=-44.&&V<4.&&Z> -34.)return Boukoleon;
    if(U>=-125.&&U<=125.&&V>=4.&&V<=104.&&Z< -26.)return Harbour;
    return -1;
}
}
