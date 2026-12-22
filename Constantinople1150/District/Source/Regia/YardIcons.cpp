#include "Folio.h"
#include "YardCollection.h"
#include "YardForgeTools.h"
#include "Async/Async.h"
#include "Engine/Texture2D.h"
#include "UObject/StrongObjectPtr.h"

// A second camera or one scene capture per slot would keep redrawing the
// same rigid parts. Instead, project once from the very same geometry as
// the turntable. Surface colours and normals come from the forge. The two
// strip lights are deliberately independent of the hour and the street.
namespace RegiaYardUI::Folio
{
namespace
{
constexpr int32 ArtSize=160;
constexpr int32 RasterSize=ArtSize*2;
using FStamp=TArray64<uint8>;

FLinearColor Studio(FVector3f N,FLinearColor C,YardForge::EFinish Finish)
{
    using E=YardForge::EFinish;
    if(Finish==E::Ember)return {2.1f,.33f,.052f};
    if(Finish==E::Ice)return {.16f,1.06f,1.72f};
    if(N.X>0)N=-N;
    const float Key=FMath::Max(0.f,-.63f*N.X-.55f*N.Y+.54f*N.Z);
    const float Rim=FMath::Max(0.f,.15f*N.X+.84f*N.Y+.52f*N.Z);
    const float Shine=FMath::Max(0.f,-.89f*N.X-.365f*N.Y+.27f*N.Z);
    const float Lobe=FMath::Square(FMath::Square(FMath::Square(Shine)));
    const bool Steel=Finish==E::Metal;
    const float Reflection=(Steel?.58f:Finish==E::Enamel?.32f:.065f)*Lobe*Lobe;
    const float RimGlow=(Steel?.57f:.28f)*FMath::Square(FMath::Square(Rim));
    const float Lightness=.38f+1.25f*Key+.51f*Rim;
    const float Ambient=Steel?.017f:.009f;
    return {C.R*Lightness+Reflection+RimGlow*.71f+Ambient,
        C.G*Lightness*.982f+Reflection*.93f+RimGlow*.85f+Ambient,
        C.B*Lightness*.92f+Reflection*.82f+RimGlow+Ambient};
}

struct FVertex
{
    FVector3f P;
    FLinearColor C;
};

FStamp MakeStamp(FName Id,FQuat Face)
{
    YardForge::FBench Bench;
    YardForge::Shape(Bench,Id);
    FBox Box(ForceInit);
    for(auto& Part:Bench.Sections)for(FVector& V:Part.Points)
    {
        V=Face.RotateVector(V);
        Box+=V;
    }
    if(!Box.IsValid)return {};
    const double Span=FMath::Max(Box.GetSize().Y,Box.GetSize().Z);
    if(Span<.001)return {};
    const FVector Centre=Box.GetCenter();
    const double Scale=(RasterSize-8.)/Span;
    TArray<float> Z;
    TArray<FLinearColor> Pixels;
    Z.Init(MAX_flt,RasterSize*RasterSize);
    Pixels.SetNumZeroed(Z.Num());
    TArray<FVertex> Verts;
    for(int32 S=0;S<int32(YardForge::EFinish::Count);++S)
    {
        const auto& Part=Bench.Sections[S];
        if(Part.Faces.IsEmpty())continue;
        Verts.Reset(Part.Points.Num());
        for(int32 I=0;I<Part.Points.Num();++I)
        {
            const auto V=(Part.Points[I]-Centre)*Scale;
            const auto N=FVector3f(Face.RotateVector(Part.Normals[I]));
            constexpr float Mid=(RasterSize-1)*.5f;
            Verts.Add(FVertex{FVector3f(Mid+V.Y,Mid-V.Z,V.X),
                Studio(N,Part.Colours[I],YardForge::EFinish(S))});
        }
        for(int32 I=0;I+2<Part.Faces.Num();I+=3)
        {
            const auto& A=Verts[Part.Faces[I]];
            const auto& B=Verts[Part.Faces[I+1]];
            const auto& C=Verts[Part.Faces[I+2]];
            const auto AB=B.P-A.P,AC=C.P-A.P;
            const float Det=AB.X*AC.Y-AB.Y*AC.X;
            if(FMath::Abs(Det)<.00001f)continue;
            const int32 X0=FMath::Max(0,FMath::CeilToInt(FMath::Min3(A.P.X,B.P.X,C.P.X)));
            const int32 Y0=FMath::Max(0,FMath::CeilToInt(FMath::Min3(A.P.Y,B.P.Y,C.P.Y)));
            const int32 X1=FMath::Min(RasterSize-1,FMath::FloorToInt(FMath::Max3(A.P.X,B.P.X,C.P.X)));
            const int32 Y1=FMath::Min(RasterSize-1,FMath::FloorToInt(FMath::Max3(A.P.Y,B.P.Y,C.P.Y)));
            const float Inv=1.f/Det;
            for(int32 Y=Y0;Y<=Y1;++Y)for(int32 X=X0;X<=X1;++X)
            {
                const float DX=X-A.P.X,DY=Y-A.P.Y;
                const float U=(DX*AC.Y-DY*AC.X)*Inv;
                const float V=(DY*AB.X-DX*AB.Y)*Inv;
                if(U<-.00001f||V<-.00001f||U+V>1.00001f)continue;
                const int32 At=Y*RasterSize+X;
                const float D=A.P.Z+U*AB.Z+V*AC.Z;
                if(D>=Z[At])continue;
                Z[At]=D;
                Pixels[At]=A.C*(1-U-V)+B.C*U+C.C*V;
                Pixels[At].A=1.f;
            }
        }
    }
    // Resolve before conversion. Divide by covered samples to preserve
    // thin metal and bowstrings against a dark slot.
    FStamp Bytes;
    Bytes.SetNumUninitialized(4*ArtSize*ArtSize);
    for(int32 Y=0;Y<ArtSize;++Y)for(int32 X=0;X<ArtSize;++X)
    {
        const int32 At=2*(Y*RasterSize+X);
        FLinearColor C=Pixels[At]+Pixels[At+1]+Pixels[At+RasterSize]+Pixels[At+RasterSize+1];
        const float Coverage=C.A*.25f;
        if(C.A>0)C*=1.f/C.A;
        C.A=Coverage;
        const auto Pixel=C.ToFColorSRGB();
        const int32 Out=4*(Y*ArtSize+X);
        Bytes[Out]=Pixel.B;Bytes[Out+1]=Pixel.G;Bytes[Out+2]=Pixel.R;Bytes[Out+3]=Pixel.A;
    }
    return Bytes;
}

struct FIcon
{
    TFuture<FStamp> Pending;
    TStrongObjectPtr<UTexture2D> Image;
    bool Tried=false;
};
}

bool Exhibit(FPaint& P,FName Subject,float X,float Y,float Diameter)
{
    // The owner can always use its existing vector silhouette while we
    // prepare a thumbnail. No render readback, file I/O or blocking wait.
    if(Diameter<=0||!FYardCollection::Items().Contains(Subject))return false;
    static TMap<FName,FIcon> Cache;
    auto& Entry=Cache.FindOrAdd(Subject);
    if(!Entry.Tried)
    {
        Entry.Tried=true;
        const auto Id=FYardCollection::Exhibit(Subject);
        const auto Face=FYardCollection::Facing(Subject);
        Entry.Pending=Async(EAsyncExecution::ThreadPool,[Id,Face](){return MakeStamp(Id,Face);});
    }
    if(Entry.Pending.IsValid()&&Entry.Pending.IsReady())
    {
        const auto Bytes=Entry.Pending.Get();
        Entry.Pending=TFuture<FStamp>();
        if(!Bytes.IsEmpty())
        {
            Entry.Image.Reset(UTexture2D::CreateTransient(ArtSize,ArtSize,PF_B8G8R8A8,NAME_None,Bytes));
            if(auto* T=Entry.Image.Get())
            {
                T->Filter=TF_Bilinear;
                T->AddressX=TA_Clamp;
                T->AddressY=TA_Clamp;
                T->UpdateResource();
            }
        }
    }
    UTexture2D* T=Entry.Image.Get();
    if(!T||!T->GetResource())return false;
    P.FlushGeometry();
    const float W=Diameter*P.Scale;
    const float Left=P.Left+X*P.Scale-W*.5f,Top=P.Top+Y*P.Scale-W*.5f;
    P.Hud.DrawTexture(T,Left+1,Top+2,W,W,0,0,1,1,FTint(0,0,0,.82f));
    P.Hud.DrawTexture(T,Left,Top,W,W,0,0,1,1);
    return true;
}
}
