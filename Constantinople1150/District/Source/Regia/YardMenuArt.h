#pragma once

#include "YardMenuPaint.h"
#include "Folio.h"

// Original illuminated miniatures. Coordinates are in one 100-unit square,
// independent of the screen and of the proportions of the 3D meshes.
namespace RegiaYardUI
{
inline void DPad(FPaint& P,int32 Index,float X,float Y,FTint C,float Diameter=24.f)
{
    // Draw the four paddles in screen space so a missing arrow glyph
    // can never obscure a combat binding on the fallback font.
    for(int32 I=0;I<4;++I)
    {
        const float K=Diameter/24.f;
        const float DX=I==0?-1.f:I==2?1.f:0.f;
        const float DY=I==1?-1.f:I==3?1.f:0.f;
        const auto Point=[=](float Along,float Across)
        {
            return FPoint(X+K*(DX*Along-DY*Across),Y+K*(DY*Along+DX*Across));
        };
        const auto Body=I==Index?C:Fade(Smoke,.56f);
        P.Quad(Point(4,-4),Point(12,-4),Point(12,4),Point(4,4),Body,Body,Body,Body);
        P.Tri(Point(4,-4),Point(4,4),Point(.6f,0),Body);
        if(I==Index)P.Tri(Point(11,0),Point(7,-3),Point(7,3),Ink);
    }
}

struct FMark
{
    FPaint& P;
    float OX,OY,K;
    FMark(FPaint& Paint,float X,float Y,float Size):P(Paint),OX(X-Size*.5f),OY(Y-Size*.5f),K(Size*.01f){}
    float U(float X)const{return OX+X*K;}
    float V(float Y)const{return OY+Y*K;}
    FPoint Pt(float X,float Y)const{return {U(X),V(Y)};}
    // Keep hue differences between materials and spells at a lower
    // saturation than the actual gear on the trial fighter.
    FTint Colour(FTint C)const
    {
        if(!P.QuietMarks)return C;
        const float Luma=.2126f*C.R+.7152f*C.G+.0722f*C.B;
        return Mix(C,FTint(Luma,Luma,Luma,C.A),.63f);
    }
    void L(float X,float Y,float A,float B,FTint C,float W=3){P.Line(U(X),V(Y),U(A),V(B),Colour(C),W*K);}
    void T(float X,float Y,float A,float B,float D,float E,FTint C){P.Tri(Pt(X,Y),Pt(A,B),Pt(D,E),Colour(C));}
    void Q(float X,float Y,float A,float B,float D,float E,float F,float G,FTint C,FTint Shade)
    {
        C=Colour(C);Shade=Colour(Shade);
        P.Quad(Pt(X,Y),Pt(A,B),Pt(D,E),Pt(F,G),C,Shade,Shade,C);
    }
    void Dot(float X,float Y,float R,FTint C,FTint EdgeColor,int32 N=10)
    {
        P.Disk(U(X),V(Y),R*K,Colour(C),Colour(EdgeColor),N);
    }
    void Arc(float X,float Y,float R,float A,float B,FTint C,float Thickness=3,int32 N=14)
    {
        P.Arc(U(X),V(Y),R*K,A,B,Colour(C),K*Thickness,N);
    }
    void Sun(float X,float Y,float R,FTint C){P.Star(U(X),V(Y),R*K,Colour(C));}
    void Jewel(float X,float Y,float R,FTint C){P.Diamond(U(X),V(Y),R*K,Colour(C),1.35f);}

    void Sword(FName Id)
    {
        const bool Long=Id=="longsword",Fire=Id=="emberblade";
        const float Root=Long?36.f:29.f;
        const float Tip=Long?94.f:90.f;
        const FTint A=Fire?Pigment(0xffdb81):Pigment(0xf4f0dc);
        const FTint B=Fire?Pigment(0xe34e27):Pigment(0x7297a3);
        const FTint C=Fire?Pigment(0xff9354):Pigment(0xc1dce0);
        if(Fire)Dot(60,38,44,Fade(Rose,.36f),Fade(Rose,0));
        L(11,89,Root,100-Root,Brass,10);
        L(11,89,Root,100-Root,Pigment(0x783f28),6);
        for(int32 I=0;I<(Long?5:3);++I)L(12+I*4,84-I*4,17+I*4,89-I*4,Gold,2);
        Q(Root-6,94-Root,Tip-15,102-Tip,Tip,100-Tip,Root,100-Root,A,C);
        Q(Root,100-Root,Tip,100-Tip,Tip-2,115-Tip,Root+6,106-Root,B,C);
        L(Root+2,98-Root,Tip-10,110-Tip,Fire?Rose:Slate,1.7f);
        L(Root-15,85-Root,Root+15,115-Root,Brass,7);
        L(Root-15,84-Root,Root+15,114-Root,Light,3);
        Jewel(Root,100-Root,6,Honey);
        Jewel(Root,100-Root,3,Fire?Rose:Slate);
        Dot(9,91,5,Light,Brass,6);
        if(Fire)
        {
            T(47,41,58,19,54,39,Honey);
            T(70,52,85,37,68,44,Rose);
            Sun(78,19,9,Light);
        }
    }
    void Pole(FName Id)
    {
        const bool Axe=Id=="axe"||Id=="sunder",Mace=Id=="mace",Ice=Id=="froststaff";
        const bool Spear=Id=="spear"||Id=="wedge";
        const float End=Axe?82.f:Mace||Ice?76.f:Spear?62.f:90.f;
        L(10,90,End,100-End,Pigment(0x663527),9);
        L(8,88,End-2,98-End,Pigment(0xdca065),3.5f);
        for(int32 I:{10,25,31,57})L(I-4,96-I,I+4,104-I,Gold,3);
        if(Axe)
        {
            Q(49,17,69,33,80,21,61,5,Light,Brass);
            Q(64,33,76,20,87,28,74,44,Pigment(0x668790),Ivory);
            Q(74,44,87,28,94,42,62,66,Pigment(0x567481),Pigment(0xccdfd7));
            T(74,43,62,66,56,45,Pigment(0x93a9a9));
            L(63,65,93,42,Ivory,3);
            Jewel(71,30,4,Brass);
        }
        else if(Mace)
        {
            Q(46,35,66,13,87,34,65,54,Light,Pigment(0x547784));
            for(int32 I:{0,7,14})
            {
                T(48+I,36+I,64+I,12+I,74+I,27+I,Pigment(0x8daeb6));
                L(49+I,36+I,64+I,12+I,Ivory,3);
            }
            L(47,42,58,53,Gold,5);
            L(68,16,84,32,Brass,4);
        }
        else if(Spear)
        {
            T(58,42,64,21,94,6,Ivory);
            T(58,42,94,6,79,36,Pigment(0x75a6b8));
            L(55,39,61,45,Gold,6);
            L(62,38,82,18,Slate,2);
        }
        else if(Ice)
        {
            Dot(76,24,24,Azure,Fade(Azure,0));
            T(53,38,58,10,65,36,Azure);
            T(63,47,90,42,69,34,Azure);
            T(64,35,70,14,92,7,Ivory);
            T(64,35,92,7,85,28,Pigment(0x71c8ea));
            L(56,34,66,44,Light,4);
            Sun(77,20,8,Ivory);
        }
        else
        {
            for(int32 I:{72,79,86})L(I-4,96-I,I+4,104-I,Light,3);
            Dot(91,9,6,Gold,Brass,8);
        }
    }
    void Bow(FName Id)
    {
        const bool Cross=Id=="crossbow",Long=Id=="longbow";
        const float Far=Long?94.f:88.f;
        if(Cross)
        {
            L(15,84,71,28,Brass,14);
            L(12,81,68,25,Pigment(0x814424),7);
            L(19,82,79,22,Gold,3);
            Q(6,83,20,69,31,79,21,95,Pigment(0x915732),Honey);
        }
        const float H=Cross?19.f:8.f;
        // Join both strings at the nock. A disconnected tail reads as a
        // rectangle at thumbnail size, especially when the bow is selected.
        const float Nock=Cross?44.f:19.f;
        L(H,100-Far,Nock,100-Nock,Mist,2);
        L(Nock,100-Nock,Far,100-H,Mist,2);
        // Bend each limb from its horn into the wrapped grip. The second
        // limb is mirrored across the arrow rather than the canvas axes.
        for(int32 Side=0;Side<2;++Side)
        {
            float LastX=H,LastY=100-Far;
            for(int32 I=1;I<=9;++I)
            {
                const float Blend=I/9.f,F=1-Blend;
                const float X=F*F*F*H+3*F*F*Blend*(Long?33.f:25.f)+3*F*Blend*Blend*(Cross?49.f:46.f)+Blend*Blend*Blend*68;
                const float Y=F*F*F*(100-Far)+3*F*F*Blend*(Cross?18.f:Long?3.f:23.f)+3*F*Blend*Blend*(Cross?14.f:Long?12.f:4.f)+Blend*Blend*Blend*32;
                const float A=Side?100-LastY:LastX,B=Side?100-LastX:LastY;
                const float C=Side?100-Y:X,D=Side?100-X:Y;
                L(A,B,C,D,I==9?Gold:Brass,3+Blend*5);
                L(A+1,B-1,C+1,D-1,Ivory,1.6f);
                LastX=X;LastY=Y;
            }
        }
        L(62,26,74,38,Pigment(0x6e3620),7);
        for(int32 I=0;I<4;++I)L(60+I*3,29+I*3,65+I*3,24+I*3,Gold,1.8f);
        if(Cross)Arc(65,35,15,165,286,Brass,5);
        L(19,81,85,15,Ivory,3);
        T(90,10,72,17,83,28,Gold);
        Q(17,75,32,60,34,68,20,82,Rose,Honey);
        L(26,82,39,69,Rose,5);
    }
    void Shield(FName Id)
    {
        const bool Kite=Id=="kite",Small=Id=="buckler";
        if(Kite)
        {
            Q(17,27,50,10,50,94,23,60,Gold,Honey);
            Q(50,10,83,27,77,60,50,94,Brass,Light);
            Q(24,30,50,17,50,83,29,57,Pigment(0x335f7b),Pigment(0x224864));
            Q(50,17,76,30,71,57,50,83,Pigment(0x142f45),Pigment(0x284967));
            Sun(50,41,21,Gold);
            T(44,53,56,53,50,75,Honey);
            Dot(50,41,8,Light,Brass);
        }
        else
        {
            const float R=Small?32.f:41.f;
            const auto Base=Small?Pigment(0x617c81):Pigment(0x77352a);
            Dot(50,50,R,Light,Brass,24);
            Dot(50,50,R-5,Mix(Base,Ivory,.18f),Base,24);
            Arc(50,50,R-4,180,310,Gold,2);
            if(!Small)
            {
                for(int32 I=-2;I<=2;++I)L(50+I*11,24,50+I*11,76,Fade(Ink,.45f),2);
                Sun(50,50,29,Light);
            }
            Dot(50,50,Small?19:11,Light,Brass,12);
            Dot(48,47,Small?12:7,Ivory,Small?Pigment(0x68858a):Honey,10);
            for(int32 I=0;I<8;++I)
            {
                const float A=I*PI/4;
                Jewel(50+(R-8)*FMath::Cos(A),50+(R-8)*FMath::Sin(A),2,Gold);
            }
        }
    }
    void Clothes(FName Id,FName Part,FName Material)
    {
        const bool Iron=Material=="plate"||Material=="mail";
        const FTint Pale=Iron?Pigment(0xc2dbdf):Material=="cloth"?Pigment(0xe2cfac):Pigment(0xd89462);
        const FTint Shade=Iron?Pigment(0x5e7680):Material=="cloth"?Pigment(0x996749):Pigment(0x793f2a);
        const FTint A=Id=="robe"?Pigment(0x8094d4):Pale;
        const FTint B=Id=="robe"?Pigment(0x374875):Shade;
        if(Part=="head")
        {
            if(Id=="hood")
            {
                Q(21,65,31,22,50,10,50,87,A,B);
                Q(50,10,70,23,80,65,50,87,B,A);
                Q(12,76,28,53,71,53,88,76,B,A);
                Dot(50,49,23,Ink,Slate);
                Arc(50,49,24,180,360,Gold,3);
            }
            else
            {
                Dot(50,42,32,A,B,20);
                Q(18,39,82,39,76,76,23,76,A,B);
                Q(28,51,72,51,66,79,34,79,Ink,Slate);
                L(15,48,85,48,Gold,6);
                L(50,13,50,72,Honey,7);
                L(48,13,48,70,Ivory,2);
                Q(20,57,32,56,38,82,28,86,A,B);
                Q(68,56,80,57,72,86,62,82,A,B);
                if(Id=="ridge")
                {
                    Arc(50,52,41,205,334,Rose,9);
                    Arc(50,52,35,202,336,Gold,4);
                }
            }
        }
        else if(Part=="torso")
        {
            Q(26,16,40,13,36,42,10,52,A,B);
            Q(60,13,74,16,90,52,64,42,A,B);
            Q(27,16,73,16,68,62,32,62,A,B);
            Q(32,61,68,61,76,86,24,86,A,B);
            T(38,13,62,13,50,31,Ink);
            L(38,14,50,30,Gold,3);
            L(50,30,62,14,Gold,3);
            if(Iron)for(int32 J=0;J<6;++J)
            {
                const float H=33+J*8;
                L(32,H,68,H,Fade(Ink,.58f),2);
                for(int32 I=0;I<4;++I)L(34+I*9,H-5,35+I*9,H-2,Id=="lamellar"?Honey:Ivory,2);
            }
            L(29,58,71,58,Brass,7);
            L(29,57,71,57,Gold,2);
            Jewel(50,58,5,Light);
            L(24,84,76,84,Gold,3);
        }
        else if(Part=="hands")
        {
            Q(21,22,51,9,67,27,38,48,A,B);
            Q(31,46,64,24,80,56,48,74,A,B);
            Q(48,74,80,56,89,71,62,89,A,B);
            T(28,45,23,57,54,60,B);
            for(int32 I=0;I<4;++I)L(32+I*7,43+I*11,65+I*7,22+I*11,Id=="wraps"?Ivory:Honey,3);
            if(Id=="gloves")for(int32 I=0;I<4;++I)L(26+I*6,21-I*3,37+I*6,39-I*4,Slate,2);
        }
        else if(Part=="legs")
        {
            Q(24,12,52,12,39,88,17,88,A,B);
            Q(48,12,76,12,83,88,61,88,A,B);
            if(Iron)for(int32 I=0;I<5;++I)
            {
                L(20,31+I*9,45,31+I*9,Light,2);
                L(55,31+I*9,80,31+I*9,Mist,2);
            }
            if(Id=="scales")for(int32 I=0;I<4;++I)Q(23-I*3,19+I*9,77+I*3,19+I*9,80+I*3,26+I*9,20-I*3,26+I*9,Honey,Brass);
            L(22,15,78,15,Brass,9);Jewel(50,15,6,Light);
        }
        else
        {
            Q(39,13,76,13,70,68,45,68,A,B);
            Q(45,55,70,61,77,86,18,86,A,B);
            T(45,55,18,86,12,73,A);
            L(18,86,78,86,Gold,5);
            L(36,15,78,15,Honey,6);
            if(Id=="greaves")L(54,19,58,66,Ivory,5);
            else for(int32 I=0;I<3;++I)
            {
                L(40,19+I*12,70,28+I*12,Honey,3);
                L(70,19+I*12,40,28+I*12,Gold,3);
            }
        }
    }

    void Flask(FName Id)
    {
        if(Folio::On()&&Folio::Roundel(P,Id,U(50),V(50),100*K))return;
        const FTint C=Id=="red"?Rose:Id=="blue"?Azure:Up;
        Q(36,21,64,21,61,43,39,43,Ivory,Pigment(0x4a646a));
        Dot(50,60,31,Ivory,Pigment(0x627b7a),16);
        Dot(50,61,25,Mix(C,Ivory,.16f),Mix(C,Ink,.62f),16);
        Arc(50,61,25,194,275,Fade(Ivory,.86f),4,7);
        Q(34,10,66,10,63,24,37,24,Honey,Brass);
        L(33,26,67,26,Gold,6);
        if(Id=="red")
        {
            L(50,45,50,76,Light,8);
            L(35,60,65,60,Light,8);
        }
        else if(Id=="blue")Jewel(50,61,12,Ivory);
        else
        {
            Q(36,73,44,51,65,45,56,66,Ivory,Up);
            L(36,74,54,55,Slate,2);
        }
    }
    void Spell(FName Id)
    {
        if(Folio::On()&&Folio::Roundel(P,Id,U(50),V(50),100*K))return;
        const FTint Color=Id=="mend"?Up:Id=="flame"?Rose:Id=="storm"?Pigment(0xb5a1f5):Id=="ward"?Gold:Azure;
        Dot(50,50,48,Fade(Color,.58f),Fade(Color,0),20);
        if(Id=="spark"||Id=="storm")
        {
            if(Id=="storm")
            {
                Arc(50,50,39,-75,100,Color,4);
                Arc(50,50,39,112,220,Color,4);
                T(39,13,14,40,30,33,Color);
                T(14,40,31,33,18,56,Color);
                Sun(80,65,9,Light);
            }
            T(67,6,23,54,53,46,Color);
            T(40,52,75,41,29,92,Color);
            T(61,15,34,49,51,46,Ivory);
            T(44,51,63,47,37,79,Ivory);
            L(42,50,55,44,Light,5);
            Sun(60,15,8,Ivory);
        }
        else if(Id=="frost")
        {
            for(int32 I=0;I<6;++I)
            {
                const float A=I*PI/3,DX=FMath::Sin(A),DY=FMath::Cos(A);
                L(50,50,50+DX*42,50+DY*42,Azure,5);
                for(int32 J:{-1,1})L(50+DX*23,50+DY*23,50+DX*34+DY*11*J,50+DY*34-DX*11*J,Ivory,3);
            }
            Jewel(50,50,13,Ivory);
            Jewel(50,50,7,Azure);
        }
        else if(Id=="flame")
        {
            Dot(50,63,29,Gold,Pigment(0xb64225),12);
            T(23,61,44,68,55,7,Rose);
            T(37,53,55,7,69,59,Honey);
            T(54,79,79,66,76,31,Rose);
            T(28,78,17,36,47,67,Honey);
            Dot(50,69,16,Light,Honey);
            T(37,64,60,69,56,34,Light);
            T(44,71,60,69,67,51,Light);
            Sun(27,25,8,Light);
        }
        else if(Id=="ward")
        {
            Q(15,23,50,10,50,90,24,65,Gold,Brass);
            Q(50,10,85,23,76,65,50,90,Light,Honey);
            Q(22,27,50,17,50,79,30,61,Slate,Pigment(0x376574));
            Q(50,17,78,27,70,61,50,79,Slate,Pigment(0x255166));
            Sun(50,44,23,Light);
        }
        else
        {
            Arc(50,50,36,38,142,Up,4,10);
            Arc(50,50,36,216,324,Up,4,10);
            L(50,22,50,78,Ivory,13);
            L(23,50,77,50,Ivory,13);
            Sun(50,50,20,Up);
            Sun(16,33,8,Light);
            Sun(82,69,8,Light);
        }
    }
    void Fare()
    {
        const auto Sea=Pigment(0x11355e);
        Dot(50,61,35,Light,Brass,32);
        Dot(50,61,30,Sea,Mix(Sea,Ink,.38f),28);
        for(int32 I=0;I<6;++I)
        {
            const float A=I*PI/3;
            Jewel(50+32*FMath::Sin(A),61+32*FMath::Cos(A),2,Light);
        }
        // Three crown points and a red enamel kiln mark above the boat.
        Q(33,43,43,51,42,58,37,57,Light,Honey);
        Q(67,43,57,51,58,58,63,57,Light,Honey);
        T(39,58,50,37,61,58,Gold);
        L(37,57,63,57,Light,2.6f);
        Jewel(50,51,4.4f,Pigment(0xae2e17));
        T(48,52,50,47,52,52,Pigment(0xffa635));
        const auto Copper=Pigment(0xc97741);
        Q(25,60,50,64,50,73,35,71,Honey,Copper);
        Q(75,60,50,64,50,73,65,71,Honey,Copper);
        L(25,60,50,64,Light,2.5f);
        L(75,60,50,64,Light,2.5f);
        if(K>.76f)
        {
            for(float S:{-1.f,1.f})
            {
                Dot(50+S*17,43,1.8f,Light,Honey,8);
                Dot(50+S*9,53,1.35f,Azure,Sea,8);
            }
            Dot(50,38,2.f,Light,Honey,8);
            for(int32 I=0;I<6;++I)Dot(35+6*I,67,1,Ink,Brass,6);
        }
        for(int32 I=0;I<2;++I)
        {
            const float Y=77.f+I*7.5f,W=19.f-I*6;
            const auto C=I?Pigment(0x379cdf):Pigment(0x77d8ec);
            constexpr float D=1.35f;
            const float A=50-W*.5f,B=50+W*.5f;
            Q(50-W,Y-1,A,Y-D-2,A,Y-D+2,50-W,Y+1,C,C);
            Q(A,Y-D-2,B,Y+D-2,B,Y+D+2,A,Y-D+2,C,C);
            Q(B,Y+D-2,50+W,Y-1,50+W,Y+1,B,Y+D+2,C,C);
        }
    }
    void InscribedSeal(FName Id)
    {
        const bool ScaleMark=Id=="balance";
        const auto Enamel=Pigment(ScaleMark?0x245278:0x3f3a70);
        Dot(50,61,32,Light,Brass,24);
        Dot(50,61,29,Enamel,Mix(Enamel,Ink,.25f),24);
        Arc(50,61,26,0,360,Gold,1.5f,24);
        for(int32 I=0;I<8;++I)
        {
            const float Angle=I*PI/4;
            Jewel(50+28*FMath::Cos(Angle),61+28*FMath::Sin(Angle),1.5f,Light);
        }
        if(ScaleMark)
        {
            L(50,43,50,77,Gold,3.8f);
            L(42,77,58,77,Light,3);
            L(33,51,67,51,Gold,3.2f);
            Jewel(50,47,4,Light);
            for(const int32 I:{-1,1})
            {
                const float X=50+I*13;
                L(X,51,X-7,64,Gold,1.7f);
                L(X,51,X+7,64,Gold,1.7f);
                L(X-8,64,X+8,64,Light,2.4f);
                T(X-8,64,X+8,64,X,69,Gold);
            }
            return;
        }
        // Two linked gold ovals. Repaint one crossing after the second link
        // so that the pair reads as a chain even in the small slot thumbnail.
        auto Strand=[&](int32 Side,float Start,float EndAngle,int32 Steps)
        {
            for(int32 Pass=0;Pass<2;++Pass)
            {
                float LastX=0,LastY=0;
                for(int32 I=0;I<=Steps;++I)
                {
                    const float Angle=Start+(EndAngle-Start)*I/Steps;
                    const float Along=Side*8.4f+14.4f*FMath::Cos(Angle);
                    const float Across=8.9f*FMath::Sin(Angle);
                    const float X=50+.7071f*(Along+Across),Y=61+.7071f*(Across-Along);
                    if(I)
                    {
                        const auto Base=Mix(Honey,Light,.46f+.42f*FMath::Cos(Angle));
                        L(LastX,LastY,X,Y,Pass?Base:Enamel,Pass?4.f:7.f);
                    }
                    LastX=X;LastY=Y;
                }
            }
        };
        Strand(-1,0,2*PI,16);
        Strand(1,0,2*PI,16);
        Strand(-1,.46f,1.42f,4);
    }
    void Seal(FName Id)
    {
        if(Folio::On()&&Folio::Roundel(P,Id,U(50),V(50),100*K))return;
        L(18,12,50,49,Brass,4);L(82,12,50,49,Brass,4);
        if(Id=="fare"){Fare();return;}
        if(Id=="balance"||Id=="knot"){InscribedSeal(Id);return;}
        Dot(50,61,30,Light,Brass,14);
        Dot(50,61,24,Honey,Id=="wave"?Pigment(0x22606b):Id=="owl"?Pigment(0x52417e):Pigment(0x963a24),14);
        if(Id=="owl")
        {
            for(const int32 I:{-1,1})
            {
                Dot(50+I*10,59,8,Light,Gold);
                Dot(50+I*10,59,4,Ink,Slate);
                T(50+I*18,43,50+I*3,52,50+I*14,54,Gold);
            }
            T(45,66,55,66,50,75,Light);
        }
        else if(Id=="wave")
        {
            for(int32 I=0;I<3;++I)
            {
                Arc(42,56+I*8,8,190,350,Light,3,6);
                Arc(58,56+I*8,8,10,170,Light,3,6);
            }
        }
        else Sun(50,61,20,Light);
    }
    void Item(FName Id,FName Part=NAME_None,FName Material=NAME_None)
    {
        if(Folio::On()&&Folio::Roundel(P,Id,U(50),V(50),100*K))return;
        if(Id=="sword"||Id=="emberblade"||Id=="longsword"||Id=="weapon")Sword(Id);
        else if(Id=="axe"||Id=="mace"||Id=="staff"||Id=="spear"||Id=="froststaff")Pole(Id);
        else if(Id=="bow"||Id=="longbow"||Id=="crossbow")Bow(Id);
        else if(Part=="shield"||Id=="shield"||Id=="kite"||Id=="buckler"||Id=="roundshield")Shield(Id);
        else if(Part=="charm"||Id=="charm")Seal(Id);
        else Clothes(Id,Part.IsNone()?Id:Part,Material);
    }
    void Talent(FName Id)
    {
        if(Folio::On()&&Folio::Roundel(P,Id,U(50),V(50),100*K))return;
        if(Id=="iron"||Id=="steel")Sword("sword");
        else if(Id=="wall")Shield("kite");
        else if(Id=="wedge"||Id=="sunder")Pole(Id);
        else if(Id=="riposte"){Sword("longsword");Sun(68,33,18,Light);}
        else if(Id=="step")Clothes("boots","feet","leather");
        else if(Id=="fletch"||Id=="wind")Bow("bow");
        else if(Id=="breath"||Id=="slip")
        {
            for(int32 I=0;I<3;++I)
            {
                L(12+I*6,31+I*16,67-I*8,31+I*16,Up,5);
                Arc(67-I*8,21+I*16,10,-126,90,Ivory,4,8);
            }
            if(Id=="slip")Arc(50,50,40,-70,150,Up,4,16);
        }
        else if(Id=="needle")
        {
            Arc(50,50,35,0,360,Gold,5);
            Arc(50,50,23,0,360,Honey,4);
            Dot(50,50,11,Light,Rose);
            L(54,46,90,10,Ivory,6);
            T(89,12,82,27,72,17,Honey);
        }
        else if(Id=="shell")Spell("ward");
        else if(Id=="refuge")Spell("mend");
        else if(Id=="echo")Spell("flame");
        else if(Id=="focus"){Arc(50,50,38,0,360,Azure,4);Sun(50,50,33,Light);}
        else
        {
            Jewel(50,50,29,Azure);
            Jewel(50,50,23,Slate);
            Sun(50,50,18,Light);
            Arc(50,50,36,-60,60,Azure);
            Arc(50,50,36,120,240,Azure);
        }
    }
    void Coin()
    {
        Dot(50,50,43,Light,Brass,18);
        Dot(50,50,35,Honey,Pigment(0x975e2c),18);
        Sun(50,50,30,Light);
        Dot(50,50,7,Gold,Brass);
    }
    void Signet()
    {
        Arc(50,50,44,0,360,Brass,2,32);
        Arc(50,50,39,8,172,Gold,2,16);
        Arc(50,50,39,188,352,Gold,2,16);
        for(const int32 I:{-1,1})
        {
            L(50+10*I,31,50+23*I,22,Gold,3);
            L(50+23*I,22,50+17*I,50,Gold,3);
            L(50+17*I,50,50+7*I,62,Gold,3);
            L(50+7*I,62,50+8*I,78,Gold,3);
            T(50+23*I,44,50+11*I,36,50+14*I,60,Honey);
            T(50+28*I,41,50+27*I,64,50+16*I,69,Brass);
        }
        Sun(50,28,13,Light);
        Jewel(50,55,8,Light);
        Jewel(50,73,5,Gold);
    }
};
}
