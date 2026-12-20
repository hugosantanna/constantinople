#pragma once

#include "UpperLykos.h"

// A local dressing for the fictional Saint Thekla encounter. All samples
// follow the existing Peninsula grid, including its original diagonals.
// Fold the ground into the gate's transient mesh so it cannot outlive it.
namespace TheklaGround
{
    using namespace TheklaStone;

    enum ELayer { Earth,Stone,Shingle,Rush,Straw,Fern,LayerCount };
    constexpr FSwatch Coverings[]={
        {TEXT("PeninsulaTurf"),254,254},{TEXT("Limestone"),153,153},
        {TEXT("Gravel"),261,261},{TEXT("GreenRush"),100,100},{TEXT("StrawTips"),100,100},
        {TEXT("Garden_fern_02"),100,100}
    };
    static_assert(UE_ARRAY_COUNT(Coverings)==LayerCount);
    struct FPath
    {
        FStonework& Church;
        const FVector Foot;
        FRandomStream Seed{57192};
        FProcMeshSection Layers[LayerCount];
        FPath(FStonework& InChurch,const FVector& InFoot):Church(InChurch),Foot(InFoot)
        {
            // Built on entering the valley. Reserve the bulk of each buffer
            // once, particularly the fine, double-sided blades at the verge.
            constexpr int32 Vertices[]={15453,19000,4500,33000,9500,8000};
            constexpr int32 Triangles[]={30400,23000,6500,19000,6500,6200};
            for(int32 I=0;I<LayerCount;++I)
            {
                Layers[I].ProcVertexBuffer.Reserve(Vertices[I]);
                Layers[I].ProcIndexBuffer.Reserve(Triangles[I]*3);
            }
        }

        double Roll(double Lo,double Hi){return Lo+(Hi-Lo)*Seed.FRand();}
        FVector At(double East,double South,double Lift=0.) const
        {
            // Design coordinates are relative to the valley anchor, mesh
            // coordinates to the sill, and the height function takes world cm.
            const double U=East-1700.;
            return {U,South,FUpperLykos::Floor(Foot.X+U,Foot.Y+South)-Foot.Z+Lift};
        }
        static double Plaza(double E){return FMath::SmoothStep(918.,1630.,E);}
        static double Drift(double E)
        {
            return (1.-Plaza(E))*(32.*FMath::Sin(.0027*E)+15.*FMath::Cos(.0041*E+1.1));
        }
        static double Width(double E)
        {
            return 159.+13.*FMath::Cos(.0061*E)+9.*FMath::Sin(.015*E)+185.*Plaza(E);
        }
        static double Orchard(double E,double S)
        {
            // The two facing pairs of plots share a tread down to the road.
            // ValleyHomes places the north plots facing back toward +Y.
            const double A=S<0.?-1544.:-1562.,B=S<0.?493.:476.;
            return FMath::Min(FMath::Abs(E-A),FMath::Abs(E-B));
        }
        static FColor Dye(double R,double G,double B)
        {
            auto Channel=[](double V){return uint8(FMath::Clamp(V*255.,0.,255.));};
            return {Channel(R),Channel(G),Channel(B),255};
        }
        uint32 Point(ELayer M,FVector P,FVector N,FColor Tint)
        {
            auto& Section=Layers[M];
            const uint32 Index=Section.ProcVertexBuffer.Num();
            auto& V=Section.ProcVertexBuffer.AddDefaulted_GetRef();
            V.Position=P;
            V.Normal=N;
            V.Tangent=FProcMeshTangent((FMath::Abs(N.Z)>.78?Y^N:N^Z).GetSafeNormal(),false);
            V.Color=Tint;
            const double U=P.X/Coverings[M].U,W=P.Y/Coverings[M].V;
            // A continuous small warp avoids repeated stripes of the same
            // stones at each texture repeat along a forty-metre sightline.
            V.UV0=FVector2D(U+.16*FMath::Sin(W*.77+U*.31),W+.12*FMath::Cos(U*.93-W*.14));
            Section.SectionLocalBox+=P;
            return Index;
        }
        void Triangle(ELayer M,uint32 A,uint32 B,uint32 C)
        {
            Layers[M].ProcIndexBuffer.Append({A,C,B});
        }

        void Soil();
        void Slab(double E,double S,double A,double B,double High,double Shade,ELayer M=Stone);
        void Paving();
        void Banks();
        void Rosette(double E,double S);
        void Tuft(double E,double S,double Height);
        void Fronds(double E,double S,double Height);
        void Plot(double E,double S,double Length);
        void Pitcher(double E,double S,double Size);
        void Offerings();

        bool Install(UProceduralMeshComponent& Mesh)
        {
            int32 Slot=Mesh.GetNumSections();
            for(int32 I=0;I<LayerCount;++I)
            {
                const auto* Name=Coverings[I].Name;
                const FString Path=FString::Printf(TEXT("/Game/Minerals/MI_%s.MI_%s"),Name,Name);
                auto* Surface=LoadObject<UMaterialInterface>(nullptr,*Path);
                if(!Surface)return false;
                Mesh.SetProcMeshSection(Slot,Layers[I]);
                Mesh.SetMaterial(Slot++,Surface);
                Layers[I].Reset();
            }
            return true;
        }
    };

    void FPath::Soil()
    {
        // Continuous granular earth under the paving. Compact the cart
        // tracks, darken the gutter and let the grass reclaim the margins.
        // The four torn outer edges lie well beyond the chase camera.
        constexpr int32 Along=152,Across=100;
        for(int32 I=0;I<=Along;++I)for(int32 J=0;J<=Across;++J)
        {
            const double L=(I-76.)/76.,W=(J-50.)/50.;
            const double E=-283.+L*3590.+L*L*L*(133.+103.*FMath::Sin(.81*J)+65.*FMath::Sin(.23*J));
            const double S=W*948.+W*W*W*(1440.+146.*FMath::Sin(.44*I)+94.*FMath::Cos(.121*I));
            const double V=FMath::Abs(S-Drift(E)),D=V-Width(E);
            const double Side=Orchard(E,S);
            const double Waves=.59*FMath::Sin(E*.016+S*.009)+.41*FMath::Sin(E*.0061-S*.018);
            const double Wear=1.-FMath::SmoothStep(-42.,127.,D+Waves*63.);
            const double Way=(1.-FMath::SmoothStep(39.,157.,Side+Waves*32.))*
                (1.-FMath::SmoothStep(870.,1190.,FMath::Abs(S)));
            const double Yard=FMath::SmoothStep(1050.,1640.,E)*(1.-FMath::SmoothStep(1650.,1950.,E));
            const double Dry=FMath::Max(Way,FMath::Max(Wear*(1.-FMath::SmoothStep(1680.,2130.,E)),Yard*
                (1.-FMath::SmoothStep(345.,530.,V))));
            const double Furrow=(1.-FMath::SmoothStep(3.,34.+9.*Waves,FMath::Abs(V-74.-9.*Waves)))*(1.-Plaza(E));
            const double Drain=1.-FMath::SmoothStep(3.,37.,FMath::Abs(D-6.));
            const double Far=FMath::SmoothStep(1350.,2340.,FMath::Abs(S))+FMath::SmoothStep(2950.,3680.,FMath::Abs(E));
            const double Patch=.81+.13*Waves+.06*FMath::Sin(.04*E-.017*S)+Roll(-.044,.044);
            const double Value=Patch*(1.-.44*Furrow-.33*Drain)*(1.-.12*Wear-.09*Plaza(E)*Wear);
            const double Outer=FMath::Min(1.,Far);
            const double R=FMath::Lerp(FMath::Lerp(.43+.11*Waves,1.,Dry),.99,Outer);
            const double G=FMath::Lerp(FMath::Lerp(.66+.052*Waves,.76,Dry),.97,Outer);
            const double B=FMath::Lerp(FMath::Lerp(.34,.58,Dry),.80,Outer);
            const double Lift=.49+.09*Waves-.06*Furrow+Outer*.45;
            const uint32 K=Point(Earth,At(E,S,Lift),Z,Dye(R*Value,G*Value,B*Value));
            if(I&&J)
            {
                const uint32 P=K-Across-2;
                Triangle(Earth,P,K-1,P+1);
                Triangle(Earth,P+1,K-1,K);
            }
        }
    }

    void FPath::Slab(double E,double S,double A,double B,double High,double Shade,ELayer M)
    {
        // The top and bevel share a ring. Each clipped corner remains
        // inside its own cell, even where the cart lanes curve.
        auto Tone=[&](double K)
        {
            const double V=K*Shade;
            return M==Shingle?Dye(.62*V,.77*V,.96*V):Dye(V,.966*V,.89*V);
        };
        const uint32 Start=Point(M,At(E,S,High),Z,Tone(1.));
        constexpr double Edge[][2]={{-.66,-1.},{.66,-1.},{1.,-.66},{1.,.66},
                                    {.66,1.},{-.66,1.},{-1.,.66},{-1.,-.66}};
        for(const auto& Pair:Edge)
        {
            const double U=Pair[0]*(FMath::Abs(Pair[0])<.99?Roll(.58,1.24):Roll(.91,1.));
            const double V=Pair[1]*(FMath::Abs(Pair[1])<.99?Roll(.58,1.24):Roll(.91,1.));
            const FVector Radial=FVector(U,V,0).GetSafeNormal();
            const double Inset=FMath::Min(.91,1.-2.2/FMath::Max(6.,FMath::Min(A,B)));
            Point(M,At(E+A*U*Inset,S+B*V*Inset,High*.94),(.13*Radial+Z).GetSafeNormal(),Tone(Roll(.81,.98)));
            Point(M,At(E+A*U,S+B*V,.16),(.76*Radial+Z).GetSafeNormal(),Tone(.31));
        }
        for(uint32 I=0;I<8;++I)
        {
            const uint32 P=Start+1+2*I,Q=Start+1+2*((I+1)%8);
            Triangle(M,Start,P,Q);
            Triangle(M,P,P+1,Q+1);
            Triangle(M,P,Q+1,Q);
        }
    }

    void FPath::Paving()
    {
        // The road has lost blocks to use and repair. Its two cart tracks
        // break up in front of the broad, better kept church apron.
        for(double L=-3150.;L<1645.;)
        {
            const double R=FMath::Min(1665.,L+Roll(31.,54.)),E=(L+R)*.5;
            const double Mid=Drift(E),W=Width(E);
            const int32 N=FMath::RoundToInt(2.*W/Roll(38.,51.));
            double Low=Mid-W;
            for(int32 I=1;I<=N;++I)
            {
                const double High=Mid-W+2.*W*(I==N?1.:(I+Roll(-.19,.19))/N);
                const double S=(Low+High)*.5,V=FMath::Abs(S-Mid);
                const double Rut=1.-FMath::SmoothStep(9.,37.,FMath::Abs(V-76.));
                const double Wear=.16*FMath::Sin(.022*E+.033*S)+.19*FMath::Sin(.012*E-.014*S);
                const double Keep=FMath::Lerp(.59+Wear-.32*Rut,.98,Plaza(E));
                if(Roll(0.,1.)<Keep)
                {
                    const double Fit=Roll(.855,.97)+.022*Plaza(E);
                    Slab(E,S,(R-L)*.5*Fit,(High-Low)*.5*Fit,Roll(.94,1.25),
                         Roll(.32,.62)+.082*Plaza(E));
                }
                else if(Roll(0.,1.)<.37)
                {
                    // One surviving end of a broken flag, with a smaller
                    // chip near the opposite corner, embedded in the rut.
                    const double D=(R-L)*(Roll(0.,1.)<.5?-.25:.25),Span=High-Low;
                    Slab(E+D,S+Span*Roll(-.08,.08),(R-L)*.21,Span*Roll(.27,.42),
                        Roll(.96,1.15),Roll(.27,.53));
                    if(Roll(0.,1.)>.45)
                        Slab(E-D,S+Span*Roll(-.21,.21),(R-L)*.14,Span*.16,
                            Roll(.94,1.08),Roll(.37,.68),Shingle);
                }
                Low=High;
            }
            for(int32 Side:{-1,1})
            {
                if(Orchard(E,Side)<88.||Roll(0.,1.)<.32+.23*FMath::Sin(E*.009+Side))continue;
                const double Half=Roll(7.,12.);
                Slab(E,Mid+Side*(W+Half+Roll(1.,7.)),(R-L)*Roll(.29,.49),Half,
                     Roll(.96,1.29),Roll(.52,.87),Shingle);
            }
            L=R;
        }
        for(int32 Side:{-1,1})for(int32 PlotIndex=0;PlotIndex<2;++PlotIndex)
        {
            const double DoorX=PlotIndex?(Side<0?493.:476.):(Side<0?-1544.:-1562.);
            for(int32 K=0;K<15;++K)
            {
                const double T=K/14.,S=Side*(276.+K*45.);
                const double E=DoorX+(1.-T)*(57.*FMath::Sin(T*5.2+.8*Side)+Roll(-16.,16.));
                if(K==4||K==11)continue;
                Slab(E,S,Roll(28.,48.),Roll(15.,21.),Roll(.92,1.29),Roll(.39,.71));
            }
        }
    }

    void FPath::Tuft(double E,double S,double Height)
    {
        const FVector Root=At(E,S,.27);
        const double Angle=Roll(0.,Turn);
        const int32 Count=Height>17.?8:5;
        for(int32 I=0;I<Count;++I)
        {
            const double T=Angle+I*2.40,H=Roll(.54,1.28)*Height;
            const FVector D=FVector(FMath::Cos(T),FMath::Sin(T),0.);
            const FVector W=(Z^D)*FMath::Min(1.74,.115*H);
            const FVector A=Root+D*Roll(.5,6.),B=A+Z*(H*.67)+D*(H*.21);
            const FVector Tip=A+Z*H+D*(H*Roll(.38,.97))+X*(.15*H);
            const ELayer M=Roll(0.,1.)<.21?Straw:Rush;
            const FVector N=(-D+Z*.48).GetSafeNormal();
            const uint32 K=Point(M,A-W,N,Dye(.23,.29,.18));
            Point(M,A+W,N,Dye(.32,.36,.21));
            Point(M,B+W*.65,N,Dye(.69,.75,.49));
            Point(M,B-W*.65,N,Dye(.77,.83,.61));
            Point(M,Tip,(-D+Z).GetSafeNormal(),Dye(1.,.96,.69));
            Triangle(M,K,K+2,K+1);
            Triangle(M,K,K+3,K+2);
            Triangle(M,K+3,K+4,K+2);
        }
    }

    void FPath::Fronds(double E,double S,double Height)
    {
        // Two intact fronds in the project's fern atlas. Arch the leaflets
        // up from the shaded base, then let their outer ends fall away.
        const FVector Root=At(E,S,.36);
        const double T=Roll(0.,Turn);
        for(int32 I=0;I<6;++I)
        {
            const double A=T+I*2.399,H=Height*Roll(.64,1.16);
            const FVector D(FMath::Cos(A),FMath::Sin(A),0.),Side=Z^D;
            const double Lift=Roll(.22,.68);
            for(int32 J=0;J<=3;++J)
            {
                const double V=J/3.,Light=.37+V*.61;
                const FVector P=Root+D*(H*V*.96)+Z*(H*(V*Lift+.45*FMath::Sin(2.78*V)));
                const FVector N=(Z-D*(Lift+1.25*FMath::Cos(2.78*V))).GetSafeNormal();
                for(int32 K=0;K<=1;++K)
                {
                    const uint32 Index=Point(Fern,P+Side*((K-.5)*H*.26),N,Dye(Light,Light,.89*Light));
                    auto& Leaf=Layers[Fern].ProcVertexBuffer[Index];
                    Leaf.UV0=FVector2D(I%2?.299+.17*K:.076+.174*K,I%2?.77-.76*V:.957-.862*V);
                    Leaf.Tangent=FProcMeshTangent(Side,false);
                    if(J&&K)
                    {
                        Triangle(Fern,Index-3,Index-1,Index);
                        Triangle(Fern,Index-3,Index,Index-2);
                    }
                }
            }
        }
    }

    void FPath::Rosette(double E,double S)
    {
        // Close to the ruts the leaves lie pressed into the earth. Keep
        // the highest crease below the tops of the loose stones.
        const double Angle=Roll(0.,Turn);
        for(int32 J=0;J<6;++J)
        {
            const double T=Angle+J*1.047+Roll(-.11,.11),H=Roll(4.,8.5);
            const FVector D(FMath::Cos(T),FMath::Sin(T),0.),W=(Z^D)*Roll(.12,.21);
            const ELayer M=Roll(0.,1.)<.19?Straw:Rush;
            const FVector P=At(E,S,.27),Middle=At(E+D.X*H*.57,S+D.Y*H*.57,Roll(1.08,1.31));
            const uint32 K=Point(M,P,Z,Dye(.31,.23,.17));
            Point(M,Middle-H*W,Z,Dye(.83,.72,.52));
            Point(M,At(E+D.X*H,S+D.Y*H,.84),Z,Dye(1.,.91,.71));
            Point(M,Middle+H*W,Z,Dye(.63,.56,.42));
            Triangle(M,K,K+1,K+3);
            Triangle(M,K+1,K+2,K+3);
        }
    }

    void FPath::Banks()
    {
        // Spilled grit beside the wheel tracks. Keep every piece lower than
        // a flagstone in the player's lane. The taller sedges begin beyond
        // the wandering figures at +/-420 cm.
        for(int32 Side:{-1,1})
        {
            for(int32 J=0;J<75;++J)
            {
                const double P=-2600.+J*54.+Roll(-2.,2.);
                const double Bank=FMath::Max(268.,Drift(P)*Side+Width(P)+59.);
                const double Bed=Bank+Roll(0.,118.);
                if(Orchard(P,Side)>114.&&Roll(0.,1.)>.21)
                {
                    const double Strip=FMath::Max(Bank,307.)+Roll(60.,137.);
                    Rosette(P,Side*Strip);
                    if(Roll(0.,1.)<.38)Rosette(P+.4,Side*(Strip+Roll(18.,29.)));
                }
                for(int32 K=0;K<6;++K)
                {
                    const double E=P+(K%2-.5)*33.2+Roll(-1.8,1.8),S=Side*(Bed+(K/2-1)*22.+Roll(-6.,6.));
                    if(Orchard(E,S)<122.||FMath::Abs(S-Drift(E))<Width(E)+40.)continue;
                    const double R=Roll(1.2,5.8);
                    const uint32 Start=Point(Stone,At(E,S,Roll(.94,1.34)),Z,Dye(.43,.38,.32));
                    for(int32 I=0;I<5;++I)
                    {
                        const double T=I*Turn/5.+K;
                        const double A=FMath::Cos(T),B=FMath::Sin(T);
                        Point(Stone,At(E+R*A,S+R*B*.69,.19),FVector(A,B,1.).GetSafeNormal(),Dye(.16,.15,.11));
                    }
                    for(uint32 I=0;I<5;++I)Triangle(Stone,Start,Start+1+I,Start+1+(I+1)%5);
                }
            }
            for(int32 I=0;I<139;++I)
            {
                const double U=Roll(-3440.,3020.),V=I<86?Roll(514.,648.):Roll(675.,1910.);
                if(Orchard(U,Side)<142.&&V<1005.)continue;
                const double H=Roll(8.,V>960.?38.:21.);
                for(int32 J=0;J<5;++J)
                {
                    const double E=U+Roll(-99.,99.),S=V+Roll(-39.,39.);
                    // Cull to the whole footprint, including projecting
                    // benches and the side stairs, not just the doors.
                    const double House=FMath::Min(FMath::Abs(E+1450.),FMath::Abs(E-375.));
                    if(S<506.||(House<477.&&S>530.&&S<1540.))continue;
                    Tuft(E,S*Side,H*Roll(.71,1.14));
                    if(!J&&I%2==0)Fronds(E,S*Side,H*1.42);
                }
            }
        }
    }

    void FPath::Plot(double E,double S,double Length)
    {
        // Low remnants of household garden edging between the inhabited
        // plots. Leave breaks where foot traffic reaches the river bank.
        const double Side=S>0.?1.:-1.;
        for(double L=0.;L<Length;)
        {
            const double Span=Roll(28.,53.),D=Roll(8.,13.),H=Roll(17.,32.);
            const double U=E+L+Span*.5;
            const FVector O=At(U,S+Side*(Roll(-5.,5.)+6.*FMath::Sin(L*.016)),-1.);
            const FVector Long=X*(Span*.48),Across=Y*D;
            if(Roll(0.,1.)>.17)
            {
                Church.Slab(Chalk,O-Long-Across,O+Long-Across*.83,O+Long+Across,
                    O-Long+Across*.92,Z*H,Roll(.34,.62));
                if(L<Length*.42&&H>24.)
                    Church.Box(Clay,O+Z*(H+1.5),Span*.97,27.,4.,.69);
            }
            Tuft(U,S-Side*23.,Roll(10.,22.));
            Fronds(U,S+Side*32.,Roll(21.,49.));
            L+=Span;
        }
    }

    void FPath::Pitcher(double E,double S,double Size)
    {
        const FVector P=At(E,S,.12);
        auto Rim=[&](double A,double B,double R,double T,EFinish M)
        {
            Church.Drum(M,P+Z*(Size*A),P+Z*(Size*B),R*Size,T*Size,12);
        };
        Rim(0.,6.,6.,8.,Clay);
        Rim(6.,21.,8.,13.,Clay);
        Rim(21.,24.,13.1,13.,Chalk);
        Rim(24.,31.,13.,6.,Clay);
        Rim(31.,39.,6.,5.5,Clay);
        Rim(39.,42.,7.,7.,Clay);
        Rim(41.8,42.4,5.,5.,Dark);
        for(int32 K:{-1,1})
        {
            const FVector A=P+X*(K*14.*Size)+Z*(32.*Size);
            Church.Drum(Clay,A,P+X*(K*5.*Size)+Z*(37.*Size),1.8*Size,1.8*Size,7);
            Church.Drum(Clay,A,P+X*(K*11.*Size)+Z*(24.*Size),1.8*Size,1.8*Size,7);
        }
    }

    void FPath::Offerings()
    {
        Plot(-893.,-549.,371.);
        Plot(-738.,544.,466.);
        Plot(879.,-542.,365.);
        Plot(1064.,548.,331.);
        // Pots waiting by the potter's garden. Across the lane, a bundle
        // of cut reeds and old sherds scattered over the soil.
        Pitcher(-970.,-558.,1.21);
        Pitcher(-935.,-565.,.91);
        Pitcher(-950.,-532.,.71);
        const FVector Stack=At(-851.,559.,8.);
        for(int32 J=0;J<11;++J)
        {
            const double A=Turn*J/11.;
            const FVector B=Stack+(Y*FMath::Sin(A)+Z*FMath::Cos(A))*6.;
            Church.Drum(Beam,B-X*Roll(68.,78.),B+X*Roll(63.,71.),2.2,1.5,6,.76);
        }
        for(int32 K:{-1,1})Church.Ring(Brass,Stack+X*(K*40.),Y,Z,7.,2.,6.,11);
        for(int32 J=0;J<13;++J)
        {
            const FVector P=At(-1002.+(J%5)*15.+Roll(-1.,1.),512.+(J/5)*15.+Roll(-1.,1.),Roll(.14,.26));
            const FVector D=FVector(FMath::Cos(J*1.9),FMath::Sin(J*1.9),0.)*Roll(2.7,5.3);
            const FVector W=(Z^D)*.65;
            Church.Slab(Clay,P-D-W,P+D-W,P+D*.61+W,P-D*.83+W,Z*Roll(1.3,2.3),.78);
        }
        // Small oil dishes on salvaged capitals either side of the doors.
        // The player's eastern limit is 1590. Even the platter clears 1640.
        for(int32 Side:{-1,1})
        {
            const FVector A=At(1673.,Side*283.,.12);
            Church.Drum(Chalk,A,A+Z*8.,24.,21.,10,.68);
            Church.Drum(Chalk,A+Z*8.,A+Z*31.,15.,17.,10,.74);
            Church.Drum(Chalk,A+Z*31.,A+Z*38.,17.,23.,10,.72);
            Church.Drum(Brass,A+Z*38.,A+Z*44.,15.,22.,16);
            Church.Drum(Dark,A+Z*43.8,A+Z*44.4,20.,20.,16);
            for(int32 K=0;K<6;++K)
            {
                const double T=Turn*K/6.;
                const FVector P=A+X*(12.*FMath::Cos(T))+Y*(12.*FMath::Sin(T))+Z*44.;
                const double H=Roll(5.,16.);
                Church.Drum(Chalk,P,P+Z*H,2.8,2.2,7);
                Church.Drum(Dark,P+Z*H,P+Z*(H+2.),.48,.38,5);
                if(K%2==0)Church.Drum(Flame,P+Z*(H+1.),P+Z*(H+7.)+X*.8,1.78,.21,6);
            }
            Pitcher(1670.,Side*328.,.8);
            Fronds(1679.,Side*384.,39.);
        }
    }
}
